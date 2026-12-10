#pragma once

#include <atomic>
#include <cstdint>

#include "remote_slots.hpp"
#include "seqvalue.hpp"

/*
 * Cœurs des joueurs : chacun envoie sa vie (quarts de cœur) et son maximum (message HP, 1 fois
 * par seconde) ; quand le partenaire tombe a un quart de ses cœurs ou a 2 cœurs, un bandeau le
 * dit, avec la distance (une fois, jusqu'a ce qu'il repasse au-dessus de 40 %, et au plus toutes
 * les 30 s). Idee et seuils d'apres botw-coop (README, « Partner hearts »).
 */
namespace coop::status {

    /* Fil du jeu, a chaque image. */
    void OnFrame();

    /* Vie locale lue (quarts de cœur), -1 si inconnue. Lue par le fil reseau. */
    inline std::atomic<int> g_LocalLife { -1 };
    inline std::atomic<int> g_LocalMax { -1 };

    /* Vie annoncee par chaque partenaire, rangee a sa place (remote_slots.hpp ; fil reseau -> fil du jeu).
       g_Remote* : place 0, partenaire principal. */
    struct PartnerLife {
        std::atomic<int> m_Life { -1 };
        std::atomic<int> m_Max { -1 };
        std::atomic<int> m_From { 0 };
        std::atomic<std::uint64_t> m_At { 0 };
    };
    inline PartnerLife g_LifeBySlot[coop::session::MaxRemotePlayers];
    inline std::atomic<int>& g_RemoteLife = g_LifeBySlot[0].m_Life;
    inline std::atomic<int>& g_RemoteMax = g_LifeBySlot[0].m_Max;
    inline std::atomic<int>& g_RemoteLifeFrom = g_LifeBySlot[0].m_From;
    inline std::atomic<std::uint64_t>& g_RemoteLifeAt = g_LifeBySlot[0].m_At;
    /* Dernier sauvetage annonce (SAVED) : joueur releve, a n'importe quelle place, et instant. */
    inline std::atomic<std::uint64_t> g_RemoteRevivedAt { 0 };
    inline std::atomic<int> g_RevivedPeer { 0 };

    /* Partenaire affiche dans le panneau Windows : ligne HUD1 (principal), HUD2 (places 1 et 2). */
    struct HudPartner {
        int m_Peer = 0;
        int m_Life = -1;
        int m_MaxLife = -1;
        int m_Meters = -1;
        int m_Direction = -1;
        bool m_Revived = false;
    };

    struct HudSample {
        std::uint64_t m_TimeMs = 0;
        bool m_Visible = false;
        int m_Peer = 0;
        int m_Life = -1;
        int m_MaxLife = -1;
        int m_Meters = -1;
        int m_Direction = -1;
        bool m_Revived = false;
        HudPartner m_Others[coop::session::MaxRemotePlayers - 1];
    };
    inline coop::SeqValue<HudSample> g_Hud;

    /* Outil de test (-DCOOP_REMOTE_PAD) : met la vie locale a 4 quarts (1 cœur). */
    void DebugHurtSelf();

    /*
     * Repas partages (NOTES 5.39) : une hausse de vie pendant que l'heure du monde est figee (menu
     * ouvert : on mange depuis l'inventaire, d'apres botw-coop, « pause menu stops the world ») est
     * un repas ; le gain est envoye au partenaire (MEAL <quarts>), qui est soigne d'autant.
     */
    inline std::atomic<int> g_PendingMealOut { 0 };  /* fil du jeu -> fil reseau, quarts a envoyer */
    inline std::atomic<int> g_PendingMealIn { 0 };   /* fil reseau -> fil du jeu, quarts a ajouter */
    inline std::atomic<int> g_MealFrom { 0 };

}
