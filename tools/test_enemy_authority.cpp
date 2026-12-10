// Verification a la compilation de la source suivie d'un ennemi (enemy_authority.hpp), deux a quatre joueurs.
// aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_enemy_authority.cpp
#include "../plugin/overlay/source/program/enemy_authority.hpp"

using coop::enemy_life::AcceptFromSource;
using coop::enemy_life::AcceptMatrix;
using coop::enemy_life::KeepMatrixAfterLease;
using coop::enemy_life::SourceView;

namespace {
    constexpr float H = 2.0f; // PosHysteresis

    constexpr SourceView Leased(int owner, int source = 0, bool fresh = false, float dist = 0.0f) {
        return SourceView { true, owner, source, fresh, dist };
    }
    constexpr SourceView Free(int source, bool fresh, float dist) {
        return SourceView { false, 0, source, fresh, dist };
    }

    // Deux joueurs, avec bail : J2 fait foi, ses matrices et animations passent (regle d'avant inchangee).
    static_assert(AcceptMatrix(Leased(2), 2, 10.0f, H));
    static_assert(AcceptFromSource(Leased(2), 2));
    // Deux joueurs sans bail : le seul autre joueur est toujours accepte, quelle que soit sa distance.
    static_assert(AcceptMatrix(Free(0, false, 0.0f), 2, 50.0f, H));
    static_assert(AcceptMatrix(Free(2, true, 5.0f), 2, 50.0f, H));
    static_assert(AcceptFromSource(Free(2, true, 5.0f), 2));

    // Trois joueurs, bail a J2 : J3 qui se croit encore maitre n'est ni suivi ni rejoue.
    static_assert(!AcceptMatrix(Leased(2, 2, true, 8.0f), 3, 1.0f, H));
    static_assert(!AcceptFromSource(Leased(2, 2, true, 8.0f), 3));
    // ... et la distance d'un tiers qui suit (EDST de J3) ne remplace pas celle du maitre.
    static_assert(!AcceptFromSource(Leased(2, 2, true, 8.0f), 3));

    // Quatre joueurs, changement de main J2 -> J4 : la matrice de J2 n'est plus suivie, celle de J4 l'est.
    static_assert(!KeepMatrixAfterLease(2, 4));
    static_assert(KeepMatrixAfterLease(4, 4));
    static_assert(!KeepMatrixAfterLease(0, 4));
    static_assert(AcceptMatrix(Leased(4), 4, 30.0f, H));
    static_assert(!AcceptMatrix(Leased(4), 2, 3.0f, H));
    // Animation tardive de l'ancien maitre apres le changement : refusee.
    static_assert(!AcceptFromSource(Leased(4), 2));
    // Le bail revient a nous (J1) : aucun autre ne fournit de copie suivie.
    static_assert(!AcceptMatrix(Leased(1), 2, 1.0f, H));
    static_assert(!AcceptMatrix(Leased(1), 3, 1.0f, H));
    static_assert(!AcceptFromSource(Leased(1), 4));

    // Sans bail, trois joueurs se croyant maitres : le plus proche garde la source, sans va-et-vient.
    static_assert(!AcceptMatrix(Free(2, true, 10.0f), 3, 11.0f, H));  // J3 plus loin
    static_assert(!AcceptMatrix(Free(2, true, 10.0f), 3, 9.0f, H));   // J3 a peine plus pres : marge
    static_assert(AcceptMatrix(Free(2, true, 10.0f), 3, 7.0f, H));    // J3 nettement plus pres
    static_assert(AcceptMatrix(Free(3, true, 10.0f), 2, 10.5f, H));   // egalite : plus petit numero
    static_assert(!AcceptMatrix(Free(2, true, 10.0f), 3, 10.5f, H));  // egalite : le plus grand ne prend pas
    // Source perimee (ancien maitre parti ou silencieux) : le premier qui envoie une matrice la reprend.
    static_assert(AcceptMatrix(Free(2, false, 1.0f), 4, 90.0f, H));
    static_assert(AcceptFromSource(Free(2, false, 1.0f), 4));
    static_assert(!AcceptFromSource(Free(2, true, 1.0f), 4));

    // Identifiant invalide (ligne sans emetteur) : jamais accepte.
    static_assert(!AcceptMatrix(Free(0, false, 0.0f), 0, 1.0f, H));
    static_assert(!AcceptFromSource(Leased(0), 0));
}

int main() { return 0; }
