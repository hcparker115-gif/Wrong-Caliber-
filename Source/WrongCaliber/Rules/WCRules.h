// Wrong Caliber: the rules of the demo, with no Unreal types so they can be tested on their own.
// One instance is owned by the game mode. Everything here belongs to the TEAM; nothing assumes a single player.
// Callers send requests (Dig, Deliver, Buy...). They never edit State directly.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

namespace wc {

enum class Round : uint8_t { R556, R9mm, Shell, R762, R50, R40mm, Rail, Junk, Count };
enum class Gun : uint8_t { Rifleman, SmgGuard, ShotgunPost, MachineGun, HeavyGun, Launcher, Railgun, Count };
enum class Machine : uint8_t { Hopper, Sorter, Belt, Count };
constexpr int kRounds = int(Round::Count), kGuns = int(Gun::Count), kMachines = int(Machine::Count), kLayers = 3;

struct RoundDef { const char* name; int layer; int xp; double scrap; };
constexpr std::array<RoundDef, kRounds> kRoundDefs{{
    {"5.56", 0, 1, .02}, {"9mm", 0, 1, .02}, {"12 gauge", 1, 3, .05}, {"7.62", 1, 3, .05},
    {".50 cal", 2, 8, .15}, {"40mm", 2, 8, .15}, {"Rail slug", 2, 100, 0}, {"Junk", 0, 0, .05}}};

// A gun names exactly one round. Visuals must read it from here (see the hard visual rule in DEMO-SPEC.md).
struct GunDef { const char* name; Round round; int unlockXp; double cost; int magazine; double shotsPerSec; double damage; int maxHits; };
constexpr std::array<GunDef, kGuns> kGunDefs{{
    {"Rifleman", Round::R556, 0, 60, 90, 1.4, 34, 1},
    {"SMG guard", Round::R9mm, 350, 90, 120, 4.0, 14, 1},
    {"Shotgun post", Round::Shell, 5200, 220, 40, 1.0, 60, 3},
    {"Machine gun nest", Round::R762, 3200, 420, 300, 7.0, 38, 1},
    {"Heavy gun", Round::R50, 18000, 900, 150, 3.0, 120, 4},
    {"Grenade launcher", Round::R40mm, 32000, 1300, 40, .9, 150, 7},
    {"Railgun", Round::Rail, 60000, 0, 20, .4, 2500, 40}}};

struct MachineDef { const char* name; double cost; double growth; double perSec; };
constexpr std::array<MachineDef, kMachines> kMachineDefs{{{"Hopper", 60, 1.5, 5}, {"Sorter", 60, 1.5, 5}, {"Belt", 40, 1.5, 5}}};

constexpr std::array<int64_t, kLayers> kLayerSize{30000, 35000, 35000};
constexpr double kLayerOpensAt = .16;      // share of the layer above that must be dug first
constexpr int64_t kHorde = 30000;
constexpr double kBreachFee = .10;
constexpr double kKillPay = 4.0 / 3;
constexpr double kBruteHp = 6, kBrutePay = 8; constexpr int kBruteEvery = 40; constexpr double kBruteFrom = 540;   // slow, large, worth aiming at

// Upgrades layered on top of the guns. Every number the shop shows comes from here.
constexpr int kTiers = 3, kGuardSlots = 22, kMountSlots = 6, kPerkMax = 8;
constexpr std::array<double, kTiers> kTierDamage{1, 1.6, 2.6}, kTierRate{1, 1.15, 1.35}, kTierCost{0, 3, 9};
constexpr std::array<double, kTiers> kWallHp{1000, 2200, 4500}, kWallCost{0, 500, 3800};
constexpr std::array<int, kTiers> kWallXp{0, 1800, 20000};
constexpr std::array<double, kRounds> kFeedCost{90, 110, 260, 320, 700, 800, 0, 0};
constexpr double kFeedPerSec = 14;
// What the player carries as one round feeds a gun for this many shots, so a huge horde does not mean hauling all day.
constexpr std::array<int, kRounds> kShotsPerRound{3, 3, 2, 3, 3, 1, 1, 0};
constexpr std::array<int64_t, kRounds> kFrontCap{800, 800, 300, 900, 500, 160, 60, 0};
enum class Perk : uint8_t { Bucket, TurretDamage, TurretRate, TurretCooling, RepairCrew, Count };
constexpr int kPerks = int(Perk::Count);
struct PerkDef { const char* name; double cost; double growth; };
constexpr std::array<PerkDef, kPerks> kPerkDefs{{{"Bigger bucket", 50, 1.7}, {"Turret damage", 90, 1.55}, {"Turret fire rate", 90, 1.55},
    {"Turret cooling", 60, 1.5}, {"Repair crew", 150, 1.6}}};
constexpr bool IsGuard(Gun g) { return int(g) <= int(Gun::ShotgunPost); }

struct State {
    double time = 0, money = 100, wall = 1000, wallMax = 1000;
    int64_t xp = 0, kills = 0, breaches = 0;
    std::array<int64_t, kLayers> dug{};
    std::array<int64_t, kRounds> bay{};       // physical stockpiles, one per caliber
    std::array<int, kGuns> guns{};
    std::array<int, kMachines> machines{};
    std::array<int64_t, kRounds> front{};     // rounds waiting at the wall, one ready rack per caliber
    std::array<bool, kRounds> feed{};         // a belt runs from the bay to the rack
    std::array<int, kGuns> gunTier{};         // 0..2
    std::array<int, kPerks> perks{};
    int wallTier = 0; bool railCase = false;
    double ease = 1, lullEnds = 0;            // the director: backs off after a breach, leans in while the wall is holding easily
    uint32_t learned = 0;                     // first-shift steps the team has done once, see Lesson
    double nextSurge = 300; int surge = 0; double surgeEnds = -1;
};

enum class Lesson : uint8_t { Scoop, Sort, Rack, Turret, Buy, Line, Feed, Count };

enum class Result : uint8_t { Ok, Locked, TooPoor, WrongBay, Empty, Full };

class Rules {
public:
    const State& Get() const { return s; }
    bool Learned(Lesson l) const { return s.learned >> int(l) & 1; }
    void Learn(Lesson l) { s.learned |= 1u << int(l); }
    int64_t RoundsToNextLayer() const { const int d = DeepestLayer(); return d + 1 >= kLayers ? 0 : std::max<int64_t>(0, int64_t(kLayerOpensAt * double(kLayerSize[d])) + 1 - s.dug[d]); }
    int64_t HordeLeft() const { return std::max<int64_t>(0, kHorde - s.kills); }
    bool LayerOpen(int l) const { return l == 0 || double(s.dug[l - 1]) >= kLayerOpensAt * double(kLayerSize[l - 1]); }
    int DeepestLayer() const { int d = 0; for (int l = 1; l < kLayers; ++l) if (LayerOpen(l)) d = l; return d; }
    bool Unlocked(Gun g) const { return s.xp >= kGunDefs[int(g)].unlockXp; }
    bool SurgeWarning() const { return s.surgeEnds < 0 && s.nextSurge - s.time <= 60; }
    bool Surging() const { return s.surgeEnds >= 0; }

    // unit01 is a random number in [0,1), supplied by the caller so runs can be repeated.
    Result Dig(int layer, double unit01, Round& out) {
        if (layer < 0 || layer >= kLayers || !LayerOpen(layer)) return Result::Locked;
        if (s.dug[layer] >= kLayerSize[layer]) return Result::Empty;
        ++s.dug[layer];
        constexpr double junk = .12;
        if (unit01 < junk) { out = Round::Junk; return Result::Ok; }
        const double u = (unit01 - junk) / (1 - junk);
        out = layer == 0 ? (u < .56 ? Round::R556 : u < .88 ? Round::R9mm : Round::R762)
            : layer == 1 ? (u < .15 ? Round::R556 : u < .5 ? Round::Shell : Round::R762)
                         : (u < .2 ? Round::R762 : u < .72 ? Round::R50 : Round::R40mm);
        return Result::Ok;
    }
    // XP is earned only here: the right round reaching the right bay.
    Result Deliver(Round r, Round bay) {
        if (r == Round::Junk) { s.money += kRoundDefs[int(r)].scrap; return Result::Ok; }
        if (r != bay) return Result::WrongBay;
        ++s.bay[int(r)]; s.xp += kRoundDefs[int(r)].xp; return Result::Ok;
    }
    int64_t Draw(Round r, int64_t want) { auto& b = s.bay[int(r)]; const auto n = std::clamp<int64_t>(want, 0, b); b -= n; return n; }

    Result BuyGun(Gun g) {
        if (!Unlocked(g)) return Result::Locked;
        const double c = GunCost(g); if (s.money < c) return Result::TooPoor;
        if (IsGuard(g)) { if (Guards() >= kGuardSlots) return Result::Full; }
        else if (Mounts() >= kMountSlots) {                       // a better gun takes the place of the humblest one
            int low = int(Gun::MachineGun); while (low < int(g) && s.guns[low] == 0) ++low;
            if (low >= int(g)) return Result::Full;
            --s.guns[low];
        }
        s.money -= c; ++s.guns[int(g)]; return Result::Ok;
    }
    int Guards() const { return s.guns[0] + s.guns[1] + s.guns[2]; }
    int Mounts() const { return s.guns[3] + s.guns[4] + s.guns[5] + s.guns[6]; }

    int TierXp(Gun g) const { const int t = s.gunTier[int(g)] + 1; return int(kGunDefs[int(g)].unlockXp * (t == 1 ? 1.25 : 1.75)) + (t == 1 ? 500 : 3000); }
    double TierCost(Gun g) const { const int t = s.gunTier[int(g)] + 1; return t < kTiers ? std::max(100.0, kGunDefs[int(g)].cost) * kTierCost[t] : 0; }
    Result BuyTier(Gun g) {
        if (s.gunTier[int(g)] + 1 >= kTiers) return Result::Full;
        if (s.xp < TierXp(g) || (s.guns[int(g)] == 0 && g != Gun::MachineGun)) return Result::Locked;
        const double c = TierCost(g); if (s.money < c) return Result::TooPoor;
        s.money -= c; ++s.gunTier[int(g)]; return Result::Ok;
    }
    double GunDamage(Gun g) const { return kGunDefs[int(g)].damage * kTierDamage[s.gunTier[int(g)]]; }
    double GunRate(Gun g) const { return kGunDefs[int(g)].shotsPerSec * kTierRate[s.gunTier[int(g)]]; }

    Result BuyWall() {
        const int t = s.wallTier + 1; if (t >= kTiers) return Result::Full;
        if (s.xp < kWallXp[t]) return Result::Locked;
        if (s.money < kWallCost[t]) return Result::TooPoor;
        s.money -= kWallCost[t]; s.wallTier = t; s.wall += kWallHp[t] - s.wallMax; s.wallMax = kWallHp[t]; return Result::Ok;
    }

    // Ammunition for the wall: carried by hand, or by belt once one is bought.
    static Gun FirstGunFor(Round r) { for (int g = 0; g < kGuns; ++g) if (kGunDefs[g].round == r) return Gun(g); return Gun::Count; }
    bool RoundInUse(Round r) const { const Gun g = FirstGunFor(r); return g != Gun::Count && (Unlocked(g) || r == Round::R762); }
    Result BuyFeed(Round r) {
        if (s.feed[int(r)]) return Result::Full;
        if (!RoundInUse(r)) return Result::Locked;
        if (s.money < kFeedCost[int(r)]) return Result::TooPoor;
        s.money -= kFeedCost[int(r)]; s.feed[int(r)] = true; return Result::Ok;
    }
    int64_t FrontRoom(Round r) const { return std::max<int64_t>(0, kFrontCap[int(r)] - s.front[int(r)]); }
    // Takes rounds off a stockpile. The caller owns them until they are Stocked (or Returned).
    void Stock(Round r, int64_t n) { s.front[int(r)] += n; }
    void Return(Round r, int64_t n) { s.bay[int(r)] += n; }          // no XP twice
    int64_t DrawFront(Round r, int64_t want) { auto& f = s.front[int(r)]; const auto n = std::clamp<int64_t>(want, 0, f); f -= n; return n; }

    double PerkCost(Perk p) const { double c = kPerkDefs[int(p)].cost; for (int i = 0; i < s.perks[int(p)]; ++i) c *= kPerkDefs[int(p)].growth; return c; }
    Result BuyPerk(Perk p) {
        if (s.perks[int(p)] >= kPerkMax) return Result::Full;
        const double c = PerkCost(p); if (s.money < c) return Result::TooPoor;
        s.money -= c; ++s.perks[int(p)]; return Result::Ok;
    }
    int BucketSize() const { return 30 + 15 * s.perks[0]; }
    double TurretDamage() const { return 1 + .25 * s.perks[1]; }
    double TurretRate() const { return 1 + .15 * s.perks[2]; }
    double TurretCooling() const { return 1 + .3 * s.perks[3]; }
    double RepairPerSec() const { return 5.0 * s.perks[4]; }
    // The player may always use the machine gun; other turrets follow their unlocks.
    bool TurretAllowed(Gun g) const { return g == Gun::MachineGun || (!IsGuard(g) && Unlocked(g)); }
    double LineRate() const { double v = 1e9; for (int m = 0; m < kMachines; ++m) v = std::min(v, s.machines[m] * kMachineDefs[m].perSec); return v; }
    // Loads a saved state. The caller has checked its version and size.
    void Restore(const State& saved) { s = saved; }
    Result BuyMachine(Machine m) { const double c = MachineCost(m); if (s.money < c) return Result::TooPoor; s.money -= c; ++s.machines[int(m)]; return Result::Ok; }
    double GunCost(Gun g) const { double c = kGunDefs[int(g)].cost; for (int i = 0; i < s.guns[int(g)]; ++i) c *= 1.3; return c; }
    double MachineCost(Machine m) const { double c = kMachineDefs[int(m)].cost; for (int i = 0; i < s.machines[int(m)]; ++i) c *= kMachineDefs[int(m)].growth; return c; }
    void GrantStart() { s.guns[int(Gun::Rifleman)] = 2; s.bay[int(Round::R556)] = 150; s.front[int(Round::R556)] = 120; s.front[int(Round::R762)] = 400; }

    void Kill(double pay) { if (s.kills < kHorde) { ++s.kills; s.money += pay; } }
    // Returns true when the wall gives way. Unlocks, XP and stockpiles are never taken.
    bool HitWall(double dmg) {
        s.wall -= dmg; if (s.wall > 0) return false;
        ++s.breaches; s.money -= std::max(s.money * kBreachFee, std::min(s.money, 20 + s.time / 6)); s.wall = s.wallMax; s.surgeEnds = -1; s.nextSurge = s.time + 210; s.ease = std::max(.5, s.ease * .8); s.lullEnds = s.time + 15; return true;
    }
    void Repair(double hp) { s.wall = std::min(s.wallMax, s.wall + hp); }

    // Zombies per second the horde should send right now.
    double Pressure() const { const double m = s.time / 60, base = 1.6 + .38 * m + .068 * m * m; return s.time < s.lullEnds ? 0 : (Surging() ? base * (1.5 + .1 * std::min(s.surge, 5)) : base) * s.ease; }
    int AliveCap() const { return int(std::min(1300.0, 260 + 70 * s.time / 60)) + (Surging() ? 200 : 0); }
    double ZombieHealth() const { const double m = s.time / 60; return 24 + 2 * m + .095 * m * m; }
    void Step(double dt) {
        s.time += dt;
        if (s.wall >= s.wallMax * .9) s.ease = std::max(s.ease, std::min({1.6, 1.0 + s.time / 1200, s.ease + .0022 * dt}));
        if (RepairPerSec() > 0) Repair(RepairPerSec() * dt);
        if (!s.railCase && Unlocked(Gun::Railgun)) { s.railCase = true; s.front[int(Round::Rail)] = kFrontCap[int(Round::Rail)]; }
        if (s.surgeEnds < 0 && s.time >= s.nextSurge) { ++s.surge; s.surgeEnds = s.time + 45; }
        else if (s.surgeEnds >= 0 && s.time >= s.surgeEnds) { s.surgeEnds = -1; s.nextSurge = s.time + 180; }
    }
private:
    State s;
};
} // namespace wc
