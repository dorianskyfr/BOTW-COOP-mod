#pragma once

#include <cstddef>
#include <cstdint>

#include "game.hpp"

/*
 * Rencontres communes (docs/FIN_DU_JEU.md, tools/relay.py) : les ennemis de quete proteges (181, dont les Fleaux
 * et Ganon) restent individuels, sauf pendant une rencontre ouverte par le relais quand les deux joueurs sont
 * presents dans la meme carte. Alors seulement, les degats de chacun s'appliquent chez l'autre, par tentative.
 * L'IA, les cinematiques, les drapeaux et les recompenses restent locaux ; un joueur absent ne recoit rien.
 */
namespace coop::encounters {

    /* Fil du jeu, avant le passage des vies d'ennemis (enemy_life.cpp). */
    void BeginPass(std::uint64_t stageRevision);

    /* Fil du jeu : un ennemi de quete protege rencontre pendant ce passage. */
    void OnQuestEnemy(const coop::game::ActorInfo& info);

    /* Fil reseau : ENCON / ENCOFF / ENCD du relais. Vrai si la ligne est prise. */
    bool OnLine(const char* line);

    /* Fil reseau : invalide les messages du relais précédent. */
    void OnDisconnect();

    /* Fil reseau : prochaine ligne a envoyer (ENC, ENCD), terminee par \n. */
    bool PopOutgoing(const coop::game::LoadedStage& stage, char* out, std::size_t cap);

}
