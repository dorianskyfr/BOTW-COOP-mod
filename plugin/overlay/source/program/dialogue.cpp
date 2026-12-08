#include "dialogue.hpp"

#include "clock.hpp"
#include "config.hpp"
#include "dialogue_rules.hpp"
#include "game.hpp"
#include "notify.hpp"
#include "session.hpp"

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>

#include <cmath>
#include <cstdio>
#include <cstring>

namespace coop::dialogue {

    namespace {
        /* Un même événement redemandé dans ce délai n'est ni réannoncé ni réaffiché (le jeu redemande
           parfois la même entrée en boucle tant qu'elle est refusée ; seules les acceptées passent ici). */
        constexpr std::uint64_t RepeatMs = 5000;

        struct Last {
            int m_From = -1;
            char m_Flow[48] = {};
            char m_Entry[48] = {};
            std::uint64_t m_Ms = 0;
        };
        Last s_Sent, s_Shown;
        std::uint32_t s_Logs = 0;

        bool Repeated(Last& last, int from, const char* flow, const char* entry) {
            const auto now = coop::clock::NowMs();
            const bool same = last.m_From == from && std::strcmp(last.m_Flow, flow) == 0 &&
                std::strcmp(last.m_Entry, entry) == 0 && now - last.m_Ms < RepeatMs;
            last.m_From = from;
            std::snprintf(last.m_Flow, sizeof(last.m_Flow), "%s", flow);
            std::snprintf(last.m_Entry, sizeof(last.m_Entry), "%s", entry);
            last.m_Ms = now;
            return same;
        }

        /* Distance au partenaire d'après ses positions reçues, -1 s'il n'est pas en jeu. */
        int PartnerDistance() {
            coop::session::Sample prev, last;
            std::uint64_t updates = 0;
            coop::game::PlayerState st;
            if (!coop::session::g_Remote.Snapshot(prev, last, updates) || !coop::game::ReadPlayer(st))
                return -1;
            if (coop::clock::NowMs() - last.m_TimeMs > 3000)
                return -1;
            const float dx = last.m_Mtx[3] - st.m_Pos[0], dy = last.m_Mtx[7] - st.m_Pos[1], dz = last.m_Mtx[11] - st.m_Pos[2];
            return static_cast<int>(std::sqrt(dx * dx + dy * dy + dz * dz));
        }
    }

    void OnLocalEvent(const char* flow, const char* entry, bool accepted, bool replay) {
        if (!accepted || replay || coop::config::g_Dialogue == static_cast<unsigned>(Mode::Individual))
            return;
        if (!IsConversation(flow, entry) || Repeated(s_Sent, 0, flow, entry))
            return;
        coop::cutscene::Demo talk;
        std::snprintf(talk.m_Event, sizeof(talk.m_Event), "%s", flow);
        std::snprintf(talk.m_Entry, sizeof(talk.m_Entry), "%s", entry);
        const bool pushed = g_Outgoing.Push(talk);
        if (s_Logs++ < 80)
            Logging.Log("[botw-coop] dialogue : %s / %s %s", flow, entry,
                pushed ? "annonce au partenaire" : "non annonce (file pleine)");
    }

    void OnFrame() {
        coop::cutscene::Demo talk;
        for (int n = 0; n < 4 && g_Incoming.Pop(talk); n++) {
            if (coop::config::g_Dialogue == static_cast<unsigned>(Mode::Individual))
                continue;
            if (Repeated(s_Shown, talk.m_From, talk.m_Event, talk.m_Entry))
                continue;
            char npc[32], label[48], name[64];
            NpcLabel(talk.m_Event, talk.m_Entry, npc);
            /* Nom du PNJ dans la langue du jeu (ActorType/NPC, « <acteur>_Name »), sinon le nom d'acteur. */
            std::snprintf(label, sizeof(label), "%s_Name", npc);
            if (!coop::notify::LookupMessage("ActorType/NPC", label, name, sizeof(name)))
                std::snprintf(name, sizeof(name), "%s", npc);
            const int dist = PartnerDistance();
            char text[112];
            if (dist >= 0)
                std::snprintf(text, sizeof(text), "J%d parle à %s (%d m)", talk.m_From, name, dist);
            else
                std::snprintf(text, sizeof(text), "J%d parle à %s", talk.m_From, name);
            coop::notify::Post(text);
            if (s_Logs++ < 80)
                Logging.Log("[botw-coop] dialogue du partenaire : J%d %s / %s, bandeau « %s »", talk.m_From,
                    talk.m_Event, talk.m_Entry, text);
        }
    }
}
