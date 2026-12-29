// Builds a sensible yard by script, through the same requests a player makes. Used by tests, screenshots and the test bot.
#pragma once
#include "Rules/WCRules.h"
namespace wc {
inline bool DrawBelt(Rules& r, int x, int y, int dir, int n) { bool ok = true; for (int i = 0; i < n; ++i) ok &= r.Place(Kind::Belt, x + DX[dir] * i, y + DY[dir] * i, dir) == Result::Ok; return ok; }
inline void AutoSetup(Rules& r, int caliber) {
    r.Begin(caliber); for (int i = 5; i < 8; ++i) r.Place(Kind::Wall, i, 0, 0); r.Place(HandTurret(caliber), 13, 0, 0); r.Place(Kind::Hopper, 44, 25, 0); r.StartWork();
}
// Digger, a trunk past the bays, scrap at the end. Returns the digger, or -1.
inline int AutoTrunk(Rules& r) {
    if (r.Place(Kind::Digger, 21, 26, 0) != Result::Ok) return -1; const int dig = r.lastPlaced;
    DrawBelt(r, 26, 27, 1, 9); DrawBelt(r, 26, 36, 0, 9); DrawBelt(r, 35, 36, 3, 18); DrawBelt(r, 35, 18, 0, 1); return dig;
}
// Where the bay for each caliber goes: the first three east of the trunk, the rest beside them.
inline bool AutoBay(Rules& r, Round q) { static constexpr int X[] = {36, 32, 32, 32}, Y[] = {21, 29, 25, 21}; const int i = int(q) - int(Round::R762); return i >= 0 && i < 4 && r.Place(Kind::Bay, X[i], Y[i], 0, q) == Result::Ok; }
inline bool AutoGate(Rules& r, int bay) { const Thing t = r.Get().things[bay]; const int y = t.y + (t.x < 35 ? 2 : 1), at = r.At(35, y); if (at < 0 || !IsLane(r.Get().things[at].kind) || r.Get().things[at].kind == Kind::Gate) return false; return r.Place(Kind::Gate, 35, y, 3, t.round, t.x < 35) == Result::Ok; }

inline int FindKind(const Rules& r, Kind k) { for (int i = 0; i < r.Get().nThings; ++i) if (r.Get().things[i].kind == k) return i; return -1; }
inline int FreeMount(const Rules& r) { for (int m = r.Get().wallA * 2; m < (r.Get().wallA + r.Get().wallN) * 2; ++m) if (r.Mount(m) < 0) return m; return -1; }
// A turret on a free mount, a longer wall if there is none, and a matching hopper behind it.
template <class U> bool AutoTurret(Rules& r, Kind k, U&& rnd) {
    const State& s = r.Get(); const Round q = TurretDef(k).round; if (s.money < r.Cost(k) + r.Cost(Kind::Hopper)) return false; int m = FreeMount(r);
    if (m < 0 && r.Place(Kind::Wall, s.wallA + s.wallN < kSections ? s.wallA + s.wallN : s.wallA - 1, 0, 0) == Result::Ok) m = FreeMount(r);
    if (m < 0 && s.wallN == kSections) { int w = -1; for (int j = 0; j < s.nThings; ++j) if (IsTurret(s.things[j].kind) && s.things[j].kind < k) w = j; if (w >= 0 && s.money > r.Cost(k)) { m = s.things[w].x; if (r.Remove(w) != Result::Ok) m = -1; } }
    if (m < 0 || r.Place(k, m, 0, 0) != Result::Ok) return false;
    for (int j = 0; j < s.nThings; ++j) if (s.things[j].kind == Kind::Hopper && s.things[j].round == q && std::abs(r.CentreY(s.things[j]) - MountY(m)) < 600) return true;
    for (int t = 0; t < 60; ++t) { const int y = std::clamp(int((MountY(m) + 2300) / 100) - 5 + int(rnd() * 10), 0, 44), x = 40 + int(rnd() * 6); if (r.CanPlace(Kind::Hopper, x, y, 0) == Result::Ok && r.Place(Kind::Hopper, x, y, 0) == Result::Ok) { r.SetRound(r.lastPlaced, q); break; } }
    return true;
}
// One decision, of the kind a person makes every few seconds.
template <class U> void AutoThink(Rules& r, U&& rnd) {
    const State& s = r.Get(); const int dig = FindKind(r, Kind::Digger);
    for (int q = 3; q < 7; ++q) if (r.LayerOpen(kRoundDefs[q].layer) && r.FindBay(Round(q)) < 0) AutoBay(r, Round(q));
    if (dig < 0) { if (r.Unlocked(Kind::Digger)) { if (s.money < 300) return; AutoTrunk(r); } }
    else for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Bay && s.money > 60) AutoGate(r, i);
    const double u = rnd();
    if (u < .25 && dig >= 0) r.BuyPerk(rnd() < .6 ? Perk::Digger : Perk::BeltSpeed);
    else if (u < .75) { for (int k = int(Kind::TGL); k >= int(Kind::T556); --k) if (r.Unlocked(Kind(k)) && r.InBays(TurretDef(Kind(k)).round) >= 60 && rnd() >= .4 && AutoTurret(r, Kind(k), rnd)) break; }
    else if (u < .85) r.BuyTier(Kind(int(Kind::T556) + int(rnd() * 6))); else if (u < .90) r.BuyHand(); else if (u < .95) r.BuyEmplacement(); else if (rnd() < .5) r.BuyWall(); else r.BuyPerk(Perk(int(rnd() * 5)));
}
// Hands: keep a hopper that no belt feeds from running dry. True if there was something to do.
inline bool AutoFeed(Rules& r, int below, int n) {
    const State& s = r.Get(); for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Hopper && s.things[i].round != Round::Count && s.things[i].n < below && r.InBays(s.things[i].round) > 20) { const Round q = s.things[i].round; r.Put(i, q, r.Take(r.FindBay(q), n), true); return true; } return false;
}
// When the crane has eaten everything in reach: roll the digger toward the pile and close the gap with belt.
inline bool AutoAdvance(Rules& r) {
    const int d = FindKind(r, Kind::Digger); if (d < 0) return false; const Thing t = r.Get().things[d]; if (t.dir != 0) return false;
    for (int by = 5; by > 0; --by) { if (r.CanPlace(Kind::Digger, t.x - by, t.y, 0, d) != Result::Ok) continue; if (r.Move(d, t.x - by, t.y, 0) != Result::Ok) continue; DrawBelt(r, t.x - by + 5, t.y + 1, 0, by); return true; }
    return false;
}
} // namespace wc
