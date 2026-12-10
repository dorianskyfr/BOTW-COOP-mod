#pragma once

#include <atomic>
#include <cstddef>
#include <cstdint>

#include "remote_slots.hpp"

/*
 * Etat d'animation du joueur local, envoye avec sa position (message MTX, 13e valeur),
 * pour que le pantin de l'autre joueur montre escalade, nage, vol plane, chute, surf.
 *
 * Methode (d'apres botw-coop, docs/reverse-engineering.md « Player animation sequences ») :
 * un crochet sur ASList::startAnimationMaybe (main+0x149f24c) voit chaque sequence demarree ;
 * on garde celles du creneau 0 de la liste du joueur (acteur du joueur + 0x560). Noms des
 * sequences : ASList « Player » de GameROMPlayer (TitleBG.pack de la RomFS 1.9.0).
 */
namespace coop::anim_state {

    enum Category : std::uint8_t {
        Ground = 0,   /* au sol : le spectateur choisit attente / marche / course d'apres la vitesse */
        Climb,
        ClimbWait,
        Swim,
        SwimWait,
        SwimDash,
        Glide,
        Fall,
        Surf,
        Count,
    };

    /* Pose le crochet (au demarrage du plugin). */
    void Install();

    /* Fil du jeu, a chaque image : met a jour la liste de sequences du joueur local. */
    void OnFrame();

    /* Etat courant du joueur local. */
    std::uint8_t Local();

    /* Nom de la sequence du pantin pour un etat recu (nullptr pour Ground). */
    const char* PuppetSequence(std::uint8_t category);

    /* Etat annonce par chaque partenaire distant, par place (remote_slots.hpp ; fil reseau -> fil du
       jeu). g_Remote : place 0, partenaire principal. Ground vaut 0 : initialisation a zero. */
    inline std::atomic<std::uint8_t> g_Remotes[coop::session::MaxRemotePlayers] {};
    inline std::atomic<std::uint8_t>& g_Remote = g_Remotes[0];
    static_assert(Ground == 0);

    /*
     * Actions ponctuelles du joueur (attaques, tir, saut, parade ; NOTES 5.59) : code 1..N, message
     * ACT <code>. Le pantin joue la sequence correspondante (ASList de CoopPlayer) pendant holdMs.
     */
    const char* ActionSequence(std::uint8_t code, int& holdMs);

    /* Derniere action locale et compteur (fil du jeu -> fil reseau). */
    inline std::atomic<std::uint8_t> g_LocalAction { 0 };
    inline std::atomic<std::uint32_t> g_LocalActions { 0 };
    /* Derniere action de chaque partenaire distant et compteur, par place (fil reseau -> fil du jeu).
       g_RemoteAction(s) : place 0, partenaire principal. */
    inline std::atomic<std::uint8_t> g_RemoteActionBySlot[coop::session::MaxRemotePlayers] {};
    inline std::atomic<std::uint32_t> g_RemoteActionsBySlot[coop::session::MaxRemotePlayers] {};
    inline std::atomic<std::uint8_t>& g_RemoteAction = g_RemoteActionBySlot[0];
    inline std::atomic<std::uint32_t>& g_RemoteActions = g_RemoteActionsBySlot[0];

    /*
     * Outil de developpement (telemetrie de combat) : derniere sequence du creneau 0 d'une liste
     * surveillee, par exemple celle de Ganon pour reperer son laser (Attack_Eye_*) et sa chute.
     * Lecture seule : la sequence est toujours jouee. Watch(0) arrete la surveillance.
     */
    void Watch(std::uintptr_t list);
    /* Copie la derniere sequence vue et son numero (0 : aucune depuis Watch). Tout fil.
       startFrame (facultatif) recoit la valeur de Frames() au debut de cette sequence. */
    std::uint32_t Watched(char* out, std::size_t cap, std::uint32_t* startFrame = nullptr);
    /* Nombre d'images du jeu vues par OnFrame (horloge des essais chronometres en images). */
    std::uint32_t Frames();
    /* Points faibles allumes de la liste surveillee (Bete du Fleau) : bit n = WeakPointNN, bit 31 = WeakPointLast.
       events (facultatif) recoit le nombre de sequences On/Off vues. Remis a 0 quand la liste surveillee change. */
    std::uint32_t WeakMask(std::uint32_t* events = nullptr);
    struct BeastEyeMasks {
        std::uint32_t m_Active = 0;
        /* Masques prives dont DamageNN retire un bit. 0xffffffff = lecture indisponible. */
        std::uint32_t m_AfterDamageA = 0xffffffffu;
        std::uint32_t m_AfterDamageB = 0xffffffffu;
        std::uint32_t m_Replayed = 0;
    };
    /* Releve natif recent de cet acteur dans la visite courante. Bit 17 = WeakPointLast. */
    bool ReadBeastWeakPoints(std::uintptr_t actor, BeastEyeMasks& masks);
    constexpr unsigned SharedBeastEyeCount = 17;
    constexpr std::uint32_t SharedBeastEyes = (1u << SharedBeastEyeCount) - 1;

    constexpr std::uint32_t ReadyBeastEyes(std::uint32_t pending, const BeastEyeMasks& state, bool betweenGroups) {
        constexpr std::uint32_t NativeEyes = (1u << (SharedBeastEyeCount + 1)) - 1;
        if (state.m_Active > NativeEyes || state.m_AfterDamageA > NativeEyes || state.m_AfterDamageB > NativeEyes)
            return 0;
        const auto eligible = betweenGroups && state.m_Active == 0 && state.m_AfterDamageA == 0
            ? state.m_AfterDamageB : state.m_Active & state.m_AfterDamageA;
        return pending & eligible & state.m_AfterDamageB & SharedBeastEyes;
    }
    struct BeastEyeRequests {
        std::uint32_t m_Mask = 0;
        std::uint64_t m_Received[SharedBeastEyeCount] = {};
    };
    void RequestBeastEyes(std::uintptr_t actor, std::uint64_t visit, const BeastEyeRequests& eyes);
    void CancelBeastEyes();
    /* Essai : appels du jeu a getGanonBeastWeakPointIdxFromBody et dernier indice rendu (module de developpement). */
    std::uint32_t WeakIndexCalls(std::int32_t* last = nullptr);

}
