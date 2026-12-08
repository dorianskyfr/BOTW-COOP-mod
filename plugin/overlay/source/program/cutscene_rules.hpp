#pragma once

#include <string_view>

namespace coop::cutscene {
    constexpr bool IsLocalQuestCutscene(std::string_view event) {
        /* Le roi remet la paravoile localement. La fin suit la mort de chaque boss, les souvenirs et la sauvegarde. */
        return event == "Demo154_1" || event == "Demo154_2"
            || event == "Demo145_0" || event == "Demo146_0" || event == "Demo146_1"
            || event == "Demo147_0" || event == "Demo148_0" || event == "Demo149_1" || event == "Demo139_0";
    }
}
