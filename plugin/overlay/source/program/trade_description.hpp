#pragma once

#include <cstddef>
#include <cstdint>
#include <cstdio>

namespace coop::transfers {

    inline void DescribeItem(char* out, std::size_t capacity, const char* label, int count,
                             int durability, std::uint32_t modFlags, int modValue) {
        if (durability <= 0) {
            std::snprintf(out, capacity, "%d × %s", count, label);
            return;
        }

        // Types du modificateur d'équipement natif. Le bit de palier peut accompagner chaque type.
        constexpr std::uint32_t GoldTier = 0x80000000;
        const auto type = modFlags & ~GoldTier;
        if (type == 0) {
            std::snprintf(out, capacity, "%s · Dur. %d", label, durability);
            return;
        }

        char bonus[48];
        switch (type) {
            case 0x001: std::snprintf(bonus, sizeof(bonus), "Attaque %+d", modValue); break;
            case 0x002: std::snprintf(bonus, sizeof(bonus), "Durabilité %+d", modValue); break;
            case 0x004: std::snprintf(bonus, sizeof(bonus), "Coup critique"); break;
            case 0x008: std::snprintf(bonus, sizeof(bonus), "Lancer long"); break;
            case 0x010: std::snprintf(bonus, sizeof(bonus), "Tirs ×%d", modValue); break;
            case 0x040: std::snprintf(bonus, sizeof(bonus), "Tir rapide"); break;
            case 0x100: std::snprintf(bonus, sizeof(bonus), "Garde %+d", modValue); break;
            default: std::snprintf(bonus, sizeof(bonus), "Bonus %x/%d", type, modValue); break;
        }
        // Le bonus et la durabilité restent visibles si le bandeau tronque un nom long.
        std::snprintf(out, capacity, "%s%s · Dur. %d · %s", bonus,
                      (modFlags & GoldTier) != 0 ? " (or)" : "", durability, label);
    }

}
