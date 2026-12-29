// Plays the demo with a simple bot to check rules and pacing. Not part of the game build.
#include "../Source/WrongCaliber/Rules/WCRules.h"
#include <cstdio>
#include <cstdlib>
#include <random>
using namespace wc;
#define CHECK(x) do { if (!(x)) { std::printf("FAILED line %d: %s\n", __LINE__, #x); std::exit(1); } } while (0)

static void Checks() {
    Rules r; Round o; CHECK(r.Dig(1, .5, o) == Result::Locked);
    CHECK(r.Deliver(Round::R556, Round::R9mm) == Result::WrongBay && r.Get().xp == 0);
    CHECK(r.Deliver(Round::R556, Round::R556) == Result::Ok && r.Get().xp == 1 && r.Get().bay[0] == 1);
    CHECK(r.Draw(Round::R556, 5) == 1 && r.Get().bay[0] == 0);
    CHECK(r.BuyGun(Gun::HeavyGun) == Result::Locked);
    for (int i = 0; i < 7500; ++i) r.Dig(0, .5, o); CHECK(r.LayerOpen(1) && !r.LayerOpen(2));
    r.Deliver(Round::R50, Round::R50); const auto xp = r.Get().xp; const double m = r.Get().money;
    CHECK(r.HitWall(1e9)); CHECK(r.Get().xp == xp && r.Get().bay[int(Round::R50)] == 1 && r.Get().money < m && r.Get().money > 0);
}
static void Play(unsigned seed, bool lazy, bool print) {
    std::mt19937 g(seed); std::uniform_real_distribution<double> U(0, 1); Rules r; r.GrantStart();
    std::array<double, kGuns> mag{}, cool{}; double dig = 0, spawn = 0, nextPrint = 0, field = 0, hp = 0, unlockT[kGuns]{}; const double dt = .1;
    while (r.HordeLeft() > 0 && r.Get().time < 5400) {
        r.Step(dt); const State& s = r.Get();
        const double hand = lazy ? 1.5 : 4; int lo = std::min({s.machines[0], s.machines[1], s.machines[2]});
        dig += (hand + lo * kMachineDefs[0].perSec) * dt;
        while (dig >= 1) { dig -= 1; Round o; int l = r.DeepestLayer(); if (U(g) < .35 && l) --l; if (r.Dig(l, U(g), o) == Result::Ok) r.Deliver(o, o); }
        spawn += r.Pressure() * dt; while (spawn >= 1 && field < double(r.HordeLeft())) { spawn -= 1; field += 1; }
        for (int i = 0; i < kGuns; ++i) if (s.guns[i]) {
            const auto& d = kGunDefs[i]; const double cap = d.magazine * s.guns[i]; if (mag[i] < cap / 2) mag[i] += double(r.Draw(d.round, int64_t(cap - mag[i])));
            double shots = std::min(mag[i], d.shotsPerSec * s.guns[i] * dt); if (field < 1) shots = 0; mag[i] -= shots;
            hp += shots * d.damage * .7 * std::min<double>(d.maxHits, 1 + field / 25);
        }
        while (hp >= r.ZombieHealth() && field >= 1) { hp -= r.ZombieHealth(); field -= 1; r.Kill(kKillPay); }
        if (field < 1) hp = 0;
        if (field > 60) { if (r.HitWall((field - 60) * .25 * dt)) field = 0; } else r.Repair(4 * dt);
        for (int i = 0; i < kGuns; ++i) if (!unlockT[i] && r.Unlocked(Gun(i))) unlockT[i] = s.time;
        if (U(g) < (lazy ? .01 : .04)) {
            int m = 0; for (int i = 1; i < kMachines; ++i) if (s.machines[i] < s.machines[m]) m = i;
            bool saved = false; for (int i = kGuns - 1; i >= 0 && !saved; --i) if (r.Unlocked(Gun(i)) && s.guns[i] < (i == 6 ? 1 : 4) && s.bay[int(kGunDefs[i].round)] > 30) { r.BuyGun(Gun(i)); saved = U(g) < .5; }
            if (s.machines[2] < 6) r.BuyMachine(Machine(m));
        }
        if (print && s.time >= nextPrint) { nextPrint += 180; std::printf("  %4.0f min  left %5lld  field %4.0f  money %6.0f  xp %6lld  layer %d  machines %d  breaches %lld\n", s.time / 60, (long long)r.HordeLeft(), field, s.money, (long long)s.xp, r.DeepestLayer() + 1, lo, (long long)s.breaches); }
    }
    std::printf("%s seed %u: %.1f min, kills %lld, breaches %lld | unlock minutes", lazy ? "relaxed" : "busy   ", seed, r.Get().time / 60, (long long)r.Get().kills, (long long)r.Get().breaches);
    for (int i = 1; i < kGuns; ++i) std::printf(" %.1f", unlockT[i] / 60); std::printf("\n");
}
int main() { Checks(); std::printf("rule checks passed\n"); }
