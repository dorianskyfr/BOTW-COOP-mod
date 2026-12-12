#include "../plugin/overlay/source/program/switch_ai.hpp"

using coop::switch_ai::IsTimedPulse;
using coop::switch_ai::RestoreSwitchState;
using coop::switch_ai::PulseState;

// Le contact natif peut cesser chez J2 alors que sa grille est encore
// ouverte. Relayer la sortie de la minuterie entretiendrait un echo.
constexpr bool LocalHoldSurvivesPeerExpiry() {
    PulseState a, b;
    a.Observe(true);
    b.Observe(true);
    if (!a.ShouldSend(1000000) || !b.ShouldSend(1000000))
        return false;
    a.Sent(1000000);
    b.Sent(1000000);
    if (!a.Receive(2, 258, true, 1010000) || !b.Receive(1, 257, true, 1010000))
        return false;
    if (a.ApplyRemote(1010000) || b.ApplyRemote(1010000))
        return false;
    b.Observe(false);
    if (!b.ApplyRemote(1100000) || !b.ShouldSend(1100000))
        return false;
    b.Sent(1100000);
    if (!a.Receive(2, 514, false, 1110000) || a.ApplyRemote(1110000) || !a.m_Local)
        return false;
    if (a.ShouldSend(1249999) || !a.ShouldSend(1250000) || !b.Receive(1, 257, true, 1260000))
        return false;
    if (!b.ApplyRemote(2000000) || b.ShouldSend(2000000))
        return false;
    a.Observe(false);
    return a.ShouldSend(2010000) && b.Receive(1, 513, false, 2020000) && !b.ApplyRemote(2030000)
        && !b.Receive(1, 257, true, 2040000);
}
static_assert(LocalHoldSurvivesPeerExpiry());

constexpr bool NoEchoOrStaleHold() {
    PulseState p;
    if (p.Receive(2, 257, true, 1) || p.Receive(0, 256, true, 1) || p.Receive(1, 1, true, 1)
        || p.Receive(1, 257, true, 0) || !p.Receive(1, 257, true, 100000))
        return false;
    if (!p.ApplyRemote(100000) || p.ApplyRemote(99999) || p.Receive(1, 257, false, 410000))
        return false;
    p.Observe(false);
    if (p.ShouldSend(750000) || !p.ApplyRemote(999999) || p.ApplyRemote(1000000))
        return false;
    p.Observe(true); // file pleine, le front reste en attente
    if (!p.ShouldSend(1010000) || !p.ShouldSend(1220000))
        return false;
    p.Sent(1220000);
    p = {}; // nouvelle visite
    return !p.ShouldSend(1350000) && !p.ApplyRemote(1350000) && !p.m_Local;
}
static_assert(NoEchoOrStaleHold());

constexpr bool OtherPartnerStillHolds() {
    PulseState p;
    if (!p.Receive(1, 257, true, 100000) || !p.Receive(2, 258, true, 150000) ||
        !p.Receive(3, 259, true, 200000) || !p.Receive(2, 514, false, 320000))
        return false;
    if (!p.ApplyRemote(470000) || !p.Receive(1, 513, false, 490000))
        return false;
    return p.ApplyRemote(500000) && !p.ShouldSend(500000) && !p.ApplyRemote(1100000);
}
static_assert(OtherPartnerStillHolds());
static_assert(IsTimedPulse("SwitchTimeLimited"));
static_assert(!IsTimedPulse("SwitchTimer"));
static_assert(!IsTimedPulse("SwitchTimeLag"));
static_assert(!IsTimedPulse("SwitchHit"));
static_assert(RestoreSwitchState(true, false, 257, 1) == -1);
static_assert(RestoreSwitchState(true, false, 513, 0) == -1);
static_assert(RestoreSwitchState(false, true, 257, 1) == -1);
static_assert(RestoreSwitchState(false, false, 257, 1) == 1);
static_assert(RestoreSwitchState(false, false, 513, 0) == 0);
static_assert(RestoreSwitchState(false, false, 0, 1) == -1);

using coop::session::SpatialScope;

constexpr SpatialScope RutaVisit {3, 5};
static_assert(RutaVisit.Matches({3, 5}));
static_assert(!RutaVisit.Matches({4, 5}));
static_assert(!RutaVisit.Matches({3, 6}));
static_assert(!RutaVisit.Matches({}));
static_assert(!SpatialScope{}.Matches({}));
