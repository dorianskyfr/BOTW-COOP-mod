#pragma once

/*
 * Vie des ennemis de carte (LIFE, enemy_life.cpp), deux a quatre joueurs.
 *
 * Avant le protocole 8, LIFE ne portait que la vie absolue apres le coup, et le recepteur gardait le minimum des
 * valeurs recues. Deux coups simultanes partis de la meme vie (13 -> 8 chez J1, 13 -> 8 chez J2) donnaient 8 : un
 * coup etait perdu. Depuis le protocole 8, LIFE porte aussi la vie avant le coup chez l'emetteur. Le recepteur
 * applique l'ecart a sa propre vie, sans jamais rester au-dessus de la valeur annoncee :
 *     nouvelle vie = min(annoncee, vie locale - (avant - annoncee)).
 * Chaque coup n'est annonce qu'une fois, par le jeu ou il a ete porte, et le relais ne le renvoie pas a l'emetteur :
 * pas de doublon. En retard sur l'emetteur (vie locale au-dessus de « avant »), la valeur annoncee s'impose, comme
 * avant. Verifie a la compilation (tools/test_enemy_life_rules.cpp).
 */

namespace coop::enemy_life {

    struct LifeReport {
        int m_Prev = -1; /* vie avant le coup chez l'emetteur ; -1 : ancien format (valeur absolue seule) */
        int m_New = 0;   /* vie apres le coup chez l'emetteur */
    };

    constexpr int ApplyLifeReport(int current, LifeReport r) {
        if (r.m_Prev < 0 || r.m_Prev < r.m_New)
            return current < r.m_New ? current : r.m_New;
        const int byDelta = current - (r.m_Prev - r.m_New);
        return byDelta < r.m_New ? byDelta : r.m_New;
    }

}
