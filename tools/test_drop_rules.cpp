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
}

int main() { return 0; }
