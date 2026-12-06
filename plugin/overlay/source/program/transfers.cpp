#include "transfers.hpp"

#include "clock.hpp"
#include "config.hpp"
#include "cutscene.hpp"
#include "game.hpp"
#include "notify.hpp"
#include "saves.hpp"
#include "session.hpp"
#include "sha256.hpp"

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>

#include <cstdint>
#include <cstdio>
#include <cstring>

namespace coop::transfers {

    namespace {

        /* ---- Files de lignes entre le fil reseau et le fil du jeu (un ecrivain, un lecteur chacune) ---- */
        struct LineQueue {
            static constexpr std::uint32_t Size = 64;
            char m_Lines[Size][176];
            std::atomic<std::uint32_t> m_Head { 0 }, m_Tail { 0 };

            bool Push(const char* text) {
                const auto h = m_Head.load(std::memory_order_relaxed);
                if (h - m_Tail.load(std::memory_order_acquire) >= Size)
                    return false;
                std::snprintf(m_Lines[h % Size], sizeof(m_Lines[0]), "%s", text);
                m_Head.store(h + 1, std::memory_order_release);
                return true;
            }
            bool Pop(char* out, std::size_t cap) {
                const auto t = m_Tail.load(std::memory_order_relaxed);
                if (t == m_Head.load(std::memory_order_acquire))
                    return false;
                std::snprintf(out, cap, "%s", m_Lines[t % Size]);
                m_Tail.store(t + 1, std::memory_order_release);
                return true;
            }
        };
        LineQueue s_In, s_Out;

        constexpr int MaterialType = 7;
        constexpr int MaxEntries = 32;
        constexpr std::uint64_t TradeChord = (1ull << 6) | (1ull << 7); /* L + R */
        constexpr std::uint64_t Accept = 1ull << 0, Decline = 1ull << 1, Reclaim = 1ull << 2, Offer = 1ull << 3;
        constexpr std::uint64_t Previous = 1ull << 12, Next = 1ull << 14;
        constexpr std::uint64_t ActionButtons = Accept | Decline | Reclaim | Offer | Previous | Next;
        std::atomic<std::uint64_t> s_Pressed {0}, s_Actions {0};
        char s_Selected[48] = {};

        enum class Role : std::uint8_t { None, Giver, Receiver };
        enum class Step : std::uint8_t {
            Idle,
            AwaitIntent,   /* donneur : objet retire, marqueur D pose, TXO envoye */
            Restore,       /* donneur : TXO refuse, objet a rendre quand aucune sauvegarde n'est en cours */
            Offered,       /* dépôt disponible, aucun crédit avant le choix du joueur */
            Declined,      /* dépôt refusé dans cette session */
            Claiming,      /* receveur : TXC envoye */
            Credit,        /* receveur : attribue, objet a ajouter quand aucune sauvegarde n'est en cours */
            Done,
        };

        struct Entry {
            char m_Id[33] = {};
            char m_Name[48] = {};
            Role m_Role = Role::None;
            Step m_Step = Step::Idle;
            std::uint64_t m_SinceMs = 0;
            std::uint32_t m_LoadEpoch = 0;  /* points charges au moment de l'attribution (credit perime sinon) */
            std::uint64_t m_RetryAt = 0;
            bool m_OwnDeposit = false;
            bool m_BlockedShown = false;
        };
        Entry s_Entries[MaxEntries];
        std::uint32_t s_Counter = 0;

        std::uint32_t Crc32(const char* s) {
            std::uint32_t crc = 0xffffffffu;
            for (; *s; ++s) {
                crc ^= static_cast<unsigned char>(*s);
                for (int i = 0; i < 8; i++)
                    crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0u);
            }
            return ~crc;
        }

        const char* Label(const char* name) {
            const char* label = coop::config::ItemNameFor(Crc32(name));
            return label ? label : name;
        }

        bool ValidName(const char* s) {
            const std::size_t n = std::strlen(s);
            if (n == 0 || n > 47)
                return false;
            for (std::size_t i = 0; i < n; i++)
                if (!((s[i] >= 'a' && s[i] <= 'z') || (s[i] >= 'A' && s[i] <= 'Z') || (s[i] >= '0' && s[i] <= '9') || s[i] == '_'))
                    return false;
            return true;
        }

        bool ValidId(const char* s) {
            if (std::strlen(s) != 32)
                return false;
            for (int i = 0; i < 32; i++)
                if (!((s[i] >= '0' && s[i] <= '9') || (s[i] >= 'a' && s[i] <= 'f')))
                    return false;
            return true;
        }

        Entry* Find(const char* id) {
            for (Entry& e : s_Entries)
                if (e.m_Role != Role::None && std::strcmp(e.m_Id, id) == 0)
                    return &e;
            return nullptr;
        }

        Entry* Allocate(const char* id) {
            if (Entry* e = Find(id))
                return e;
            Entry* oldest = nullptr;
            for (Entry& e : s_Entries) {
                if (e.m_Role == Role::None) {
                    e = Entry {};
                    std::snprintf(e.m_Id, sizeof(e.m_Id), "%s", id);
                    return &e;
                }
                if ((e.m_Step == Step::Done || e.m_Step == Step::Declined) &&
                        (oldest == nullptr || e.m_SinceMs < oldest->m_SinceMs))
                    oldest = &e;
            }
            if (oldest == nullptr)
                return nullptr;
            *oldest = Entry {};
            std::snprintf(oldest->m_Id, sizeof(oldest->m_Id), "%s", id);
            return oldest;
        }

        bool Send(const char* fmt, const char* a, const char* b = "") {
            char line[176];
            std::snprintf(line, sizeof(line), fmt, a, b);
            return s_Out.Push(line);
        }

        void NewId(char out[33]) {
            coop::sha256::Hasher h;
            const char* profile = coop::saves::ProfileId();
            const auto now = coop::clock::NowUs();
            const auto n = ++s_Counter;
            if (profile)
                h.Update(profile, 32);
            h.Update(&now, sizeof(now));
            h.Update(&n, sizeof(n));
            char hex[65];
            h.FinishHex(hex);
            std::memcpy(out, hex, 32);
            out[32] = '\0';
        }

        /* Moment ou l'inventaire peut changer : monde charge, pas de cinematique, pas de sauvegarde en cours. */
        bool CanTouchInventory() {
            return coop::game::IsWorldReady() && !coop::cutscene::IsEventActive() && !coop::saves::SaveBusy();
        }

        constexpr int PouchLimit = 420;
        coop::game::PouchEntry s_Pouch[PouchLimit];

        int Quantity(const char* name) {
            const int n = coop::game::ReadPouch(s_Pouch, PouchLimit);
            if (n < 0)
                return -1;
            int count = 0;
            for (int i = 0; i < n; i++)
                if (std::strcmp(s_Pouch[i].m_Name, name) == 0)
                    count += s_Pouch[i].m_Type == MaterialType ? s_Pouch[i].m_Value : 1;
            return count;
        }

        const char* SelectMaterial(int direction) {
            const int n = coop::game::ReadPouch(s_Pouch, PouchLimit, 1u << MaterialType);
            int selected = -1, available = 0;
            for (int i = 0; i < n; i++) {
                if (s_Pouch[i].m_Value < 1 || !ValidName(s_Pouch[i].m_Name))
                    continue;
                s_Pouch[available] = s_Pouch[i];
                if (std::strcmp(s_Selected, s_Pouch[i].m_Name) == 0)
                    selected = available;
                available++;
            }
            if (available == 0)
                return nullptr;
            selected = selected < 0 ? 0 : (selected + direction + available) % available;
            std::snprintf(s_Selected, sizeof(s_Selected), "%.47s", s_Pouch[selected].m_Name);
            if (direction != 0) {
                char msg[108];
                std::snprintf(msg, sizeof(msg), "Choisi : %s (%d) · L+R+Y pour proposer", Label(s_Selected),
                    s_Pouch[selected].m_Value);
                coop::notify::Post(msg);
            }
            return s_Selected;
        }

        bool CanExchange() {
            if (!g_Ledger.load(std::memory_order_acquire) || coop::saves::ProfileId() == nullptr) {
                coop::notify::Post("Échange impossible : relais sans journal");
                return false;
            }
            if (!coop::saves::ProvenanceKnown()) {
                coop::notify::Post("Échange suspendu : sauvegardez d'abord la partie");
                return false;
            }
            return true;
        }

        void Give() {
            if (!CanExchange())
                return;
            const char* name = SelectMaterial(0);
            if (name == nullptr) {
                coop::notify::Post("Aucun matériau à donner");
                return;
            }
            const int quantity = Quantity(name);
            if (quantity <= 0)
                return;
            char id[33];
            NewId(id);
            Entry* e = Allocate(id);
            if (e == nullptr) {
                coop::notify::Post("Trop d'échanges en cours");
                return;
            }
            if (!coop::saves::AddMarker('D', id, name)) {
                coop::notify::Post("Échange impossible : trop de transferts gardés");
                return;
            }
            int before = -1, after = -1;
            if (!coop::game::RemoveInventoryItem(name, 0, before, after) || Quantity(name) != quantity - 1) {
                coop::saves::RemoveMarker('D', id);
                coop::notify::Post("Débit non confirmé : vérifiez votre inventaire");
                Logging.Log("[botw-coop] transferts : retrait de %s non confirme", name);
                return;
            }
            coop::game::SavePouchToGameData();
            std::snprintf(e->m_Name, sizeof(e->m_Name), "%s", name);
            e->m_Role = Role::Giver;
            e->m_Step = Step::AwaitIntent;
            e->m_SinceMs = coop::clock::NowMs();
            e->m_LoadEpoch = coop::saves::ReadEvents().m_Loaded;
            Send("TXO %.32s %.47s 1 0 0 0\n", id, name);
            e->m_RetryAt = e->m_SinceMs + 1500;
            Logging.Log("[botw-coop] transferts : don %.8s de %s (inventaire %d -> %d), envoye a la prochaine sauvegarde", id, name, before, after);
            char msg[96];
            std::snprintf(msg, sizeof(msg), "1 × %s · proposé à la prochaine sauvegarde", Label(name));
            coop::notify::Post(msg);
        }

        bool AddOne(Entry& e) {
            const auto now = coop::clock::NowMs();
            if (now < e.m_RetryAt)
                return false;
            e.m_RetryAt = now + 2000;
            const int quantity = Quantity(e.m_Name);
            if (quantity >= 0 && quantity < 999) {
                int before = -1, after = -1;
                if (coop::game::AddInventoryItem(e.m_Name, 1, before, after) && Quantity(e.m_Name) == quantity + 1) {
                    coop::game::SavePouchToGameData();
                    return true;
                }
            }
            if (!e.m_BlockedShown) {
                e.m_BlockedShown = true;
                coop::notify::Post("Objet en attente · libérez de la place dans l'inventaire");
                Logging.Log("[botw-coop] transferts : %.8s en attente (%s, quantite %d)", e.m_Id, e.m_Name, quantity);
            }
            return false;
        }

        void Restore(Entry& e) {
            if (e.m_LoadEpoch != coop::saves::ReadEvents().m_Loaded || !coop::saves::HasMarker('D', e.m_Id)) {
                e.m_Step = Step::Done;
                return;
            }
            if (!AddOne(e))
                return;
            coop::saves::RemoveMarker('D', e.m_Id);
            Logging.Log("[botw-coop] transferts : don %.8s refuse, %s rendu", e.m_Id, e.m_Name);
            char msg[96];
            std::snprintf(msg, sizeof(msg), "Échange refusé : %s rendu", Label(e.m_Name));
            coop::notify::Post(msg);
            e.m_Step = Step::Done;
        }

        void Credit(Entry& e) {
            if (coop::clock::NowMs() < e.m_RetryAt)
                return;
            if (coop::saves::HasMarker('C', e.m_Id)) {  /* attribution recue deux fois : deja credite */
                e.m_Step = Step::Done;
                return;
            }
            /* Un point a ete charge depuis l'attribution : le relais a remis l'objet en depot (essai tx3) ; on attend
               sa nouvelle offre au lieu de crediter sur une attribution perimee. */
            if (e.m_LoadEpoch != coop::saves::ReadEvents().m_Loaded) {
                Logging.Log("[botw-coop] transferts : attribution %.8s perimee par un chargement, nouvelle reclamation attendue", e.m_Id);
                e = Entry {};
                return;
            }
            if (!coop::saves::AddMarker('C', e.m_Id, e.m_Name)) {
                if (!e.m_BlockedShown) {
                    e.m_BlockedShown = true;
                    coop::notify::Post("Échange gardé au relais · journal local des objets plein");
                }
                e.m_RetryAt = coop::clock::NowMs() + 2000;
                return;
            }
            if (!AddOne(e)) {
                coop::saves::RemoveMarker('C', e.m_Id);
                return;
            }
            Logging.Log("[botw-coop] transferts : %s recu (transfert %.8s), livre a la prochaine sauvegarde", e.m_Name, e.m_Id);
            char msg[96];
            std::snprintf(msg, sizeof(msg), e.m_OwnDeposit ? "Dépôt repris : 1 × %s" : "Reçu : 1 × %s", Label(e.m_Name));
            coop::notify::Post(msg);
            e.m_Step = Step::Done;
        }

        Entry* FirstOffer(bool own) {
            Entry* first = nullptr;
            for (Entry& e : s_Entries)
                if (e.m_Step == Step::Offered && e.m_OwnDeposit == own && (first == nullptr || e.m_SinceMs < first->m_SinceMs))
                    first = &e;
            return first;
        }

        void Claim(Entry& e) {
            if (Send("TXC %.32s\n", e.m_Id)) {
                e.m_Step = Step::Claiming;
                e.m_LoadEpoch = coop::saves::ReadEvents().m_Loaded;
                e.m_RetryAt = coop::clock::NowMs() + 1500;
                Logging.Log("[botw-coop] transferts : %s %.8s", e.m_OwnDeposit ? "reprise demandee" : "offre acceptee", e.m_Id);
            }
        }

        void ChooseOffer(std::uint64_t action) {
            if (!CanExchange())
                return;
            Entry* e = FirstOffer(action == Reclaim);
            if (e == nullptr) {
                coop::notify::Post(action == Reclaim ? "Aucun dépôt à reprendre" : "Aucune offre en attente");
                return;
            }
            if (action == Decline) {
                if (!Send("TXN %.32s\n", e->m_Id))
                    return;
                e->m_Step = Step::Declined;
                coop::notify::Post("Offre refusée · le donneur peut reprendre son dépôt");
                Logging.Log("[botw-coop] transferts : offre %.8s refusee par le joueur", e->m_Id);
            } else if (!e->m_OwnDeposit || coop::saves::HasMarker('D', e->m_Id)) {
                Claim(*e);
            } else {
                coop::notify::Post("Ce point ne contient pas le débit du dépôt");
            }
        }

        /* Une ligne du relais, sur le fil du jeu. */
        void Handle(const char* line) {
            char id[40] = {}, word[48] = {}, name[48] = {}, giver[40] = {};
            int giverPid = 0, count = 0, durability = 0, value = 0;
            unsigned modifier = 0;
            const char* profile = coop::saves::ProfileId();
            if (std::sscanf(line, "TXV %39s %d %47s %d %d %x %d %39s", id, &giverPid, name, &count, &durability, &modifier, &value, giver) == 8) {
                if (!ValidId(id) || !ValidId(giver) || !ValidName(name) || count != 1 || durability != 0 || modifier != 0 || value != 0)
                    return;
                if (coop::saves::HasMarker('C', id))
                    return;
                Entry* e = Allocate(id);
                if (e == nullptr)
                    return;
                if (e->m_Role == Role::Receiver && e->m_Step != Step::Done)
                    return;
                std::snprintf(e->m_Name, sizeof(e->m_Name), "%s", name);
                e->m_Role = Role::Receiver;
                e->m_Step = Step::Offered;
                e->m_OwnDeposit = profile != nullptr && std::strcmp(giver, profile) == 0;
                e->m_SinceMs = coop::clock::NowMs();
                Logging.Log("[botw-coop] transferts : %s en depot (joueur %d), offre %.8s", name, giverPid, id);
            } else if (std::sscanf(line, "TXA %39s %47s", id, word) == 2) {
                Entry* e = Find(id);
                if (e == nullptr)
                    return;
                if (e->m_Role == Role::Receiver && e->m_Step == Step::Claiming
                        && std::strcmp(word, "ASSIGNED") == 0) {
                    if (e->m_LoadEpoch != coop::saves::ReadEvents().m_Loaded) {
                        *e = Entry {};
                        return;
                    }
                    e->m_Step = Step::Credit;
                    e->m_RetryAt = 0;
                } else if (e->m_Role == Role::Receiver && e->m_Step == Step::Claiming
                        && std::strcmp(word, "DELIVERED") == 0) {
                    e->m_Step = Step::Done;
                }
                else if (e->m_Role == Role::Giver && e->m_Step == Step::AwaitIntent) {
                    e->m_Step = Step::Done;
                    Logging.Log("[botw-coop] transferts : intention %.8s enregistree (%s)", id, word);
                }
            } else if (std::sscanf(line, "TXF %39s %47s", id, word) == 2) {
                Entry* e = Find(id);
                if (e == nullptr)
                    return;
                Logging.Log("[botw-coop] transferts : refus %.8s (%s)", id, word);
                if (e->m_Role == Role::Giver && e->m_Step == Step::AwaitIntent)
                    e->m_Step = Step::Restore;
                else if (e->m_Role == Role::Receiver && e->m_Step == Step::Claiming) {
                    e->m_Step = std::strcmp(word, "point_indetermine") == 0 ? Step::Offered : Step::Done;
                    coop::notify::Post("Échange indisponible · vérifiez le point sauvegardé ou l'état du dépôt");
                }
            } else if (std::sscanf(line, "TXR %39s %47s", id, word) == 2) {
                Logging.Log("[botw-coop] transferts : reconciliation %.8s -> %s", id, word);
                if (std::strcmp(word, "remis_en_depot") == 0)
                    if (Entry* e = Find(id); e != nullptr && e->m_Role == Role::Receiver)
                        *e = Entry {};  /* crédit en attente annulé avant la nouvelle offre */
                if (std::strcmp(word, "divergence") == 0) {
                    if (Entry* e = Find(id))
                        *e = Entry {};
                    coop::notify::Post("Échange en divergence : résolution manuelle requise");
                }
            } else if (std::sscanf(line, "TXP %39s %47s %47s", id, word, name) == 3) {
                /* Attribution en cours a notre nom sans credit dans l'etat du jeu : on reclame de nouveau (idempotent). */
                if (std::strcmp(word, "ASSIGNED") == 0 && name[0] == 'R' && !coop::saves::HasMarker('C', id)) {
                    Entry* e = Find(id);
                    if (e != nullptr && e->m_Name[0] != '\0') {
                        e->m_Role = Role::Receiver;
                        Claim(*e);
                    }
                }
            } else if (std::sscanf(line, "TXT %39s %d", id, &giverPid) == 2) {
                if (Entry* e = Find(id); e != nullptr && giverPid != coop::session::g_LocalId)
                    e->m_Step = Step::Done;
            } else if (std::sscanf(line, "TXN %39s %d", id, &giverPid) == 2) {
                if (Entry* e = Find(id); e != nullptr && e->m_OwnDeposit && e->m_Step == Step::Offered) {
                    char msg[108];
                    std::snprintf(msg, sizeof(msg), "1 × %s refusé · L+R+X pour reprendre le dépôt", Label(e->m_Name));
                    coop::notify::Post(msg);
                }
            }
        }
    }

    bool OnLine(const char* line) {
        if (std::strncmp(line, "TXV ", 4) != 0 && std::strncmp(line, "TXA ", 4) != 0 && std::strncmp(line, "TXF ", 4) != 0
                && std::strncmp(line, "TXR ", 4) != 0 && std::strncmp(line, "TXP ", 4) != 0
                && std::strncmp(line, "TXT ", 4) != 0 && std::strncmp(line, "TXN ", 4) != 0)
            return false;
        if (!s_In.Push(line))
            Logging.Log("[botw-coop] transferts : file de reception pleine, ligne perdue");
        return true;
    }

    bool PopOutgoing(char* out, std::size_t cap) {
        return s_Out.Pop(out, cap);
    }

    void OnDisconnect() {
        g_Ledger.store(false, std::memory_order_release);
    }

    std::uint64_t FilterPad(std::uint64_t buttons) {
        const auto actions = (buttons & TradeChord) == TradeChord && g_Ledger.load(std::memory_order_relaxed)
            ? buttons & ActionButtons : 0;
        if (s_Pressed.exchange(actions, std::memory_order_relaxed) != actions && actions != 0 && (actions & (actions - 1)) == 0)
            s_Actions.fetch_or(actions, std::memory_order_release);
        return actions != 0 ? buttons & ~(TradeChord | actions) : buttons;
    }

    void OnFrame() {
        char line[176];
        for (int guard = 0; guard < 16 && s_In.Pop(line, sizeof(line)); guard++)
            Handle(line);
        const auto action = s_Actions.exchange(0, std::memory_order_acquire);
        if (!CanTouchInventory())
            return;
#ifdef COOP_REMOTE_PAD
        static int s_GiveSeen = 0;
        const int give = g_TestGive.load(std::memory_order_acquire);
        if (give != s_GiveSeen) {
            s_GiveSeen = give;
            Give();
        }
#endif
        if (action == Previous || action == Next) {
            if (SelectMaterial(action == Previous ? -1 : 1) == nullptr)
                coop::notify::Post("Aucun matériau à proposer");
        } else if (action == Offer) {
            Give();
        } else if (action == Accept || action == Decline || action == Reclaim) {
            ChooseOffer(action);
        }
        static char presented[33] = {};
        const bool ledger = g_Ledger.load(std::memory_order_acquire);
        if (Entry* offer = ledger ? FirstOffer(false) : nullptr) {
            if (std::strcmp(presented, offer->m_Id) != 0) {
                std::memcpy(presented, offer->m_Id, sizeof(presented));
                char msg[108];
                std::snprintf(msg, sizeof(msg), "Offre : 1 × %s · L+R+A accepter, L+R+B refuser", Label(offer->m_Name));
                coop::notify::Post(msg);
            }
        } else {
            presented[0] = '\0';
        }
        const auto now = coop::clock::NowMs();
        const auto loaded = coop::saves::ReadEvents().m_Loaded;
        for (Entry& e : s_Entries) {
            if (e.m_Step == Step::Restore)
                Restore(e);
            else if (ledger && e.m_Step == Step::Credit)
                Credit(e);
            else if (ledger && now >= e.m_RetryAt && e.m_LoadEpoch == loaded) {
                if (e.m_Step == Step::AwaitIntent && coop::saves::HasMarker('D', e.m_Id)) {
                    Send("TXO %.32s %.47s 1 0 0 0\n", e.m_Id, e.m_Name);
                    e.m_RetryAt = now + 1500;
                } else if (e.m_Step == Step::Claiming) {
                    Send("TXC %.32s\n", e.m_Id);
                    e.m_RetryAt = now + 1500;
                }
            }
        }
    }

}
