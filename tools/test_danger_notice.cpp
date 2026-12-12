#include "../plugin/overlay/source/program/danger_notice.hpp"
#include <cassert>
#include <cstring>

int main() {
    char msg[64];
    coop::status::FormatDanger(msg, 2, 8, -1);
    assert(std::strcmp(msg, "Joueur 2 en danger : 2,00 cœurs") == 0);
    coop::status::FormatDanger(msg, 1, 3, 0);
    assert(std::strcmp(msg, "Joueur 1 en danger : 0,75 cœurs, 0 m") == 0);
    coop::status::FormatDanger(msg, 2, 5, 21);
    assert(std::strcmp(msg, "Joueur 2 en danger : 1,25 cœurs, 21 m") == 0);
}
