#pragma once

/*
 * Source de la copie suivie d'un ennemi, de deux a quatre joueurs (feature/multiplayer-4).
 *
 * A deux, un seul autre joueur envoie des EMTX / EDST / EAS pour un ennemi : la derniere ligne recue etait
 * forcement la sienne. A trois ou quatre, celui qui fait foi envoie sa matrice et ses animations, les autres leur
 * distance, et pendant un changement de main deux copies peuvent se croire chacune maitresse. Sans tri, la copie
 * suivie sautait d'une matrice a l'autre, et une animation de l'ancien maitre pouvait etre rejouee apres la reprise.
 *
 * Regle : avec un bail recent du serveur (EOWN), seul le joueur designe fournit matrice et animations. Sans bail
 * (relais ancien ou silencieux), la source retenue est le joueur qui envoie une matrice fraiche et qui est le plus
 * proche de l'ennemi ; un autre ne la remplace que s'il est nettement plus proche (meme marge que le role local)
 * ou, a egalite, s'il a un plus petit numero. Fonctions sans etat : verifiees a la compilation
 * (tools/test_enemy_authority.cpp).
 */

namespace coop::enemy_life {

    struct SourceView {
        bool  m_Leased = false;      /* bail du serveur recent pour cet ennemi */
        int   m_LeaseOwner = 0;      /* joueur designe par ce bail */
        int   m_Source = 0;          /* joueur dont on garde la matrice (0 : aucun) */
        bool  m_SourceFresh = false; /* sa derniere matrice a moins de PosLifetimeUs */
        float m_SourceDist = 0.0f;   /* sa distance annoncee a l'ennemi */
    };

    /* EMTX de `from` (matrice complete, distance `dist`) : devient-il la copie suivie ? */
    constexpr bool AcceptMatrix(const SourceView& v, int from, float dist, float hysteresis) {
        if (from <= 0)
            return false;
        if (v.m_Leased)
            return from == v.m_LeaseOwner;
        if (v.m_Source == 0 || !v.m_SourceFresh || from == v.m_Source)
            return true;
        if (dist < v.m_SourceDist - hysteresis)
            return true;
        return dist <= v.m_SourceDist + hysteresis && from < v.m_Source;
    }

    /* EAS (animation) ou EDST (distance d'un joueur qui suit) de `from` : concerne-t-il la source retenue ? */
    constexpr bool AcceptFromSource(const SourceView& v, int from) {
        if (from <= 0)
            return false;
        if (v.m_Leased)
            return from == v.m_LeaseOwner;
        return v.m_Source == 0 || !v.m_SourceFresh || from == v.m_Source;
    }

    /* Changement de bail : la matrice gardee reste-t-elle utilisable ? Seulement si elle vient du nouveau maitre. */
    constexpr bool KeepMatrixAfterLease(int source, int newOwner) {
        return source != 0 && source == newOwner;
    }

}
