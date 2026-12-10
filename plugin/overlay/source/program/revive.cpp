#include "revive.hpp"

#include "clock.hpp"
#include "config.hpp"
#include "game.hpp"
#include "notify.hpp"
#include "revive_rules.hpp"
#include "session.hpp"
#include "status.hpp"

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>

#include <cmath>
#include <cstdint>
#include <cstdio>

namespace coop::revive {

    namespace {
        /*
         * tryRevive(player) -> bool, BOTW 1.9.0. D'apres botw-coop (reverse-engineering.md, « Link
         * while down » et paragraphe sur le gestionnaire de degats ; reecrit ici). Reverifie sur notre
         * image de main 1.9.0 (2026-11-14) : debut de fonction a 0xcead24 (sub sp / stp x29, x30) ;
         * un seul appel, a 0xca93f8, juste apres « vie <= 0 » (ldr w8, [x0] ; cmp w8, #0 ; b.gt) ;
         * s'il renvoie faux, saut a 0xca9b84 (chemin du Game Over).
         */
        constexpr std::uintptr_t TryRevive = 0xcead24;
        constexpr int ReviveLife = 12; /* quarts de cœur : 3 cœurs */

        std::uint64_t s_LastReviveMs = 0;
        int s_Revives = 0;

        /* Vie annoncee depuis moins de 10 s (message HP chaque seconde) : au-dela, inconnue. */
        constexpr std::uint64_t LifeFreshMs = 10000;

        /*
         * Un partenaire peut relever Link : en jeu (positions recues), vivant, assez pres ; a trois ou quatre,
         * n'importe lequel, le plus proche d'abord (revive_rules.hpp). rescuer : son numero.
         */
        bool PartnerCanSave(int& dist, int& rescuer, int& rescuerLife, const char*& why) {
            dist = -1;
            rescuer = 0;
            rescuerLife = -1;
            if (!coop::config::g_Revive) {
                why = "reglage revive=0";
                return false;
            }
            coop::game::PlayerState st;
            if (!coop::game::ReadPlayer(st)) {
                why = "position locale illisible";
                return false;
            }
            const std::uint64_t now = coop::clock::NowMs();
            RescueCandidate candidates[coop::session::MaxRemotePlayers];
            bool anyInGame = false;
            for (int k = 0; k < coop::session::MaxRemotePlayers; k++) {
                auto& c = candidates[k];
                const auto& remote = coop::session::g_Remotes[k];
                c.m_Id = remote.Id();
                if (c.m_Id <= 0)
                    continue;
                coop::session::Sample prev, last;
                std::uint64_t updates = 0;
                c.m_InGame = remote.Snapshot(prev, last, updates);
                if (c.m_InGame) {
                    anyInGame = true;
                    const float dx = last.m_Mtx[3] - st.m_Pos[0], dy = last.m_Mtx[7] - st.m_Pos[1], dz = last.m_Mtx[11] - st.m_Pos[2];
                    const float d = std::sqrt(dx * dx + dy * dy + dz * dz);
                    c.m_Dist = std::isfinite(d) && d < 200000.0f ? static_cast<int>(d) : -1;
                }
                const auto& life = coop::status::g_LifeBySlot[k];
                if (life.m_From.load() == c.m_Id && now - life.m_At.load() < LifeFreshMs)
                    c.m_Life = life.m_Life.load();
                Logging.Log("[botw-coop] sauvetage : candidat J%d (en jeu %d, vie %d quarts, %d m)", c.m_Id, c.m_InGame ? 1 : 0,
                    c.m_Life, c.m_Dist);
            }
            const int best = PickRescuer(candidates, coop::config::g_ReviveRangeM);
            if (best < 0) {
                why = anyInGame ? "aucun partenaire vivant a portee" : "pas de partenaire en jeu";
                return false;
            }
            dist = candidates[best].m_Dist;
            rescuer = candidates[best].m_Id;
            rescuerLife = candidates[best].m_Life;
            if (s_LastReviveMs != 0 && now - s_LastReviveMs < static_cast<std::uint64_t>(coop::config::g_ReviveDelayS) * 1000) {
                why = "sauvetage trop recent";
                return false;
            }
            return true;
        }

        HOOK_DEFINE_TRAMPOLINE(TryReviveHook) {
            static bool Callback(std::uintptr_t player) {
                g_LastReviveCallMs.store(coop::clock::NowMs());
                if (Orig(player)) {
                    Logging.Log("[botw-coop] sauvetage : Link releve par le jeu (fee ou Grace de Mipha)");
                    return true;
                }
                int dist = -1, rescuer = 0, rescuerLife = -1;
                const char* why = "";
                int life = -1, maxLife = -1;
                std::uintptr_t lifePtr = 0;
                if (!PartnerCanSave(dist, rescuer, rescuerLife, why) || !coop::game::GetPlayerLife(life, maxLife, lifePtr) || lifePtr == 0) {
                    Logging.Log("[botw-coop] sauvetage : refuse (%s, distance %d m) -> Game Over", why, dist);
                    return false;
                }
                const int restored = maxLife > 0 && maxLife < ReviveLife ? maxLife : ReviveLife;
                *reinterpret_cast<int*>(lifePtr) = restored;
                s_LastReviveMs = coop::clock::NowMs();
                s_Revives++;
                Logging.Log("[botw-coop] sauvetage : Link releve par le partenaire (J%d a %d m, vie %d quarts), vie %d -> %d quarts (n.%d)",
                    rescuer, dist, rescuerLife, life, restored, s_Revives);
                char msg[64];
                std::snprintf(msg, sizeof(msg), "Sauvé par Joueur %d ! (prochain dans %d s)", rescuer, coop::config::g_ReviveDelayS);
                coop::notify::Post(msg);
                g_PendingSavedBy.store(rescuer);
                g_PendingSaved.store(dist < 0 ? 0 : dist);
                return true;
            }
        };
    }

    void Install() {
        TryReviveHook::InstallAtOffset(TryRevive);
        Logging.Log("[botw-coop] sauvetage : crochet pose sur main+0x%lx", TryRevive);
    }

}
