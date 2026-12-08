#include "../plugin/overlay/source/program/cutscene_rules.hpp"

using coop::cutscene::IsLocalQuestCutscene;

static_assert(IsLocalQuestCutscene("Demo154_1"));
static_assert(IsLocalQuestCutscene("Demo154_2"));
static_assert(IsLocalQuestCutscene("Demo145_0"));
static_assert(IsLocalQuestCutscene("Demo146_0"));
static_assert(IsLocalQuestCutscene("Demo146_1"));
static_assert(IsLocalQuestCutscene("Demo147_0"));
static_assert(IsLocalQuestCutscene("Demo148_0"));
static_assert(IsLocalQuestCutscene("Demo149_1"));
static_assert(IsLocalQuestCutscene("Demo139_0"));
static_assert(!IsLocalQuestCutscene("Demo136_0"));
static_assert(!IsLocalQuestCutscene("Demo154_10"));
