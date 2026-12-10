#pragma once

#include <cstdint>

namespace coop::session {
    struct SpatialScope {
        std::uint64_t m_StageRevision = 0;
        std::uint64_t m_PeerTrack = 0;

        constexpr bool Matches(const SpatialScope& current) const {
            return m_PeerTrack != 0 && m_StageRevision == current.m_StageRevision
                && m_PeerTrack == current.m_PeerTrack;
        }
    };

    /*
     * Presence de plusieurs partenaires dans la carte locale (deux a quatre joueurs) : les pistes des partenaires
     * presents, place par place (0 = absent), melangees en une seule valeur. Avec un seul partenaire present en
     * place 0, c'est sa piste telle quelle : la regle a deux joueurs ne change pas. Toute arrivee, tout depart ou
     * tout rechargement d'un partenaire change la valeur ; 0 seulement si personne n'est la.
     */
    template <int N>
    constexpr std::uint64_t MixTracks(const std::uint64_t (&tracks)[N]) {
        std::uint64_t mix = 0;
        bool any = false;
        for (int k = 0; k < N; k++) {
            if (tracks[k] == 0)
                continue;
            /* Place incluse : le meme ensemble de pistes reparti autrement (promotion) donne une autre valeur. */
            mix = mix * 0x9E3779B97F4A7C15ull + tracks[k] + (k == 0 ? 0u : static_cast<std::uint64_t>(k) << 56);
            any = true;
        }
        return any && mix == 0 ? 1 : mix;
    }

}
