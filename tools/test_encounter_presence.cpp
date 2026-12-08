// Compiler et exécuter sur l'hôte avec un compilateur C++17.
#include "../plugin/overlay/source/program/encounter_presence.hpp"

#include <cassert>
#include <cstdio>

using coop::encounters::InRange;

static float Sq(float d) { return d * d; }

int main() {
    // Entrée : 60 m.
    assert(InRange(Sq(59.0f), false));
    assert(!InRange(Sq(61.0f), false));
    // Essai ganon08 : Ganon a 81 m d'un participant ; la tentative ne doit plus se fermer.
    assert(InRange(Sq(81.3f), true));
    assert(InRange(Sq(159.0f), true));
    // Au-delà du maintien, le joueur quitte la rencontre (boss parti ou joueur hors de l'arène).
    assert(!InRange(Sq(161.0f), true));
    // Un joueur arrivé tard n'entre qu'à 60 m, même si le boss est à 81 m.
    assert(!InRange(Sq(81.3f), false));
    std::puts("presence des rencontres : OK");
    return 0;
}
