#pragma once

#include <cstdio>

namespace coop::status {
    // Une position absente ou sur une autre carte ne donne aucune distance exploitable.
    inline void FormatDanger(char (&msg)[64], int peer, int life, int meters) {
        const int quarters = (life % 4) * 25;
        if (meters < 0)
            std::snprintf(msg, sizeof(msg), "Joueur %d en danger : %d,%02d cœurs", peer, life / 4, quarters);
        else
            std::snprintf(msg, sizeof(msg), "Joueur %d en danger : %d,%02d cœurs, %d m", peer, life / 4, quarters, meters);
    }
}
