#pragma once

#include <atomic>
#include <cstdint>

#include "remote_slots.hpp"

/*
 * Armure portee, montree sur le personnage du partenaire.
 *
 * Joueur local : les pieces portees sont des acteurs Armor_<id>_Head / _Head_B / _Upper /
 * _Lower poses sur Link (d'apres botw-coop, reverse-engineering.md, « Worn armor » ; a
 * reverifier ici). On les repere dans la liste des acteurs, a moins de 0,5 m de Link, et on
 * publie le CRC32 de leur nom (0 = rien) ; le fil reseau les envoie : GEAR <tete> <torse> <jambes>.
 *
 * Partenaire : pour chaque piece annoncee, l'acteur CoopGear_<modele> (genere depuis la RomFS
 * de l'utilisateur, tools/build_puppet.py, table content:/botw-coop/gear-map.bin) est cree,
 * pose chaque image sur la matrice du pantin et joue la meme sequence que lui.
 */
namespace coop::gear {

    constexpr int Slots = 3; /* 0 tete, 1 torse, 2 jambes */

    /* Ecrits par le fil du jeu (pieces du joueur local), lus par le fil reseau. */
    inline std::atomic<std::uint32_t> g_Local[Slots] = {};
    /* Ecrits par le fil reseau (message GEAR de chaque partenaire, rangé à sa place : remote_slots.hpp),
       lus par le fil du jeu. g_Remote : place 0, partenaire principal. */
    inline std::atomic<std::uint32_t> g_RemoteBySlot[coop::session::MaxRemotePlayers][Slots] = {};
    inline std::atomic<std::uint32_t> (&g_Remote)[Slots] = g_RemoteBySlot[0];

    /* Releve des pieces portees par le joueur local. Fil du jeu, chaque image. */
    void OnFrameLocal();

    /*
     * Pieces du partenaire de la place owner, posees sur son pantin. Fil du jeu, chaque image ou le
     * pantin est vivant. sequence : celle que joue le pantin ; restart : vrai si elle vient d'etre
     * (re)lancee. Renvoie vrai si une piece vient d'apparaitre : l'appelant relance alors la sequence
     * du pantin pour que corps et armure repartent ensemble.
     */
    bool OnFramePuppet(int owner, std::uintptr_t puppet, const float mtx[12], const char* sequence, bool restart);

    /* Le pantin de la place owner disparait (ou le partenaire part) : retire ses pieces. */
    void RemoveAll(int owner, bool deleteActors);

}
