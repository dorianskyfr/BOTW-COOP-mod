// Verification a la compilation de l'application des vies d'ennemis recues (enemy_life_rules.hpp), 2 a 4 joueurs.
// aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_enemy_life_rules.cpp
#include "../plugin/overlay/source/program/enemy_life_rules.hpp"

using coop::enemy_life::ApplyLifeReport;
using coop::enemy_life::LifeReport;

namespace {
    // Applique les annonces recues dans l'ordre, a partir de la vie locale.
    template <int N>
    constexpr int Apply(int life, const LifeReport (&reports)[N]) {
        for (int i = 0; i < N; i++)
            life = ApplyLifeReport(life, reports[i]);
        return life;
    }

    // Ancien format (valeur seule) : minimum, comme avant.
    static_assert(ApplyLifeReport(13, { -1, 8 }) == 8);
    static_assert(ApplyLifeReport(5, { -1, 8 }) == 5);

    // Deux joueurs, coups successifs : rien ne change par rapport a la valeur absolue.
    static_assert(ApplyLifeReport(13, { 13, 8 }) == 8);
    static_assert(Apply(13, { LifeReport { 13, 8 }, LifeReport { 8, 3 } }) == 3);

    // Deux joueurs, coups simultanes de 5 a partir de 13 : chacun a deja 8 chez lui et recoit l'autre -> 3 des deux cotes.
    static_assert(ApplyLifeReport(8, { 13, 8 }) == 3);
    // Coups simultanes de forces differentes (J1 -5, J2 -2) : 13 - 7 = 6 chez les deux.
    static_assert(ApplyLifeReport(8, { 13, 11 }) == 6);
    static_assert(ApplyLifeReport(11, { 13, 8 }) == 6);

    // Trois joueurs, coups simultanes (-5, -2, -1) : 13 - 8 = 5 chez chacun, quel que soit l'ordre de reception.
    static_assert(Apply(8, { LifeReport { 13, 11 }, LifeReport { 13, 12 } }) == 5);   // J1 (a frappe -5)
    static_assert(Apply(11, { LifeReport { 13, 12 }, LifeReport { 13, 8 } }) == 5);  // J2 (a frappe -2)
    static_assert(Apply(12, { LifeReport { 13, 8 }, LifeReport { 13, 11 } }) == 5);  // J3 (a frappe -1)
    // Quatre joueurs : J4 n'a pas frappe et recoit les trois annonces -> 5 aussi.
    static_assert(Apply(13, { LifeReport { 13, 8 }, LifeReport { 13, 11 }, LifeReport { 13, 12 } }) == 5);

    // Recepteur en retard (il n'a pas encore vu un coup precedent) : la valeur annoncee s'impose, sans aller plus bas.
    static_assert(ApplyLifeReport(13, { 8, 3 }) == 3);
    // Annonce perimee (le recepteur est deja plus bas que l'emetteur ne l'etait) : l'ecart s'applique une seule fois.
    static_assert(ApplyLifeReport(2, { 13, 8 }) == -3); // l'appelant borne ensuite a 1 (ou 0 pour un boss)
    // Aucune annonce ne fait remonter la vie.
    static_assert(ApplyLifeReport(4, { 3, 8 }) == 4);
}

int main() { return 0; }
