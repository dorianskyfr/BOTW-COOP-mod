#include "notify.hpp"

#include "banner_split.hpp"
#include "clock.hpp"
#include "dialogue.hpp"
#include "game.hpp"
#ifdef COOP_DIALOGUE_TRACE
#include "cutscene.hpp"
#endif

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>
#include <lib/util/sys/modules.hpp>

#include <atomic>
#include <cstdint>
#include <cstring>

namespace coop::notify {

    namespace {

        constexpr std::uintptr_t ShowInfo = 0xe7a780;   /* (int idx) */
        constexpr std::uintptr_t GetMessage = 0xe84870; /* int (const SafeString* file, const SafeString* label, MessageString* out) */
        constexpr int InfoIndex = 0x21;                 /* libelle « 0028 » (table main+0x1daa3b0) */
        constexpr std::uint64_t OverrideMs = 2000;
        constexpr std::uint64_t SpacingMs = 3500;       /* entre deux messages */
        constexpr int MaxChars = 46;

        struct SafeString {
            std::uintptr_t m_Vtable;
            const char* m_Str;
        };
        /* Sortie de getMessage (main+0xf6a1b8 copie +0x0 et +0x8) : texte UTF-16 et nombre de caracteres. */
        struct MessageString {
            const char16_t* m_Text;
            std::uint32_t m_Length;
        };

        /* File simple : 8 messages, un producteur protege par un verrou tournant. */
        constexpr int QueueSize = 8;
        char s_Queue[QueueSize][MaxChars * 3 + 1];
        std::atomic<int> s_Head { 0 }, s_Tail { 0 };
        std::atomic_flag s_Lock = ATOMIC_FLAG_INIT;

        char16_t s_Text[MaxChars + 1];
        std::uint32_t s_TextLen = 0;
        std::atomic<std::uint64_t> s_OverrideUntil { 0 };
        std::uint64_t s_NextShow = 0;
        bool s_Installed = false;

        std::uint32_t ToUtf16(const char* in, char16_t* out, int cap) {
            std::uint32_t n = 0;
            const auto* s = reinterpret_cast<const unsigned char*>(in);
            while (*s != 0 && n + 1 < static_cast<std::uint32_t>(cap)) {
                std::uint32_t c = *s++;
                if (c >= 0xe0 && s[0] != 0 && s[1] != 0) {
                    c = ((c & 0x0f) << 12) | ((s[0] & 0x3f) << 6) | (s[1] & 0x3f);
                    s += 2;
                } else if (c >= 0xc0 && s[0] != 0) {
                    c = ((c & 0x1f) << 6) | (s[0] & 0x3f);
                    s += 1;
                }
                out[n++] = static_cast<char16_t>(c);
            }
            out[n] = 0;
            return n;
        }

        /*
         * Les deux conditions de main+0xe7a790 (lu dans notre image de main) : sans elles, la
         * demande est ignoree et le message perdu. 1) main+0xe89ae0 : bit 4 de l'octet
         * [[main+0x1d67908]] + 0x64c31 doit etre a 0 ; 2) main+0xe7a240 (ecran principal) non nul.
         */
        bool BannerAvailable(std::uintptr_t base) {
            const auto got = *reinterpret_cast<const std::uintptr_t*>(base + 0x1d67908);
            const auto ui = got != 0 ? *reinterpret_cast<const std::uintptr_t*>(got) : 0;
            if (ui == 0 || ((*reinterpret_cast<const std::uint8_t*>(ui + 0x64c31) >> 4) & 1) != 0)
                return false;
            using MainScreenFn = std::uintptr_t (*)();
            return reinterpret_cast<MainScreenFn>(base + 0xe7a240)() != 0;
        }

        bool Is(const SafeString* s, const char* text) {
            return s != nullptr && s->m_Str != nullptr && std::strcmp(s->m_Str, text) == 0;
        }

        constexpr std::uintptr_t OpenConversation = 0x13e8d68;

        /* 1.9.0. Le résolveur reçoit la boîte concrète choisie par OpenConversation. */
        constexpr std::uintptr_t ResolveConversation = 0x13f3758;
        bool s_ResolvingConversation = false;
        std::uintptr_t s_OpeningPanel = 0;
        std::uintptr_t s_DialoguePanel = 0;

        HOOK_DEFINE_TRAMPOLINE(ResolveConversationHook) {
            static int Callback(void* panel, const SafeString* file, const SafeString* label) {
                const int result = Orig(panel, file, label);
                if (result == 0 && s_ResolvingConversation)
                    s_OpeningPanel = reinterpret_cast<std::uintptr_t>(panel);
                return result;
            }
        };

#ifdef COOP_DIALOGUE_TRACE
        std::uint64_t s_LastLayoutTrace = 0;
        void TraceDialogueLayout() {
            if (!coop::cutscene::IsEventActive()) {
                s_DialoguePanel = 0;
                return;
            }
            const auto now = coop::clock::NowMs();
            if (s_DialoguePanel == 0 || now - s_LastLayoutTrace < 180 ||
                !coop::game::CanReadMemory(s_DialoguePanel, 0x608))
                return;
            // 13f38f8 lit la première zone de texte à +0x318. f55158 lit son curseur à +0x58.
            const auto box = *reinterpret_cast<const std::uintptr_t*>(s_DialoguePanel + 0x318);
            if (!coop::game::CanReadMemory(box, 0x70))
                return;
            const auto cursor = *reinterpret_cast<const std::uint16_t*>(box + 0x58);
            const auto length = *reinterpret_cast<const std::uint16_t*>(box + 0x5c);
            const auto* flags = reinterpret_cast<const std::uint8_t*>(box + 0x5e);
            const auto* state = reinterpret_cast<const int*>(s_DialoguePanel + 0x5f8);
            s_LastLayoutTrace = now;
            Logging.Log("[botw-coop] dialogue-layout : curseur=%u/%u flags=%u,%u,%u choix=%u etat=%d,%d",
                cursor, length, flags[0], flags[1], flags[2], flags[3], state[0], state[3]);
        }
#endif

        bool IsDialogueBank(const SafeString* file, const SafeString* label) {
            constexpr char Prefix[] = "EventFlowMsg/";
            return file != nullptr && file->m_Str != nullptr && label != nullptr && label->m_Str != nullptr &&
                std::strncmp(file->m_Str, Prefix, sizeof(Prefix) - 1) == 0;
        }

#ifdef COOP_TEST_RUTA
        constexpr std::uintptr_t ShowDialogue = 0x13e9228;
        /* Dernier texte de dialogue journalise (fil du jeu ; getMessage est appele depuis l'interface). */
        char s_LastDialogue[160];
        std::uintptr_t s_LastDialogueCaller = 0;
        std::uint32_t s_DialogueLogs = 0;

        void NoteDialogueMessage(const char* file, const char* label, std::uintptr_t caller,
            const char* kind, std::uint32_t length = 0) {
            char key[160];
            std::size_t n = 0;
            for (const char* p = file; *p != 0 && n + 2 < sizeof(key); p++)
                key[n++] = *p;
            key[n++] = ':';
            for (const char* p = label; *p != 0 && n + 1 < sizeof(key); p++)
                key[n++] = *p;
            key[n] = '\0';
            const auto main = exl::util::GetMainModuleInfo().m_Text;
            const auto offset = caller >= main.m_Start && caller < main.m_Start + main.m_Size ? caller - main.m_Start : 0;
            if ((offset == s_LastDialogueCaller && std::strcmp(key, s_LastDialogue) == 0) || s_DialogueLogs >= 2000)
                return;
            std::memcpy(s_LastDialogue, key, n + 1);
            s_LastDialogueCaller = offset;
            s_DialogueLogs++;
            if (length == 0) {
                Logging.Log("[botw-coop] essai : %s %s (n.%u, appelant main+0x%lx)",
                    kind, key, s_DialogueLogs, static_cast<unsigned long>(offset));
            } else {
                Logging.Log("[botw-coop] essai : %s %s (n.%u, appelant main+0x%lx, taille %u)",
                    kind, key, s_DialogueLogs, static_cast<unsigned long>(offset), length);
            }
        }

        /* Plusieurs demandes de bulles passent directement par le gestionnaire d'interface.
           Il renvoie 1 apres mise en file, ce qui permet de distinguer les refus natifs. */
        HOOK_DEFINE_TRAMPOLINE(ShowDialogueHook) {
            static int Callback(void* manager, const SafeString* file, const SafeString* label,
                void* actor, unsigned flags, float duration) {
                const int accepted = Orig(manager, file, label, actor, flags, duration);
                if (accepted == 1 && IsDialogueBank(file, label)) {
                    const auto caller = reinterpret_cast<std::uintptr_t>(__builtin_return_address(0));
                    NoteDialogueMessage(file->m_Str, label->m_Str, caller, "bulle de dialogue acceptee");
                }
                return accepted;
            }
        };
#endif

        /* Les actions lisant MessageId ouvrent cette boite via main+0x13f3758, leur resolveur de texte. */
        HOOK_DEFINE_TRAMPOLINE(OpenConversationHook) {
            static int Callback(void* manager, const SafeString* file, const SafeString* label,
                void* actor, unsigned closeOption, unsigned option1, unsigned option2, unsigned option3, float duration) {
                s_ResolvingConversation = true;
                s_OpeningPanel = 0;
                const int accepted = Orig(manager, file, label, actor, closeOption, option1, option2, option3, duration);
                s_ResolvingConversation = false;
                if (accepted == 1 && IsDialogueBank(file, label)) {
                    s_DialoguePanel = s_OpeningPanel;
                    if (!coop::dialogue::OnLocalLine(file->m_Str, label->m_Str, DialogueReveal()))
                        s_DialoguePanel = 0;
#ifdef COOP_DIALOGUE_TRACE
                    s_LastLayoutTrace = 0;
                    Logging.Log("[botw-coop] dialogue-layout : ouverture %s panel=%d", label->m_Str, s_DialoguePanel != 0);
#endif
#ifdef COOP_TEST_RUTA
                    const auto caller = reinterpret_cast<std::uintptr_t>(__builtin_return_address(0));
                    NoteDialogueMessage(file->m_Str, label->m_Str, caller, "boite principale acceptee");
#endif
                }
                return accepted;
            }
        };

        /* Vtable des SafeString du jeu, relevee au premier appel de getMessage (LookupMessage s'en sert). */
        std::atomic<std::uintptr_t> s_SafeStringVtable { 0 };

        HOOK_DEFINE_TRAMPOLINE(GetMessageHook) {
            static int Callback(const SafeString* file, const SafeString* label, MessageString* out) {
                if (file != nullptr && s_SafeStringVtable.load(std::memory_order_relaxed) == 0)
                    s_SafeStringVtable.store(file->m_Vtable, std::memory_order_relaxed);
                if (out != nullptr && coop::clock::NowMs() < s_OverrideUntil.load(std::memory_order_relaxed)
                    && Is(label, "0028") && Is(file, "LayoutMsg/MainScreen_00")) {
                    out->m_Text = s_Text;
                    out->m_Length = s_TextLen;
                    return 0;
                }
                const int result = Orig(file, label, out);
#ifdef COOP_TEST_RUTA
                /* Correlater les recherches qui aboutissent avec la boite effectivement visible.
                   Deux appels du meme libelle par des chemins distincts restent observables. */
                if (result == 0 && out != nullptr && out->m_Text != nullptr && out->m_Length != 0 &&
                    IsDialogueBank(file, label)) {
                    const auto caller = reinterpret_cast<std::uintptr_t>(__builtin_return_address(0));
                    NoteDialogueMessage(file->m_Str, label->m_Str, caller, "message de dialogue", out->m_Length);
                }
#endif
                return result;
            }
        };

    }

    void Install() {
        GetMessageHook::InstallAtOffset(GetMessage);
        ResolveConversationHook::InstallAtOffset(ResolveConversation);
#ifdef COOP_TEST_RUTA
        ShowDialogueHook::InstallAtOffset(ShowDialogue);
#endif
        OpenConversationHook::InstallAtOffset(OpenConversation);
        s_Installed = true;
        Logging.Log("[botw-coop] messages : crochet pose sur main+0x%lx", GetMessage);
    }

    int DialogueReveal() {
        if (!coop::game::CanReadMemory(s_DialoguePanel, 0x320))
            return coop::dialogue::RevealUnknown;
        const auto box = *reinterpret_cast<const std::uintptr_t*>(s_DialoguePanel + 0x318);
        if (!coop::game::CanReadMemory(box, 0x5e))
            return coop::dialogue::RevealUnknown;
        const auto* text = *reinterpret_cast<const char16_t* const*>(box + 0x30);
        const auto cursor = *reinterpret_cast<const std::uint16_t*>(box + 0x58);
        const auto length = *reinterpret_cast<const std::uint16_t*>(box + 0x5c);
        if (length == 0 || length > 512 || !coop::game::CanReadMemory(reinterpret_cast<std::uintptr_t>(text), length * 2))
            return coop::dialogue::RevealUnknown;
        return coop::dialogue::RevealPermille(text, length, cursor);
    }

    bool LookupMessage(const char* file, const char* label, char* out, std::size_t cap, bool preserveLines) {
        if (out == nullptr || cap == 0)
            return false;
        out[0] = '\0';
        const auto vtable = s_SafeStringVtable.load(std::memory_order_relaxed);
        if (!s_Installed || vtable == 0 || file == nullptr || label == nullptr)
            return false;
        const SafeString f {vtable, file}, l {vtable, label};
        MessageString text {nullptr, 0};
        if (GetMessageHook::Orig(&f, &l, &text) != 0 || text.m_Text == nullptr || text.m_Length == 0 ||
            text.m_Length > 512 || !coop::game::CanReadMemory(reinterpret_cast<std::uintptr_t>(text.m_Text), text.m_Length * 2))
            return false;
        /* Texte MSBT en UTF-16. Les balises embarquent des parametres binaires, pas des caracteres. */
        std::size_t n = 0;
        for (std::uint32_t i = 0; i < text.m_Length;) {
            std::uint32_t c = text.m_Text[i++];
            if (c == 0)
                break;
            if (c == 0x0e || c == 0x0f) {
                const unsigned header = c == 0x0e ? 3 : 2;
                if (header > text.m_Length - i)
                    break;
                const unsigned tail = c == 0x0e ? (text.m_Text[i + 2] + 1u) / 2u : 0;
                i += header + tail;
                continue;
            }
            if (c == '\r' || c == '\n') {
                if (preserveLines && c == '\r' && i < text.m_Length && text.m_Text[i] == '\n')
                    continue;
                c = preserveLines ? '\n' : ' ';
            } else if (c == '\t') {
                c = ' ';
            }
            if (c < 0x20 && c != '\n')
                continue;
            if (c >= 0xd800 && c <= 0xdfff) {
                if (c < 0xdc00 && i < text.m_Length && text.m_Text[i] >= 0xdc00 && text.m_Text[i] <= 0xdfff)
                    c = 0x10000 + (c - 0xd800) * 1024 + (text.m_Text[i++] - 0xdc00);
                else
                    c = 0xfffd;
            }
            const std::size_t need = c < 0x80 ? 1 : c < 0x800 ? 2 : c < 0x10000 ? 3 : 4;
            if (n + need >= cap)
                break;
            if (need == 1) {
                out[n++] = static_cast<char>(c);
            } else if (need == 2) {
                out[n++] = static_cast<char>(0xc0 | (c >> 6));
                out[n++] = static_cast<char>(0x80 | (c & 0x3f));
            } else if (need == 3) {
                out[n++] = static_cast<char>(0xe0 | (c >> 12));
                out[n++] = static_cast<char>(0x80 | ((c >> 6) & 0x3f));
                out[n++] = static_cast<char>(0x80 | (c & 0x3f));
            } else {
                out[n++] = static_cast<char>(0xf0 | (c >> 18));
                out[n++] = static_cast<char>(0x80 | ((c >> 12) & 0x3f));
                out[n++] = static_cast<char>(0x80 | ((c >> 6) & 0x3f));
                out[n++] = static_cast<char>(0x80 | (c & 0x3f));
            }
        }
        out[n] = '\0';
        return n > 0;
    }

    void Post(const char* text) {
        /* Trop long pour un bandeau : un bandeau par groupe de segments « · » (banner_split.hpp). */
        const int len = static_cast<int>(std::strlen(text));
        while (s_Lock.test_and_set(std::memory_order_acquire)) { }
        for (int start = 0; start < len;) {
            const BannerChunk chunk = NextBannerChunk(text, len, start, MaxChars);
            const int head = s_Head.load(std::memory_order_relaxed);
            const int next = (head + 1) % QueueSize;
            if (next == s_Tail.load(std::memory_order_acquire))
                break;
            const std::size_t bytes = static_cast<std::size_t>(chunk.m_End - start);
            const std::size_t room = sizeof(s_Queue[head]) - 1;
            std::memcpy(s_Queue[head], text + start, bytes < room ? bytes : room);
            s_Queue[head][bytes < room ? bytes : room] = '\0';
            s_Head.store(next, std::memory_order_release);
            start = chunk.m_Next;
        }
        s_Lock.clear(std::memory_order_release);
        Logging.Log("[botw-coop] messages : \"%s\"", text);
    }

    void OnFrame() {
#ifdef COOP_DIALOGUE_TRACE
        TraceDialogueLayout();
#endif
        static std::uint64_t s_ReadySince = 0;
        if (!s_Installed || !coop::game::IsWorldReady()) {
            s_ReadySince = 0;
            return;
        }
        const std::uint64_t now = coop::clock::NowMs();
        if (s_ReadySince == 0)
            s_ReadySince = now;
        /* Pas dans les 12 premieres secondes en jeu : le « monde pret » du plugin arrive avant la fin du
           fondu au noir qui suit le chargement, et un bandeau demande pendant le fondu ne se voit pas
           (essais nt2 a nt4, NOTES 5.29). Valeur choisie d'apres ces essais. */
        if (now < s_NextShow || now - s_ReadySince < 12000)
            return;
        const int tail = s_Tail.load(std::memory_order_relaxed);
        if (tail == s_Head.load(std::memory_order_acquire))
            return;
        /* Jeu en pause (aide du jeu, menu) : le bandeau demande alors n'apparait pas (essai bw2 : don
           recu pendant l'aide « Change Bow », rien vu ensuite). Pause reperee au minuteur de lune de
           sang, qui avance en jeu et s'arrete en pause (journal de bw2 : 205,6 fige pendant l'aide).
           Au plus 120 s d'attente, au cas ou il ne bougerait plus pour une autre raison. */
        static float s_Moon = -1.0f;
        static std::uint64_t s_MoonMoved = 0, s_WaitSince = 0, s_MoonRead = 0;
        if (coop::game::WorldState w; coop::game::ReadWorld(w)) {
            /* Relu seulement quand un message attend : une valeur ancienne ne prouve rien. */
            if (now - s_MoonRead > 200)
                s_Moon = -1.0f, s_MoonMoved = 0;
            s_MoonRead = now;
            if (s_Moon < 0.0f)
                s_Moon = w.m_BloodMoonTimer;
            else if (w.m_BloodMoonTimer != s_Moon) {
                s_Moon = w.m_BloodMoonTimer;
                s_MoonMoved = now;
            }
            if (s_WaitSince == 0)
                s_WaitSince = now;
            if (now - s_MoonMoved > 300 && now - s_WaitSince < 120000)
                return;
        }
        s_WaitSince = 0;
        const auto base = exl::util::GetMainModuleInfo().m_Total.m_Start;
        if (!BannerAvailable(base)) {
            static std::uint64_t s_Busy = 0;
            if (s_Busy++ % 150 == 0)
                Logging.Log("[botw-coop] messages : bandeau indisponible pour l'instant, nouvel essai (n.%lu)", s_Busy);
            return;
        }
        s_TextLen = ToUtf16(s_Queue[tail], s_Text, MaxChars + 1);
        s_Tail.store((tail + 1) % QueueSize, std::memory_order_release);
        s_OverrideUntil.store(now + OverrideMs, std::memory_order_relaxed);
        s_NextShow = now + SpacingMs;
        using ShowFn = void (*)(int);
        reinterpret_cast<ShowFn>(base + ShowInfo)(InfoIndex);
        Logging.Log("[botw-coop] messages : bandeau demande (%u caracteres)", s_TextLen);
    }

}
