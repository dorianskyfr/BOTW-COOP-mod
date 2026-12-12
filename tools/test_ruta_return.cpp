#include "../plugin/overlay/source/program/ruta_return.hpp"

using coop::ruta_return::NeedsGuest;
using coop::ruta_return::SelectGuest;
using coop::ruta_return::Stamp;
using coop::ruta_return::Route;

// Etat de rrw11, avant la scene. Parametres dans l'ordre des etapes.
static_assert(NeedsGuest(0, 0, 1, 1, 0));
static_assert(!NeedsGuest(1, 1, 1, 1, 0)); // J1
static_assert(!NeedsGuest(1, 0, 1, 1, 0));
static_assert(!NeedsGuest(0, 1, 1, 1, 0));
static_assert(!NeedsGuest(0, 0, 0, 1, 0));
static_assert(!NeedsGuest(0, 0, 1, 0, 0));
static_assert(!NeedsGuest(0, 0, 1, 1, 1)); // rrw12
static_assert(!NeedsGuest(-2, 0, 1, 1, 0));
static_assert(!NeedsGuest(0, 0, 1, 1, -1));
static_assert(NeedsGuest(0x600, 0x600, 0x601, 0x601, 0x600));

constexpr auto Scene = "content:/Event/Demo344_4.sbeventpack";
constexpr auto active = Stamp(1, Route::Guest);
static_assert(SelectGuest(Scene, 1, active));
static_assert(SelectGuest("content://Event/Demo344_4.sbeventpack", 1, active));
static_assert(!SelectGuest("rom:/Event/Demo344_4.sbeventpack", 1, active));
static_assert(!SelectGuest(Scene, 0, Stamp(0, Route::Guest)));
static_assert(!SelectGuest(Scene, 2, active)); // nouvelle lecture de sauvegarde
static_assert(!SelectGuest(Scene, 1, Stamp(1, Route::Waiting)));
static_assert(!SelectGuest(Scene, 1, Stamp(1, Route::Original)));
static_assert(!SelectGuest("save:/coop/0/game_data.sav", 1, active));
static_assert(!SelectGuest("content:/Event/Demo344_4.sbeventpack.bak", 1, active));
static_assert(!SelectGuest("content:/Event/Demo344_0.sbeventpack", 1, active));
static_assert(!SelectGuest("content:/other/../Event/Demo344_4.sbeventpack", 1, active));

namespace {
    using coop::ruta_return::Pair;
    using coop::ruta_return::Route;

    // Ordre réel des champs dans les points rrw15. Une lecture courte ou
    // un CRC incorrect doit bloquer le changement de scénario.
    constexpr Route ReadPoint(int badKey = -1, int invalid = -1, int truncated = -1,
                              unsigned step2 = 0, unsigned clear = 1, unsigned finished = 0) {
        constexpr unsigned offsets[]{0x49fac, 0x51a9c, 0xc6e6c, 0xca63c, 0xdccf4};
        const Pair pairs[]{{0x33291296, step2}, {0x3ec5adce, finished}, {0xad4d8735, 1},
                           {0xb742dd6c, clear}, {0xda4ab7a3, 0}};
        return coop::ruta_return::ReadRoute([&](unsigned offset, Pair& value) {
            for (int i = 0; i < 5; ++i) {
                if (offset != offsets[i])
                    continue;
                value = pairs[i];
                if (i == badKey)
                    value.key ^= 1;
                if (i == invalid)
                    value.value = 2;
                return i != truncated;
            }
            return false;
        });
    }

    static_assert(ReadPoint() == Route::Guest);
    static_assert(ReadPoint(-1, -1, -1, 1) == Route::Original);
    static_assert(ReadPoint(-1, -1, -1, 0, 0) == Route::Waiting);
    static_assert(ReadPoint(-1, -1, -1, 0, 1, 1) == Route::Original);
    static_assert([] {
        for (int i = 0; i < 5; ++i) {
            if (ReadPoint(i) != Route::Original || ReadPoint(-1, i) != Route::Original ||
                ReadPoint(-1, -1, i) != Route::Original)
                return false;
        }
        return true;
    }());
}
