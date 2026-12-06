#include "transfers.hpp"

#include "clock.hpp"
#include "config.hpp"
#include "cutscene.hpp"
#include "game.hpp"
#include "notify.hpp"
#include "saves.hpp"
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

        enum class Role : std::uint8_t { None, Giver, Receiver };
        enum class Step : std::uint8_t {
            Idle,
            AwaitIntent,   /* donneur : objet retire, marqueur D pose, TXO envoye */
            Restore,       /* donneur : TXO refuse, objet a rendre quand aucune sauvegarde n'est en cours */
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
                if (e.m_Step == Step::Done && (oldest == nullptr || e.m_SinceMs < oldest->m_SinceMs))
                    oldest = &e;
            }
            if (oldest == nullptr)
                return nullptr;
            *oldest = Entry {};
            std::snprintf(oldest->m_Id, sizeof(oldest->m_Id), "%s", id);
            return oldest;
        }

        void Send(const char* fmt, const char* a, const char* b = "") {
            char line[176];
            std::snprintf(line, sizeof(line), fmt, a, b);
            if (!s_Out.Push(line))
                Logging.Log("[botw-coop] transferts : file d'envoi pleine, ligne perdue : %s", line);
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

        void Give() {
            if (!g_Ledger.load(std::memory_order_acquire) || coop::saves::ProfileId() == nullptr) {
                coop::notify::Post("Échange impossible : relais sans journal");
                return;
            }
            if (!coop::saves::ProvenanceKnown()) {
                coop::notify::Post("Échange suspendu : sauvegardez d'abord la partie");
                return;
            }
            static coop::game::PouchEntry pouch[160];
            const int n = coop::game::ReadPouch(pouch, 160, 1u << MaterialType);
            const coop::game::PouchEntry* pick = nullptr;
            for (int i = 0; i < n && pick == nullptr; i++)
                if (pouch[i].m_Value >= 1 && ValidName(pouch[i].m_Name))
                    pick = &pouch[i];
            if (pick == nullptr) {
                coop::notify::Post("Aucun matériau à donner");
                return;
            }
            char id[33];
            NewId(id);
            Entry* e = Allocate(id);
            if (e == nullptr) {
                coop::notify::Post("Trop d'échanges en cours");
                return;
            }
            int before = -1, after = -1;
            if (!coop::game::RemoveInventoryItem(pick->m_Name, 0, before, after)) {
                e->m_Role = Role::None;
                Logging.Log("[botw-coop] transferts : retrait de %s impossible", pick->m_Name);
                return;
            }
            coop::game::SavePouchToGameData();
            char name[48];
            std::snprintf(name, sizeof(name), "%s", pick->m_Name);
            if (!coop::saves::AddMarker('D', id, name)) {
                /* Liste pleine : on rend l'objet tout de suite (rien n'a ete annonce). */
                coop::game::AddInventoryItem(name, 1, before, after);
                coop::game::SavePouchToGameData();
                e->m_Role = Role::None;
                coop::notify::Post("Échange impossible : trop de transferts gardés");
                return;
            }
            std::snprintf(e->m_Name, sizeof(e->m_Name), "%s", name);
            e->m_Role = Role::Giver;
            e->m_Step = Step::AwaitIntent;
            e->m_SinceMs = coop::clock::NowMs();
            Send("TXO %s %s 1 0 0 0\n", id, name);
            Logging.Log("[botw-coop] transferts : don %.8s de %s (inventaire %d -> %d), envoye a la prochaine sauvegarde", id, name, before, after);
            char msg[96];
            std::snprintf(msg, sizeof(msg), "%s : partira à votre prochaine sauvegarde", Label(name));
            coop::notify::Post(msg);
        }

        void Restore(Entry& e) {
            int before = -1, after = -1;
            const bool ok = coop::game::AddInventoryItem(e.m_Name, 1, before, after);
            coop::game::SavePouchToGameData();
            coop::saves::RemoveMarker('D', e.m_Id);
            Logging.Log("[botw-coop] transferts : don %.8s refuse, %s rendu (%s)", e.m_Id, e.m_Name, ok ? "ok" : "ECHEC");
            char msg[96];
            std::snprintf(msg, sizeof(msg), "Échange refusé : %s rendu", Label(e.m_Name));
            coop::notify::Post(msg);
            e.m_Step = Step::Done;
        }

        void Credit(Entry& e) {
            if (coop::saves::HasMarker('C', e.m_Id)) {  /* attribution recue deux fois : deja credite */
                e.m_Step = Step::Done;
                return;
            }
            /* Un point a ete charge depuis l'attribution : le relais a remis l'objet en depot (essai tx3) ; on attend
               sa nouvelle offre au lieu de crediter sur une attribution perimee. */
            if (e.m_LoadEpoch != coop::saves::ReadEvents().m_Loaded) {
                Logging.Log("[botw-coop] transferts : attribution %.8s perimee par un chargement, nouvelle reclamation attendue", e.m_Id);
                e.m_Role = Role::None;
                return;
            }
            int before = -1, after = -1;
            const bool ok = coop::game::AddInventoryItem(e.m_Name, 1, before, after);
            coop::game::SavePouchToGameData();
            if (!ok || !coop::saves::AddMarker('C', e.m_Id, e.m_Name)) {
                Logging.Log("[botw-coop] transferts : credit %.8s de %s en ECHEC (ajout %d, marqueur)", e.m_Id, e.m_Name, ok);
                return;  /* reessai a l'image suivante */
            }
            Logging.Log("[botw-coop] transferts : %s recu (transfert %.8s, inventaire %d -> %d), livre a la prochaine sauvegarde",
                        e.m_Name, e.m_Id, before, after);
            char msg[96];
            std::snprintf(msg, sizeof(msg), "Reçu de votre partenaire : %s", Label(e.m_Name));
            coop::notify::Post(msg);
            e.m_Step = Step::Done;
        }

        /* Une ligne du relais, sur le fil du jeu. */
        void Handle(const char* line) {
            char id[40] = {}, word[48] = {}, name[48] = {}, giver[40] = {};
            int giverPid = 0, count = 0, durability = 0, value = 0;
            unsigned modifier = 0;
            const char* profile = coop::saves::ProfileId();
            if (std::sscanf(line, "TXV %39s %d %47s %d %d %x %d %39s", id, &giverPid, name, &count, &durability, &modifier, &value, giver) >= 7) {
                if (!ValidId(id) || !ValidName(name) || count != 1)
                    return;
                if (profile != nullptr && std::strncmp(giver, profile, 32) == 0)
                    return;  /* notre propre depot : on ne le reprend pas automatiquement */
                if (coop::saves::HasMarker('C', id))
                    return;
                /* Toute offre d'un objet que l'etat du jeu n'a pas credite relance la reclamation, meme si un credit etait
                   en attente : l'offre signifie que le relais l'a remis en depot (essai tx3). */
                Entry* e = Allocate(id);
                if (e == nullptr)
                    return;
                std::snprintf(e->m_Name, sizeof(e->m_Name), "%s", name);
                e->m_Role = Role::Receiver;
                e->m_Step = Step::Claiming;
                e->m_SinceMs = coop::clock::NowMs();
                Send("TXC %s\n", id);
                Logging.Log("[botw-coop] transferts : %s en depot (joueur %d), reclamation %.8s", name, giverPid, id);
            } else if (std::sscanf(line, "TXA %39s %47s", id, word) == 2) {
                Entry* e = Find(id);
                if (e == nullptr)
                    return;
                if (e->m_Role == Role::Receiver && e->m_Step == Step::Claiming
                        && (std::strcmp(word, "ASSIGNED") == 0 || std::strcmp(word, "DELIVERED") == 0)) {
                    e->m_Step = Step::Credit;
                    e->m_LoadEpoch = coop::saves::ReadEvents().m_Loaded;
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
                else if (e->m_Role == Role::Receiver && e->m_Step == Step::Claiming)
                    e->m_Role = Role::None;  /* deja attribue ou echanges suspendus : le relais reproposera */
            } else if (std::sscanf(line, "TXR %39s %47s", id, word) == 2) {
                Logging.Log("[botw-coop] transferts : reconciliation %.8s -> %s", id, word);
                if (std::strcmp(word, "remis_en_depot") == 0)
                    if (Entry* e = Find(id); e != nullptr && e->m_Role == Role::Receiver)
                        e->m_Role = Role::None;  /* credit en attente annule : la nouvelle offre suivra */
                if (std::strcmp(word, "divergence") == 0)
                    coop::notify::Post("Échange en divergence : résolution manuelle requise");
            } else if (std::sscanf(line, "TXP %39s %47s %47s", id, word, name) == 3) {
                /* Attribution en cours a notre nom sans credit dans l'etat du jeu : on reclame de nouveau (idempotent). */
                if (std::strcmp(word, "ASSIGNED") == 0 && name[0] == 'R' && !coop::saves::HasMarker('C', id)) {
                    Entry* e = Find(id);
                    if (e != nullptr && e->m_Name[0] != '\0') {
                        e->m_Role = Role::Receiver;
                        e->m_Step = Step::Claiming;
                        Send("TXC %s\n", id);
                    }
                }
            }
        }
    }

    bool OnLine(const char* line) {
        if (std::strncmp(line, "TXV ", 4) != 0 && std::strncmp(line, "TXA ", 4) != 0 && std::strncmp(line, "TXF ", 4) != 0
                && std::strncmp(line, "TXR ", 4) != 0 && std::strncmp(line, "TXP ", 4) != 0)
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

    void OnFrame() {
        char line[176];
        for (int guard = 0; guard < 16 && s_In.Pop(line, sizeof(line)); guard++)
            Handle(line);
        static int s_GiveSeen = 0;
        const int give = g_TestGive.load(std::memory_order_acquire);
        if (give != s_GiveSeen && CanTouchInventory()) {
            s_GiveSeen = give;
            Give();
        }
        if (!CanTouchInventory())
            return;
        for (Entry& e : s_Entries) {
            if (e.m_Step == Step::Restore)
                Restore(e);
            else if (e.m_Step == Step::Credit)
                Credit(e);
        }
    }

}
