// Verification a la compilation de la portee de presence (spatial_scope.hpp), deux a quatre joueurs.
// aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_spatial_scope.cpp
#include "../plugin/overlay/source/program/spatial_scope.hpp"

using coop::session::MixTracks;
using coop::session::SpatialScope;

namespace {
    constexpr std::uint64_t Mix(std::uint64_t a, std::uint64_t b, std::uint64_t c) {
        const std::uint64_t t[3] = { a, b, c };
        return MixTracks(t);
    }

    // Personne : 0 (aucun envoi).
    static_assert(Mix(0, 0, 0) == 0);
    // Deux joueurs : le seul partenaire en place 0 donne sa piste telle quelle (regle d'avant inchangee).
    static_assert(Mix(7, 0, 0) == 7);
    static_assert(Mix(1, 0, 0) == 1);
    // Trois et quatre joueurs : chaque arrivee change la valeur.
    static_assert(Mix(7, 9, 0) != Mix(7, 0, 0));
    static_assert(Mix(7, 9, 12) != Mix(7, 9, 0));
    // Depart d'un partenaire secondaire, puis d'un principal : la valeur change.
    static_assert(Mix(7, 0, 12) != Mix(7, 9, 12));
    static_assert(Mix(0, 9, 12) != Mix(7, 9, 12));
    // Seul un partenaire secondaire present : non nul, distinct de la meme piste en place 0.
    static_assert(Mix(0, 9, 0) != 0);
    static_assert(Mix(0, 9, 0) != Mix(9, 0, 0));
    // Rechargement d'un partenaire (nouvelle piste) : la valeur change.
    static_assert(Mix(7, 10, 12) != Mix(7, 9, 12));
    // Meme pistes reparties autrement (promotion) : autre valeur.
    static_assert(Mix(9, 7, 0) != Mix(7, 9, 0));

    // Portee d'un evenement : seule la meme carte et la meme piste correspondent.
    static_assert(SpatialScope { 3, 7 }.Matches({ 3, 7 }));
    static_assert(!SpatialScope { 3, 7 }.Matches({ 4, 7 }));
    static_assert(!SpatialScope { 3, 7 }.Matches({ 3, 9 }));
    static_assert(!SpatialScope { 3, 0 }.Matches({ 3, 0 }));
}

int main() { return 0; }
