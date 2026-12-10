// Verification a la compilation du ramassage simultane d'un objet partage (drop_rules.hpp), deux a quatre joueurs.
// aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_drop_rules.cpp
#include "../plugin/overlay/source/program/drop_rules.hpp"

using coop::weapons::KeepsDuplicate;

namespace {
    // Nombre de joueurs qui gardent l'objet quand `pickers` le ramassent ensemble ; chacun ne voit que les autres.
    template <int N>
    constexpr int Keepers(int owner, const int (&pickers)[N]) {
        int kept = 0;
        for (int i = 0; i < N; i++) {
            bool keeps = true;
            for (int j = 0; j < N; j++)
                if (j != i && !KeepsDuplicate(pickers[i], owner, pickers[j]))
                    keeps = false;
            kept += keeps ? 1 : 0;
        }
        return kept;
    }

    // Deux joueurs : regle d'avant inchangee (celui qui a lache garde, l'autre retire).
    static_assert(KeepsDuplicate(1, 1, 2));
    static_assert(!KeepsDuplicate(2, 1, 1));
    static_assert(KeepsDuplicate(2, 2, 1));
    static_assert(!KeepsDuplicate(1, 2, 2));

    // Trois joueurs : J1 lache, J2 et J3 ramassent ensemble -> J2 garde, J3 retire (l'objet ne disparait plus).
    static_assert(KeepsDuplicate(2, 1, 3));
    static_assert(!KeepsDuplicate(3, 1, 2));
    // Le lanceur recupere son objet en meme temps qu'un autre : il garde toujours le sien.
    static_assert(KeepsDuplicate(3, 3, 1));
    static_assert(!KeepsDuplicate(1, 3, 3));

    // Exactement un exemplaire garde, quels que soient le lanceur et les ramasseurs.
    static_assert(Keepers(1, { 2, 3 }) == 1);
    static_assert(Keepers(1, { 1, 2 }) == 1);
    static_assert(Keepers(4, { 2, 3, 4 }) == 1);
    static_assert(Keepers(1, { 2, 3, 4 }) == 1);
    static_assert(Keepers(2, { 1, 2, 3, 4 }) == 1);
    static_assert(Keepers(3, { 4, 1 }) == 1);

    // Butin d'un ennemi tue en meme temps dans plusieurs mondes : un seul garde le sien (le plus petit numero).
    using coop::weapons::YieldsLoot;
    template <int N>
    constexpr int LootKeepers(const int (&killers)[N]) {
        int kept = 0;
        for (int i = 0; i < N; i++) {
            bool yields = false;
            for (int j = 0; j < N; j++)
                yields |= j != i && YieldsLoot(killers[i], killers[j]);
            kept += !yields;
        }
        return kept;
    }
    static_assert(LootKeepers({ 1, 2 }) == 1);           // essai r3c : J1 et J2, J2 cede
    static_assert(!YieldsLoot(1, 2) && YieldsLoot(2, 1));
    static_assert(LootKeepers({ 3, 4, 2 }) == 1);
    static_assert(LootKeepers({ 1, 2, 3, 4 }) == 1);
    static_assert(!YieldsLoot(2, 2));                   // notre propre annonce
    static_assert(!YieldsLoot(2, 0) && !YieldsLoot(0, 1)); // emetteur inconnu, hors session
}

int main() { return 0; }
