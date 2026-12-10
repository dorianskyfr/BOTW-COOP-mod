#include "status.hpp"

#include "clock.hpp"
#include "config.hpp"
#include "cutscene.hpp"
#include "game.hpp"
#include "meal_heal.hpp"
#include "notify.hpp"
#include "revive.hpp"
#include "session.hpp"
#include "world_sync.hpp"

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>

#include <cmath>
#include <cstdio>

namespace coop::status {

    namespace {
        std::uint64_t s_Frames = 0;
        int s_LastLogged = -2;
        int s_Logs = 0;
        bool s_Warned = false;
        std::uint64_t s_LastWarnMs = 0;
        std::uintptr_t s_LifePtr = 0;

        /* ---- Repas partages ---- */
        int s_MealPrevLife = -1;
        float s_MealPrevTime = -1.0f;
        int s_MealLogs = 0;

        /* Ligne du panneau pour le partenaire de la place slot : vie fraiche (moins de 4 s), distance et
           cap (huitiemes de tour, 0 = nord) depuis le joueur local. */
        HudPartner HudPartnerAt(int slot, std::uint64_t now, const coop::game::PlayerState* player) {
            HudPartner out;
            const auto& remote = coop::session::g_Remotes[slot];
            const auto& lifeState = g_LifeBySlot[slot];
            out.m_Peer = remote.Id();
            if (out.m_Peer == 0)
                return out;
            const bool haveLife = lifeState.m_From.load() == out.m_Peer && now - lifeState.m_At.load() < 4000;
            out.m_Life = haveLife ? lifeState.m_Life.load() : -1;
            out.m_MaxLife = haveLife ? lifeState.m_Max.load() : -1;
            const auto revivedAt = g_RemoteRevivedAt.load();
            out.m_Revived = g_RevivedPeer.load() == out.m_Peer && revivedAt != 0 && now - revivedAt < 4500;
            coop::session::Sample prev, last;
            std::uint64_t updates = 0;
            if (player != nullptr && remote.Snapshot(prev, last, updates)) {
                const float dx = last.m_Mtx[3] - player->m_Pos[0];
                const float dy = last.m_Mtx[7] - player->m_Pos[1];
                const float dz = last.m_Mtx[11] - player->m_Pos[2];
                const float distance = std::sqrt(dx * dx + dy * dy + dz * dz);
                if (std::isfinite(distance) && distance < 200000.0f) {
                    out.m_Meters = static_cast<int>(std::lround(distance));
                    if (dx * dx + dz * dz >= 1.0f) {
                        constexpr float OctantsPerRadian = 1.27323954f;
                        out.m_Direction = (static_cast<int>(std::lround(std::atan2(dx, -dz) * OctantsPerRadian)) + 8) % 8;
                    }
                }
            }
            return out;
        }

        void PublishDesktopHud(int localLife) {
            if (coop::config::g_DesktopHudPort.load(std::memory_order_relaxed) == 0)
                return;

            const auto now = coop::clock::NowMs();
            static float previousTime = -1.0f;
            static bool wasAdvancing = false;
            static bool shown = false;
            coop::game::WorldState world;
            const bool haveWorld = localLife > 0 && coop::game::ReadWorld(world);
            const bool advancing = haveWorld && previousTime >= 0.0f && world.m_Time != previousTime;
            previousTime = haveWorld ? world.m_Time : -1.0f;
            // L'etat de transition de la carte peut rester actif apres le retour au jeu.
            // Deux releves successifs evitent de confondre une reprise avec un recalage de l'heure.
            const bool gameplay = advancing && !coop::cutscene::IsEventActive();
            const bool visible = gameplay && wasAdvancing;
            wasAdvancing = gameplay;
            if (!visible) {
                if (shown)
                    g_Hud.Store({now});
                shown = false;
                return;
            }

            coop::game::PlayerState player;
            const bool havePlayer = coop::game::ReadPlayer(player);
            HudSample sample {};
            sample.m_TimeMs = now;
            sample.m_Visible = true;
            const HudPartner primary = HudPartnerAt(0, now, havePlayer ? &player : nullptr);
            sample.m_Peer = primary.m_Peer;
            sample.m_Life = primary.m_Life;
            sample.m_MaxLife = primary.m_MaxLife;
            sample.m_Meters = primary.m_Meters;
            sample.m_Direction = primary.m_Direction;
            sample.m_Revived = primary.m_Revived;
            for (int slot = 1; slot < coop::session::MaxRemotePlayers; slot++)
                sample.m_Others[slot - 1] = HudPartnerAt(slot, now, havePlayer ? &player : nullptr);
            g_Hud.Store(sample);
            shown = true;
        }

        /*
         * life : vie lue a cette image (avant mise a jour de g_LocalLife). Appele toutes les 15 images.
         * 1) Soin recu du partenaire : ajoute (sans depasser le maximum), et pas a un Link a terre.
         * 2) Hausse de vie avec l'heure du monde figee depuis le releve precedent (menu ouvert),
         *    sans recalage d'heure ni passage dans tryRevive recents : repas, envoye au partenaire.
         */
        void ShareMeals(int& life, int maxLife, std::uintptr_t lifePtr) {
            const int incoming = g_PendingMealIn.exchange(0);
            if (incoming > 0 && coop::config::g_Meal && life > 0 && maxLife > 0) {
                const int gain = SharedMealGain(life, maxLife, incoming);
                const int healed = life + gain;
                if (gain != 0)
                    *reinterpret_cast<int*>(lifePtr) = healed;
                Logging.Log("[botw-coop] repas : soin de %d quarts recu du joueur %d, vie %d -> %d", incoming, g_MealFrom.load(), life,
                    healed);
                char msg[64];
                /* Vie deja pleine : pas de « +0,00 cœurs » (essai ganon14), on le dit simplement. */
                if (gain == 0)
                    std::snprintf(msg, sizeof(msg), "Repas du joueur %d : vie déjà pleine", g_MealFrom.load());
                else
                    std::snprintf(msg, sizeof(msg), "Repas partagé par le joueur %d : +%d,%02d cœurs", g_MealFrom.load(),
                        gain / 4, (gain % 4) * 25);
                coop::notify::Post(msg);
                life = healed;
                s_MealPrevLife = healed; /* ce soin n'est pas un repas a renvoyer */
            }

            coop::game::WorldState world;
            const float time = coop::game::ReadWorld(world) ? world.m_Time : -1.0f;
            const std::uint64_t now = coop::clock::NowMs();
            const bool frozen = time >= 0.0f && s_MealPrevTime >= 0.0f && time == s_MealPrevTime;
            const bool adjusted = now - coop::world_sync::g_LastTimeAdjustMs.load() < 2000;
            const bool revived = now - coop::revive::g_LastReviveCallMs.load() < 3000;
            if (s_MealPrevLife > 0 && life > s_MealPrevLife && frozen && !adjusted && !revived && coop::config::g_Meal) {
                const int gain = life - s_MealPrevLife;
                if (coop::session::g_Remote.IsActive())
                    g_PendingMealOut.fetch_add(gain);
                if (s_MealLogs++ < 30)
                    Logging.Log("[botw-coop] repas : vie %d -> %d, heure figee a %.3f (menu) -> %s", s_MealPrevLife, life,
                        static_cast<double>(time), coop::session::g_Remote.IsActive() ? "partage avec le partenaire" : "pas de partenaire");
            }
            s_MealPrevLife = life;
            s_MealPrevTime = time;
        }
    }

    void OnFrame() {
#ifdef COOP_TEST_GODMODE
        /* OUTIL DE TEST : vie de Link remise a 80 quarts (20 cœurs) a chaque image, pour les essais pres
           d'ennemis avec les sauvegardes d'essai a 1,5 cœur (cp1, cp2 : Link tue avant le coffre du camp). */
        {
            int godLife = -1, godMax = -1;
            std::uintptr_t godPtr = 0;
            if (coop::game::IsWorldReady() && coop::game::GetPlayerLife(godLife, godMax, godPtr) && godPtr != 0 && godLife > 0 && godLife < 80)
                *reinterpret_cast<int*>(godPtr) = 80;
        }
#endif
#ifdef COOP_TEST_FULLHEALTH
        /* OUTIL DE TEST : vie remise a son maximum a chaque image. A pleine vie, le jeu laisse un quart de cœur apres
           un coup qui aurait ete fatal ; la valeur sauvegardee reste dans le maximum (collecte assistee pres du
           Lynel du mont de la Foudre). Une chute dans le vide ou la lave reste mortelle. */
        {
            int lifeNow = -1, lifeMax = -1;
            std::uintptr_t lifePtr = 0;
            if (coop::game::IsWorldReady() && coop::game::GetPlayerLife(lifeNow, lifeMax, lifePtr) && lifePtr != 0
                && lifeNow > 0 && lifeMax > 0 && lifeNow < lifeMax)
                *reinterpret_cast<int*>(lifePtr) = lifeMax;
        }
#endif
#ifdef COOP_TEST_LOG_ROTTAG
        /* OUTIL DE TEST : matrice de l'etiquette de rotation de Vah Medoh (DungeonRotateTagRemainsWind, HashId
           3142623564, placee en (0, 0, -4.5) dans RemainsWind_Static), journalisee quand elle change : pour voir
           si c'est elle qui porte l'inclinaison de la Creature. */
        if (s_Frames % 10 == 0 && coop::game::IsWorldReady()) {
            constexpr int N = 8;
            static const char* const names[N] = { "DungeonRotateTagRemainsWind", "DgnObj_IbutsuWindBody_A_01",
                "DgnObj_IbutsuWindWingL_A_01", "DgnObj_IbutsuWindWingR_A_01",
                "DungeonRotateTagRemainsFire", "DgnObj_IbutsuFireBody_A_01", "DgnObj_IbutsuFireHead_A_01", "DgnObj_IbutsuFireTail_A_01" };
            static const float spots[N][3] = { { 0.0f, 0.0f, -4.5f }, { 0.0f, 0.0f, 0.0f }, { 0.0f, 0.0f, 0.0f }, { 0.0f, 0.0f, 0.0f },
                { 0.0f, 8.0f, -12.0f }, { 0.0f, 0.0f, 0.0f }, { 0.0f, 0.0f, 0.0f }, { 0.0f, 0.0f, 0.0f } };
            static float s_Prev[N][12] = {};
            static int s_RotLogs = 0;
            for (int k = 0; k < N; k++) {
                const auto actor = coop::game::FindActor(names[k], spots[k], 60.0f);
                if (actor == 0)
                    continue;
                float m[12];
                coop::game::GetActorMtx(actor, m);
                bool changed = false;
                for (int i = 0; i < 12; i++)
                    changed |= std::fabs(m[i] - s_Prev[k][i]) > 0.0005f;
                if (changed && s_RotLogs++ < 600) {
                    Logging.Log("[botw-coop] essai rotation : %s %lx mtx [%.4f %.4f %.4f %.2f | %.4f %.4f %.4f %.2f | %.4f %.4f %.4f %.2f]",
                        names[k], actor, m[0], m[1], m[2], m[3], m[4], m[5], m[6], m[7], m[8], m[9], m[10], m[11]);
                    for (int i = 0; i < 12; i++)
                        s_Prev[k][i] = m[i];
                }
            }
        }
#endif
        if (++s_Frames % 15 != 0)
            return;
        int life = -1, maxLife = -1;
        std::uintptr_t ptr = 0;
        if (coop::game::IsWorldReady() && coop::game::GetPlayerLife(life, maxLife, ptr)) {
            s_LifePtr = ptr;
            ShareMeals(life, maxLife, ptr);
            g_LocalLife.store(life);
            g_LocalMax.store(maxLife);
            if (life != s_LastLogged && s_Logs++ < 20)
                Logging.Log("[botw-coop] cœurs : vie locale %d / %d quarts", life, maxLife);
            s_LastLogged = life;
        } else {
            s_LifePtr = 0;
            g_LocalLife.store(-1);
            s_MealPrevLife = -1;
        }
        PublishDesktopHud(s_LifePtr != 0 ? life : -1);

        /* Alerte : partenaire a un quart de ses cœurs ou a 2 cœurs (8 quarts), le plus haut des deux. */
        const int rl = g_RemoteLife.load(), rm = g_RemoteMax.load();
        if (rl < 0 || rm <= 0 || !coop::session::g_Remote.IsActive())
            return;
        const int low = rm / 4 > 8 ? rm / 4 : 8;
        if (rl > rm * 2 / 5)
            s_Warned = false;
        const std::uint64_t now = coop::clock::NowMs();
        if (rl > 0 && rl <= low && !s_Warned && now - s_LastWarnMs > 30000) {
            s_Warned = true;
            s_LastWarnMs = now;
            coop::game::PlayerState st;
            coop::session::Sample prev, last;
            std::uint64_t updates = 0;
            int dist = -1;
            if (coop::game::ReadPlayer(st) && coop::session::g_Remote.Snapshot(prev, last, updates)) {
                const float dx = last.m_Mtx[3] - st.m_Pos[0], dy = last.m_Mtx[7] - st.m_Pos[1], dz = last.m_Mtx[11] - st.m_Pos[2];
                dist = static_cast<int>(std::sqrt(dx * dx + dy * dy + dz * dz));
            }
            char msg[64];
            std::snprintf(msg, sizeof(msg), "Joueur %d en danger : %d,%02d cœurs, %d m", coop::session::g_Remote.Id(),
                rl / 4, (rl % 4) * 25, dist);
            coop::notify::Post(msg);
        }
    }

    void DebugHurtSelf() {
        if (s_LifePtr != 0) {
            *reinterpret_cast<int*>(s_LifePtr) = 4;
            Logging.Log("[botw-coop] cœurs : essai, vie locale mise a 4 quarts");
        }
    }

}
