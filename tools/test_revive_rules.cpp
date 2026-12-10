// Verification a la compilation du choix du sauveteur (revive_rules.hpp), deux a quatre joueurs.
// aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_revive_rules.cpp
#include "../plugin/overlay/source/program/revive_rules.hpp"

using coop::revive::PickRescuer;
using coop::revive::RescueCandidate;

namespace {
    constexpr int Range = 150;
    constexpr RescueCandidate Empty {};

    // Deux joueurs : le partenaire principal, vivant et a portee, releve Link (regle d'avant).
    constexpr RescueCandidate Duo[3] = { { 2, 12, 40, true }, Empty, Empty };
    static_assert(PickRescuer(Duo, Range) == 0);
    // Partenaire mort, trop loin, hors jeu ou de vie inconnue : Game Over.
    constexpr RescueCandidate DuoDead[3] = { { 2, 0, 40, true }, Empty, Empty };
    constexpr RescueCandidate DuoFar[3] = { { 2, 12, 151, true }, Empty, Empty };
    constexpr RescueCandidate DuoMenu[3] = { { 2, 12, 40, false }, Empty, Empty };
    constexpr RescueCandidate DuoUnknown[3] = { { 2, -1, 40, true }, Empty, Empty };
    static_assert(PickRescuer(DuoDead, Range) == -1);
    static_assert(PickRescuer(DuoFar, Range) == -1);
    static_assert(PickRescuer(DuoMenu, Range) == -1);
    static_assert(PickRescuer(DuoUnknown, Range) == -1);

    // Trois joueurs : le principal est mort, le secondaire releve (avant : Game Over).
    constexpr RescueCandidate Trio[3] = { { 2, 0, 10, true }, { 3, 20, 80, true }, Empty };
    static_assert(PickRescuer(Trio, Range) == 1);

    // Quatre joueurs : le plus proche des vivants a portee.
    constexpr RescueCandidate Four[3] = { { 2, 12, 90, true }, { 3, 4, 30, true }, { 4, 40, 60, true } };
    static_assert(PickRescuer(Four, Range) == 1);
    // A egalite de distance : le plus petit numero.
    constexpr RescueCandidate Tie[3] = { { 4, 12, 30, true }, { 2, 12, 30, true }, { 3, 12, 30, true } };
    static_assert(PickRescuer(Tie, Range) == 1);
    // Plusieurs joueurs a terre (vie 0) : ils ne peuvent relever personne.
    constexpr RescueCandidate Downed[3] = { { 2, 0, 5, true }, { 3, 0, 6, true }, { 4, 8, 149, true } };
    static_assert(PickRescuer(Downed, Range) == 2);
    constexpr RescueCandidate AllDown[3] = { { 2, 0, 5, true }, { 3, 0, 6, true }, { 4, 0, 7, true } };
    static_assert(PickRescuer(AllDown, Range) == -1);
}

int main() { return 0; }
