// Checks the rules and plays whole shifts with a simple bot. Not part of the game build.
#include "Rules/WCAutoYard.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <random>
using namespace wc;
#define CHECK(x) do { if (!(x)) { std::printf("FAILED line %d: %s\n", __LINE__, #x); std::exit(1); } } while (0)

static void Run(Rules& r, Kind k, int x, int y, int dir, int n) { for (int i = 0; i < n; ++i) { const Result c = r.Place(k, x + DX[dir] * i, y + DY[dir] * i, dir); if (c != Result::Ok) { std::printf("belt %d,%d refused %d\n", x + DX[dir] * i, y + DY[dir] * i, int(c)); std::exit(1); } } }
static void Rich(Rules& r) { State s = r.Get(); s.money = 1e6; s.xp = 1000000; r.Restore(s); }
static void Setup(Rules& r, int cal) {
    r.Begin(cal); CHECK(!r.ReadyToWork()); CHECK(r.Place(Kind::Wall, 5, 0, 0) == Result::Ok); CHECK(r.Place(Kind::Wall, 9, 0, 0) == Result::NoWall); r.Place(Kind::Wall, 6, 0, 0); r.Place(Kind::Wall, 7, 0, 0);
    CHECK(r.Place(Kind::Wall, 8, 0, 0) == Result::Locked); CHECK(r.Place(HandTurret(cal), 2, 0, 0) == Result::NoWall); CHECK(r.Place(HandTurret(cal), 12, 0, 0) == Result::Ok);
    CHECK(r.Place(Kind::Hopper, 45, 29, 0) == Result::Blocked); CHECK(r.Place(Kind::Hopper, 44, 25, 0) == Result::Ok); CHECK(r.ReadyToWork()); r.StartWork(); CHECK(r.Get().phase == Phase::Work);
}
static int Trunk(Rules& r) { const int d = AutoTrunk(r); CHECK(d >= 0); return d; }
static void Gate1(Rules& r, int bay) { CHECK(AutoGate(r, bay)); }

static void Fixes() {
    auto P = std::make_unique<Rules>(); Rules& r = *P; Setup(r, 1); Rich(r); const int b9 = r.FindBay(Round::R9mm), h = r.At(44, 25);
    // A belt never overfills a hopper, and what does not fit waits on the belt.
    r.Put(b9, Round::R9mm, 100, true); r.Take(h, 999); r.Put(h, Round::R9mm, kHopperCap - 2, true); const int y = r.Get().things[b9].y + 1; for (int x = 39; x < 43; ++x) CHECK(r.Place(Kind::Belt, x, y, 0) == Result::Ok);
    CHECK(r.Place(Kind::Hopper, 43, y, 0) == Result::Ok); const int h2 = r.lastPlaced; r.Put(h2, Round::R9mm, kHopperCap - 2, true); int64_t all = 0; for (int i = 0; i < 2000; ++i) { r.Step(.05); CHECK(r.Get().things[h2].n <= kHopperCap); } CHECK(r.Get().things[h2].n == kHopperCap);
    for (auto& l : r.lanes) for (int i = 0; i < l.n; ++i) all += l.it[i].n; CHECK(r.Get().things[b9].n + all + r.Get().things[h2].n == 100 + kHopperCap - 2);
    // An empty hopper next to a turret does not hide a stocked one a little further off.
    r.Take(h, 999); CHECK(r.DrawAt(Round::R9mm, MountY(15), 1) == 1);
    // Sorted rounds with no bay wait in reserve and turn up when a bay is placed.
    r.Take(b9, 999999); for (int i = 0; i < 4000 && r.Remove(b9) != Result::Ok; ++i) r.Step(.05); r.GiveBack(Round::R9mm, 7); r.Step(.05); const int was = r.FindBay(Round::R9mm); CHECK(was < 0); CHECK(r.Place(Kind::Bay, 10, 5, 0, Round::R9mm) == Result::Ok); r.Step(.05); CHECK(r.InBays(Round::R9mm) >= 7);
    // A dug round that vanished (window closed with a full bucket) is back in the pile after a save.
    Round o; for (int i = 0; i < 30; ++i) r.Dig(0, .5, o); const State k = r.Settled({}, {}); CHECK(k.dug[0] + k.dug[1] + k.dug[2] == k.sorted);
}
static void Checks() {
    auto P = std::make_unique<Rules>(); Rules& r = *P; Round o; Setup(r, 1); CHECK(r.Dig(1, .5, o) == Result::Locked); CHECK(r.Dig(0, .05, o) == Result::Ok && o == Round::Junk);
    const int b9 = r.FindBay(Round::R9mm); CHECK(b9 >= 0 && r.Put(b9, Round::R556, 5, false) == 0 && r.Get().xp == 0); CHECK(r.Put(b9, Round::R9mm, 5, false) == 5 && r.Get().xp == 10); CHECK(r.Remove(b9) == Result::NotEmpty);
    CHECK(r.Take(b9, 3) == 3 && r.Put(b9, Round::R9mm, 3, true) == 3 && r.Get().xp == 10); CHECK(r.Move(b9, 30, 40, 0) == Result::Ok && r.At(31, 41) == b9 && r.At(36, 33) == -1 && r.Move(b9, 36, 33, 0) == Result::Ok);
    CHECK(r.Strength() > 20 && r.Pressure() < .2); r.Noise(0, Round::R50); CHECK(r.HeatShare() > 0);
    // The line sorts by itself, nothing is lost, and nothing ends up in the wrong bay.
    Rich(r); const int dig = Trunk(r); for (int i = 0; i < 3; ++i) Gate1(r, i);
    const int64_t before = r.Get().sorted; std::mt19937 g(1); std::uniform_real_distribution<double> U(0, 1); int fed = 0;
    for (int i = 0; i < 6000; ++i) { if (int(r.queues[dig].size()) < 20 && fed < 900) { Round q; if (r.Dig(0, U(g), q) == Result::Ok) { r.queues[dig].push_back(q); ++fed; } } r.Step(.05); }
    std::printf("line: fed %d, sorted %lld, still on belts %lld\n", fed, (long long)(r.Get().sorted - before), (long long)r.OnBelts()); CHECK(fed == 900 && r.Get().sorted - before == 900 && r.OnBelts() == 0);
    for (int i = 0; i < 3; ++i) CHECK(r.Get().things[i].round == Round((1 + i) % 3));
    // Bay to hopper by belt, until the hopper is full; no second helping of XP.
    const auto xp = r.Get().xp; Run(r, Kind::Belt, 39, 26, 0, 5); const int h = r.At(44, 25); r.Take(h, 999); r.SetRound(h, Round::Count); for (int i = 0; i < 4000; ++i) r.Step(.05);
    std::printf("hopper holds %d of round %d\n", r.Get().things[h].n, int(r.Get().things[h].round));
    // Good rounds at the end of the line go back to the pile. A wrong bay still stops the belt, says so, and a person can lift the round off.
    const int64_t d0 = r.Dug(); r.Dig(0, .5, o); r.queues[dig].push_back(o); { const int gate = r.At(35, r.Get().things[0].y + 1); r.SetRound(gate, Round::Rail); } for (int i = 0; i < 3000; ++i) r.Step(.05); CHECK(r.Dug() == d0 && r.Get().xp == xp);
    { const int b = 1; const Thing t1 = r.Get().things[b]; r.SetRound(r.At(35, t1.y + 1), Round(1)); r.Dig(0, .5, o); CHECK(o == Round::R9mm); r.queues[dig].push_back(o); for (int i = 0; i < 3000; ++i) r.Step(.05); int jam = -1; for (int i = 0; i < r.Get().nThings; ++i) if (r.StuckWhy(i) == 2) jam = i; CHECK(jam >= 0); Item it; CHECK(r.Pluck(jam, it) && it.round == Round::R9mm); r.UnDig(Round::R9mm, 1); }
    // Saving mid flow keeps the total: everything not sorted is back in the pile.
    r.Dig(0, .5, o); r.queues[dig].push_back(o); r.Step(.05); const State kept = r.Settled({}, {}); int64_t dug = kept.dug[0] + kept.dug[1] + kept.dug[2]; std::printf("settled: dug %lld sorted %lld\n", (long long)dug, (long long)kept.sorted);
    const double m = r.Get().money; const auto x = r.Get().xp; CHECK(r.HitWall(6, 1e9)); CHECK(r.Get().xp == x && r.Get().money < m && r.Get().money > 0);
    Fixes();
    // Splitter shares.
    CHECK(r.Place(Kind::Belt, 10, 40, 0) == Result::Ok); CHECK(r.Place(Kind::Splitter, 11, 40, 0) == Result::Ok); Run(r, Kind::Belt, 12, 40, 0, 3); Run(r, Kind::Belt, 11, 41, 1, 3); Run(r, Kind::Belt, 11, 39, 3, 3);
}

struct Tune { double skill = 1; bool print = false; };
static void Play(unsigned seed, int cal, Tune T) {
    auto P = std::make_unique<Rules>(); Rules& r = *P; std::mt19937 g(seed); std::uniform_real_distribution<double> U(0, 1); Setup(r, cal); const State& s = r.Get();
    double carry = 0, spawn = 0, field = 0, hp = 0, nextPrint = 0, think = 0, unlock[kLayers]{}, tEmpl = 0; int dig = -1; std::vector<double> coming; const double dt = .1; size_t head = 0; std::vector<double> cool(kMaxThings); double peak = 0; int wrongN = 0; (void)wrongN;
    std::deque<double> way;
    while (s.phase == Phase::Work && s.time < 7200) {
        r.Step(dt);
        // hands: about two rounds a second round trip, more with a bigger bucket
        carry += dt * T.skill * (1.6 + r.BucketSize() * .03); while (carry >= 1) { carry -= 1; int low = -1; for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Hopper && !r.Fed(i) && s.things[i].n < 40 && s.things[i].round != Round::Count && r.InBays(s.things[i].round) > 20) low = i;
            if (low >= 0) { const Round q = s.things[low].round; r.Put(low, q, r.Take(r.FindBay(q), 3), true); continue; }
            Round o; int l = r.DeepestLayer(); while (l > 0 && s.dug[l] >= kLayerSize[l]) --l; Result c = Result::Empty; for (int k = 0; k < 3 && c != Result::Ok; ++k) c = r.Dig((l + k) % 3, U(g), o); if (c == Result::Ok) { for (int i = 0; i < s.nThings; ++i) if (r.Put(i, o, 1, false)) goto put; r.UnDig(o, 1); put:; } }
        if (dig >= 0) for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Hopper && s.things[i].round != Round::Count && s.things[i].n < 200 && U(g) < .5) { const Round q = s.things[i].round; const int f = r.FindBay(q); if (f >= 0) r.Put(i, q, r.Take(f, 1), true); }   // stands in for belts to the hoppers
        if (dig >= 0 && r.queues[dig].size() < 60) for (int k = 0; k < 20; ++k) { Round o; int l = r.DeepestLayer(); for (int j = 0; j < 3; ++j) if (r.Dig((l + j) % 3, U(g), o) == Result::Ok) { r.queues[dig].push_back(o); break; } }
        spawn += r.Pressure() * dt; while (spawn >= 1) { spawn -= 1; way.push_back(s.time + 75); }
        while (!way.empty() && way.front() <= s.time) { way.pop_front(); field += 1; } peak = std::max(peak, field + way.size());
        for (int i = 0; i < s.nThings; ++i) if (IsTurret(s.things[i].kind)) { const Kind k = s.things[i].kind; const auto& d = TurretDef(k); int& mag = r.Magazine(i); if (mag <= 0) mag += 3 * r.DrawAt(d.round, MountY(s.things[i].x), d.magazine / 3); if (mag <= 0 || field < 1) continue; cool[i] += r.TurretRate(k) * dt; while (cool[i] >= 1) { cool[i] -= 1; --mag; r.Noise(MountY(s.things[i].x), d.round); hp += r.TurretDamage(k) * .7 * std::min<double>(d.maxHits, 1 + field / 20); } }
        if (field >= 1) { const double u = field > 10 ? .6 : .15; hp += r.Hand().damage * std::min(8., r.Hand().shotsPerSec) * dt * u * T.skill * .5; if (s.emplacement >= 0 && field > 12) { const auto& e = kEmplacementDefs[s.emplacement]; hp += e.damage * e.shotsPerSec * dt * .3 * T.skill; } }
        while (hp >= r.ZombieHealth() && field >= 1) { hp -= r.ZombieHealth(); field -= 1; r.Kill(r.KillPay()); } if (field < 1) hp = 0;
        if (field > 6 * s.wallN) { if (r.HitWall(s.wallA + int(U(g) * s.wallN), (field - 6 * s.wallN) * 2.0 * dt)) field = 0; }
        for (int l = 0; l < kLayers; ++l) if (!unlock[l] && r.LayerOpen(l)) unlock[l] = s.time;
        if ((think -= dt) <= 0) { think = 5 / T.skill;
            const int had = s.emplacement; AutoThink(r, [&] { return U(g); }); dig = FindKind(r, Kind::Digger); if (had < 0 && s.emplacement >= 0) tEmpl = s.time;
        }
        if (T.print && s.time >= nextPrint) { nextPrint += 120; int tn = 0; for (int i = 0; i < s.nThings; ++i) tn += IsTurret(s.things[i].kind); int jam = 0; for (int i = 0; i < s.nThings; ++i) jam += r.StuckWhy(i) == 2 || r.StuckWhy(i) == 1; std::printf("  %4.0f min  unsorted %6lld  dps %7.0f  spawn/s %6.2f  field %4.0f  heat %.1f  $%7.0f  xp %6lld  layer %d  turrets %d wall %d hand %d gun %d  digger %.0f/s jam %d breaches %lld\n", s.time / 60, (long long)r.Unsorted(), r.Strength(), r.Pressure(), field, r.HeatMeter(), s.money, (long long)s.xp, r.DeepestLayer() + 1, tn, s.wallN, s.handTier, s.emplacement, dig >= 0 ? r.DiggerRate() : 0., jam, (long long)s.breaches); }
    }
    std::printf("seed %u cal %d skill %.1f: %.1f min done=%d kills %lld breaches %lld peak crowd %.0f | layers at %.1f %.1f | emplacement %.1f\n", seed, cal, T.skill, s.time / 60, s.phase == Phase::Done, (long long)s.kills, (long long)s.breaches, peak, unlock[1] / 60, unlock[2] / 60, tEmpl / 60);
}
int main(int n, char** a) { Checks(); std::printf("rule checks passed, state %zu bytes\n", sizeof(State)); if (n > 1) { Play(1, 1, {1, true}); for (unsigned i = 2; i < 5; ++i) Play(i, int(i % 3), {1, false}); Play(7, 1, {.5, false}); Play(8, 0, {1.6, false}); } }
