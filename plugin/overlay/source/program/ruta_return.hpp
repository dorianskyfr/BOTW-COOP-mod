#pragma once

#include <atomic>
#include <cstdint>
#include <string_view>

namespace coop::ruta_return {
    /* Une ancienne partie invitee peut avoir libere Ruta sans avoir fait changer
       Sidon de placement. Toute lecture inconnue garde le choix du jeu. */
    constexpr bool NeedsGuest(int step2, int step4, int step5, int clear, int finished) {
        return step2 >= 0 && step4 >= 0 && step5 >= 0 && clear >= 0 && finished >= 0
            && !(step2 & 1) && !(step4 & 1) && (step5 & 1) && (clear & 1) && !(finished & 1);
    }

    constexpr char Guest[] = "content:/botw-coop-ruta.sbeventpack";
    constexpr bool IsReturn(std::string_view path) {
        return path == "content:/Event/Demo344_4.sbeventpack"
            || path == "content://Event/Demo344_4.sbeventpack";
    }

    enum class Route : std::uint32_t { Original, Waiting, Guest };
    struct Pair { std::uint32_t key, value; };
    static_assert(sizeof(Pair) == 8);

    // La scene peut etre prechargee avant la premiere image jouable.
    // BOTW 1.9.0. Ne lire que les cinq paires du point ouvert par le jeu.
    template <class Read>
    constexpr Route ReadRoute(Read read) {
        struct Field { std::uint32_t offset, key; };
        constexpr Field fields[] {
            {0x49fac, 0x33291296}, // Water_Relic_Step2
            {0x51a9c, 0x3ec5adce}, // Water_Relic_Finished
            {0xc6e6c, 0xad4d8735}, // Water_Relic_Step5
            {0xca63c, 0xb742dd6c}, // Clear_RemainsWater
            {0xdccf4, 0xda4ab7a3}, // Water_Relic_Step4
        };
        Pair data[5]{};
        for (int i = 0; i < 5; ++i) {
            if (!read(fields[i].offset, data[i]) || data[i].key != fields[i].key || data[i].value > 1)
                return Route::Original;
        }
        if (data[0].value || data[1].value || data[4].value)
            return Route::Original;
        return data[2].value && data[3].value ? Route::Guest : Route::Waiting;
    }

    // Le numero de lecture distingue deux chargements du meme dossier.
    // Un retour tardif du fil du jeu ne peut remplacer la decision du point suivant.
    constexpr std::uint64_t Stamp(std::uint32_t load, Route route) {
        return (std::uint64_t(load) << 32) | std::uint32_t(route);
    }
    inline std::atomic<std::uint64_t> g_Route { 0 };

    constexpr bool SelectGuest(std::string_view path, std::uint32_t loaded, std::uint64_t stamp) {
        return loaded != 0 && stamp == Stamp(loaded, Route::Guest) && IsReturn(path);
    }
}
