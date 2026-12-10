#pragma once

/*
 * Sauvetage a deux, trois ou quatre joueurs (revive.cpp, NOTES 5.37).
 *
 * A la mort de Link, si ni fee ni Grace de Mipha ne le sauvent, un partenaire peut le relever. A deux, seul le
 * partenaire principal comptait. A trois ou quatre, tout partenaire en jeu, vivant et assez pres peut le faire :
 * le plus proche est retenu, puis le plus petit numero a egalite. Le sauvetage est decide une seule fois, par le
 * jeu de celui qui tombe (un seul appel de tryRevive par mort) : deux sauveteurs ne peuvent pas relever deux fois
 * le meme joueur, et le delai entre deux sauvetages reste propre a chaque joueur. Le sauveteur retenu est annonce
 * dans SAVED, pour que lui seul se voie crediter. Verifie a la compilation (tools/test_revive_rules.cpp).
 */

namespace coop::revive {

    struct RescueCandidate {
        int  m_Id = 0;        /* numero du partenaire (0 : place vide) */
        int  m_Life = -1;     /* sa vie annoncee, en quarts (-1 inconnue) */
        int  m_Dist = -1;     /* sa distance a nous, en metres (-1 inconnue) */
        bool m_InGame = false; /* positions recues (en jeu) */
    };

    constexpr bool CanRescue(const RescueCandidate& c, int range) {
        return c.m_Id > 0 && c.m_InGame && c.m_Life > 0 && c.m_Dist >= 0 && c.m_Dist <= range;
    }

    /* Indice du sauveteur retenu, -1 si personne ne peut relever Link. */
    template <int N>
    constexpr int PickRescuer(const RescueCandidate (&c)[N], int range) {
        int best = -1;
        for (int i = 0; i < N; i++) {
            if (!CanRescue(c[i], range))
                continue;
            if (best < 0 || c[i].m_Dist < c[best].m_Dist || (c[i].m_Dist == c[best].m_Dist && c[i].m_Id < c[best].m_Id))
                best = i;
        }
        return best;
    }

}
