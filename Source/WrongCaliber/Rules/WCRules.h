// Wrong Caliber: the rules, with no Unreal types so they can be tested on their own.
// One instance is owned by the game mode. Everything here belongs to the TEAM; nothing assumes a single player.
// Callers send requests (Dig, Deliver, Place, Buy...). They never edit State directly.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <deque>
#include <vector>

namespace wc {

enum class Round : uint8_t { R556, R9mm, Slug, R762, R50, R40mm, Rail, Junk, Count };
constexpr int kRounds = int(Round::Count), kLayers = 3;
struct RoundDef { const char* name; int layer; int xp; double scrap; float noise; };
constexpr std::array<RoundDef, kRounds> kRoundDefs{{
    {"5.56", 0, 2, 0, .8f}, {"9mm", 0, 2, 0, .5f}, {"12 ga slug", 0, 3, 0, 1.5f}, {"7.62", 1, 6, 0, 1.2f},
    {".50 cal", 2, 14, 0, 2.5f}, {"40mm", 2, 14, 0, 4.f}, {"Rail slug", 2, 120, 0, 12.f}, {"Junk", 0, 0, .15, 0}}};
constexpr std::array<int64_t, kLayers> kLayerSize{5000, 7000, 8000};
constexpr int64_t kPile = kLayerSize[0] + kLayerSize[1] + kLayerSize[2];
constexpr double kLayerOpensAt = .40, kJunk = .10;

// ---------------------------------------------------------------- things that can be placed
enum class Kind : uint8_t { None, Wall, T556, T9, TSlug, TMG, THeavy, TGL, Hopper, Digger, Belt, Gate, Splitter, Bay, Scrap, Count };
constexpr int kKinds = int(Kind::Count);
enum class Space : uint8_t { Grid, Mount, Front };
struct KindDef { const char* name; Space space; int len, wide; double cost, growth; int xp; const char* note; };
constexpr std::array<KindDef, kKinds> kKindDefs{{
    {"", Space::Grid, 1, 1, 0, 1, 0, ""},
    {"Wall section", Space::Front, 4, 1, 220, 1.45, 0, "Four metres of wall, two turret mounts, more of them to look at"},
    {"5.56 turret", Space::Mount, 1, 1, 70, 1.24, 250, "Steady at long range"},
    {"9mm turret", Space::Mount, 1, 1, 60, 1.24, 250, "Fast, short range, always hungry"},
    {"Slug turret", Space::Mount, 1, 1, 90, 1.24, 700, "One slug, several visitors"},
    {"7.62 turret", Space::Mount, 1, 1, 340, 1.28, 5000, "A machine gun with nobody behind it"},
    {".50 turret", Space::Mount, 1, 1, 950, 1.30, 20000, "Goes through people and their plans"},
    {"40mm turret", Space::Mount, 1, 1, 1300, 1.30, 28000, "Groups only"},
    {"Ammo hopper", Space::Grid, 2, 2, 80, 1.20, 0, "Feeds matching turrets within six metres"},
    {"Digger", Space::Grid, 5, 3, 120, 2.0, 100, "Crane and hopper. Eats pile, makes belt"},
    {"Conveyor", Space::Grid, 1, 1, 3, 1, 0, "Drag to draw"},
    {"Sorting gate", Space::Grid, 1, 1, 30, 1.12, 60, "Kicks one caliber off the belt"},
    {"Splitter", Space::Grid, 1, 1, 25, 1.1, 200, "Shares one belt between its neighbours"},
    {"Stockpile bay", Space::Grid, 3, 3, 60, 1.3, 0, "Holds one caliber. Will not discuss the others"},
    {"Scrap bin", Space::Grid, 2, 2, 20, 1.2, 0, "Junk becomes a little money"}}};
constexpr bool IsTurret(Kind k) { return k >= Kind::T556 && k <= Kind::TGL; }
constexpr bool IsLane(Kind k) { return k == Kind::Belt || k == Kind::Gate || k == Kind::Splitter; }
constexpr int kTurretKinds = 6;
constexpr int TurretIndex(Kind k) { return int(k) - int(Kind::T556); }

// A gun names exactly one round. Visuals must read it from here.
struct GunDef { Round round; int magazine; double shotsPerSec, damage; int maxHits; float range; };
constexpr std::array<GunDef, kTurretKinds> kTurretDefs{{
    {Round::R556, 60, 1.6, 30, 1, 5000}, {Round::R9mm, 90, 4.2, 12, 1, 3000}, {Round::Slug, 24, .8, 78, 3, 2600},
    {Round::R762, 200, 7.0, 34, 1, 6200}, {Round::R50, 100, 3.0, 125, 4, 7800}, {Round::R40mm, 24, .8, 150, 7, 5200}}};
constexpr const GunDef& TurretDef(Kind k) { return kTurretDefs[TurretIndex(k)]; }

constexpr int kTiers = 3;
constexpr std::array<double, kTiers> kTierDamage{1, 1.7, 2.8}, kTierRate{1, 1.2, 1.45}, kTierCost{0, 3.5, 11};

// What the player holds: three families, four steps each.
struct HandDef { const char* name; double damage, shotsPerSec; int magazine; double reload; int maxHits; bool automatic; float spread; double cost; int xp; };
constexpr int kHandTiers = 4;
constexpr std::array<std::array<HandDef, kHandTiers>, 3> kHandDefs{{
    {{{"Surplus rifle", 34, 3.2, 10, 2.0, 1, false, .004f, 0, 0}, {"Carbine", 34, 6.5, 20, 1.9, 1, true, .008f, 220, 900}, {"Modern carbine", 42, 11, 30, 1.7, 1, true, .007f, 900, 7000}, {"Light machine gun", 50, 13, 100, 2.6, 2, true, .010f, 2800, 24000}}},
    {{{"Service pistol", 24, 4.5, 15, 1.4, 1, false, .008f, 0, 0}, {"Machine pistol", 24, 12, 20, 1.4, 1, true, .020f, 180, 700}, {"Open-bolt SMG", 34, 9.5, 32, 1.7, 1, true, .013f, 750, 6000}, {"MP5", 46, 13.5, 30, 1.5, 2, true, .007f, 2600, 22000}}},
    {{{"Break-action", 120, 2.2, 2, 1.7, 2, false, .010f, 0, 0}, {"Pump-action", 130, 1.25, 6, 2.2, 3, false, .009f, 200, 800}, {"Semi-automatic", 150, 3.0, 8, 2.3, 3, false, .009f, 850, 6500}, {"Drum-fed automatic", 160, 5.2, 20, 2.6, 4, true, .014f, 2700, 23000}}}}};
constexpr Round HandRound(int family) { return Round(family); }          // 0: 5.56, 1: 9mm, 2: slug
constexpr Kind HandTurret(int family) { return Kind(int(Kind::T556) + family); }

// The heavy emplacement on its rail: one gun, dragged through the twentieth century.
struct EmplacementDef { const char* name; const char* year; Round round; double damage, shotsPerSec; int maxHits; double heat, cost; int xp; };
constexpr int kEmplacements = 5;
constexpr std::array<EmplacementDef, kEmplacements> kEmplacementDefs{{
    {"Water-cooled gun", "1917", Round::R762, 42, 8.5, 2, .012, 320, 3000}, {"Air-cooled gun", "1942", Round::R762, 54, 13, 2, .022, 1200, 9000},
    {"Heavy .50", "1965", Round::R50, 190, 8, 5, .030, 3200, 24000}, {"Rotary .50", "1998", Round::R50, 210, 24, 5, .010, 7000, 46000}, {"Coil gun", "Next year", Round::Rail, 2600, .9, 60, .30, 13000, 72000}}};

constexpr std::array<double, kTiers> kWallHp{500, 1200, 2600}, kWallCost{0, 450, 2600};
constexpr std::array<int, kTiers> kWallXp{0, 2500, 20000};
enum class Perk : uint8_t { Bucket, Digger, BeltSpeed, Repair, Cooling, Quiet, Count };
constexpr int kPerks = int(Perk::Count);
struct PerkDef { const char* name; const char* note; double cost, growth; int max; };
constexpr std::array<PerkDef, kPerks> kPerkDefs{{{"Bigger bucket", "Carry 15 more per trip", 50, 1.7, 8}, {"Digger motor", "Every digger works faster", 180, 1.75, 6}, {"Belt speed", "Every conveyor runs faster", 140, 1.9, 4},
    {"Repair crew", "There is no crew. The wall mends itself", 150, 1.6, 6}, {"Barrel cooling", "The emplacement runs 30% cooler", 200, 1.6, 5}, {"Muzzle brakes", "All guns 12% quieter. They hear less, you earn less", 250, 1.7, 5}}};

// ---------------------------------------------------------------- the yard, one metre squares
constexpr int GX = 50, GY = 46, kSections = 12, kMounts = kSections * 2, kMaxThings = 900;
constexpr double kX0 = -5200, kY0 = -2300, kCell = 100;                       // corner of square 0,0 in Unreal centimetres
constexpr double CellX(double x) { return kX0 + (x + .5) * kCell; }
constexpr double CellY(double y) { return kY0 + (y + .5) * kCell; }
constexpr double SectionY(int s) { return -2200 + 400.0 * s; }
constexpr double MountY(int m) { return -2300 + 200.0 * m; }
constexpr int DX[4] = {1, 0, -1, 0}, DY[4] = {0, 1, 0, -1};                    // 0 is toward the wall
constexpr double kFeedReach = 650;
constexpr int kHopperCap = 260, kLaneMax = 4;
constexpr float kGap = .25f;

struct Thing { Kind kind = Kind::None; uint8_t dir = 0; Round round = Round::Count; uint8_t flip = 0; int16_t x = 0, y = 0; int32_t n = 0; float t = 0; };
// One visible item on a belt stands for n rounds of one caliber.
struct Item { Round round; uint8_t in, out; bool sorted; int16_t n; float p; int32_t slot; float wait; };
struct Lane { std::array<Item, kLaneMax> it; int n = 0; };

enum class Lesson : uint8_t { Scoop, Sort, Hopper, Buy, Digger, Belt, Gate, Feed, Count };
enum class Result : uint8_t { Ok, Locked, TooPoor, WrongBay, Empty, Full, Blocked, NoWall, NotEmpty };
enum class Phase : uint8_t { Choose, Build, Work, Done };

struct State {
    Phase phase = Phase::Choose; int start = 1;       // which caliber the shift began with
    double time = 0, money = 0; int64_t xp = 0, kills = 0, breaches = 0, sorted = 0;
    std::array<int64_t, kLayers> dug{};
    std::array<int64_t, kRounds> byRound{};           // sorted so far, for the report
    std::array<int, kKinds> spare{}, owned{};         // owned but not placed; owned in total (sets the next price)
    std::array<int, kTurretKinds> tier{};
    std::array<int, kPerks> perks{};
    int handTier = 0, wallTier = 0, emplacement = -1; double emplacementY = 0;
    int wallA = 0, wallN = 0;                         // the wall is one unbroken run of sections
    std::array<double, kSections> hp{}; std::array<float, kSections> heat{};
    double ease = 1, lullEnds = 0, felt = 0; int heatLevel = 0, heatPeak = 0, opened = 0; double rushEnds = -1;
    uint32_t learned = 0;
    std::array<int64_t, kRounds> reserve{};           // sorted rounds with no bay to go to; they arrive when one is placed
    int crowd = 0, handMag = -1, handPocket = 0, gunBox = 0;      // only used in saves: who was outside, and what was in the guns
    std::array<Thing, kMaxThings> things{}; int nThings = 0;
};

class Rules {
public:
    const State& Get() const { return s; }
    Rules() { grid.assign(GX * GY, -1); mounts.fill(-1); blocked.assign(GX * GY, 0); }

    // ---- lessons, layers
    bool Learned(Lesson l) const { return s.learned >> int(l) & 1; }
    void Learn(Lesson l) { s.learned |= 1u << int(l); }
    int64_t Dug() const { return s.dug[0] + s.dug[1] + s.dug[2]; }
    int64_t PileLeft() const { return kPile - Dug(); }
    int64_t Unsorted() const { return kPile - s.sorted; }
    bool LayerOpen(int l) const { return l <= s.opened || double(s.dug[l - 1]) >= kLayerOpensAt * double(kLayerSize[l - 1]); }
    int DeepestLayer() const { int d = 0; for (int l = 1; l < kLayers; ++l) if (LayerOpen(l)) d = l; return d; }
    int64_t RoundsToNextLayer() const { const int d = DeepestLayer(); return d + 1 >= kLayers ? 0 : std::max<int64_t>(0, int64_t(kLayerOpensAt * double(kLayerSize[d])) + 1 - s.dug[d]); }

    // ---- the shift
    void Begin(int caliber) {
        const State fresh; s = fresh; lanes.clear(); queues.clear(); Reindex();
        s.start = caliber; s.phase = Phase::Build; s.money = 120; s.wallTier = 0;
        s.spare[int(Kind::Wall)] = 3; s.spare[int(HandTurret(caliber))] = 1; s.spare[int(Kind::Hopper)] = 1;
        s.owned[int(Kind::Wall)] = 3; s.owned[int(HandTurret(caliber))] = 1; s.owned[int(Kind::Hopper)] = 1;
        // The bays that match the top of the pile are already standing. They can be moved like anything else.
        for (int i = 0; i < 3; ++i) { AddThing(Kind::Bay, 36, 33 - 4 * i, 0, Round((caliber + i) % 3)); }
        AddThing(Kind::Scrap, 36, 17, 0, Round::Junk); s.owned[int(Kind::Bay)] = 3; s.owned[int(Kind::Scrap)] = 1;
    }
    bool ReadyToWork() const { return s.phase == Phase::Build && s.wallN >= 3 && s.spare[int(Kind::Hopper)] == 0 && s.spare[int(HandTurret(s.start))] == 0; }
    // The first hopper comes part full, so the first turret has something to say.
    void StartWork() { if (!ReadyToWork()) return; s.phase = Phase::Work; for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Hopper) { s.things[i].round = Round(s.start); s.things[i].n = 90; } }

    // ---- digging and sorting. unit01 is a random number in [0,1), supplied by the caller so runs can be repeated.
    Result Dig(int layer, double u01, Round& out) {
        if (layer < 0 || layer >= kLayers || !LayerOpen(layer)) return Result::Locked;
        if (s.dug[layer] >= kLayerSize[layer]) return Result::Empty;
        ++s.dug[layer];
        if (u01 < kJunk) { out = Round::Junk; return Result::Ok; }
        const double u = (u01 - kJunk) / (1 - kJunk); const Round a = Round(s.start), b = Round((s.start + 1) % 3), c = Round((s.start + 2) % 3);
        out = layer == 0 ? (u < .5 ? a : u < .75 ? b : c) : layer == 1 ? (u < .18 ? a : u < .30 ? b : u < .42 ? c : Round::R762) : (u < .10 ? a : u < .34 ? Round::R762 : u < .70 ? Round::R50 : u < .985 ? Round::R40mm : Round::Rail);
        return Result::Ok;
    }
    // XP is earned only here: the right round reaching the right place for the first time.
    void Credit(Round r, int64_t n, int id = -1) { s.sorted += n; s.byRound[int(r)] += n; s.xp += n * kRoundDefs[int(r)].xp; s.money += double(n) * kRoundDefs[int(r)].scrap; events.push_back({Event::Sorted, r, int(n), id, 0}); }
    // By hand: rounds from a bucket into a thing. Fresh rounds score; rounds already sorted once do not.
    int Put(int id, Round r, int n, bool wasSorted) {
        if (id < 0 || id >= s.nThings || n <= 0) return 0; Thing& t = s.things[id];
        if (t.kind == Kind::Scrap) { if (r != Round::Junk) return 0; Credit(r, n, id); return n; }
        if (r == Round::Junk) return 0;
        if (t.kind == Kind::Bay) { if (t.round == Round::Count) t.round = r; if (t.round != r) return 0; t.n += n; if (!wasSorted) Credit(r, n, id); return n; }
        if (t.kind == Kind::Hopper) { if (t.n == 0 && !Fed(id)) t.round = r; if (t.round == Round::Count) t.round = r; if (t.round != r) return 0; n = std::min(n, kHopperCap - t.n); if (n <= 0) return 0; t.n += n; if (!wasSorted) Credit(r, n, id); return n; }
        return 0;
    }
    int Take(int id, int want) { if (id < 0 || id >= s.nThings) return 0; Thing& t = s.things[id]; if (t.kind != Kind::Bay && t.kind != Kind::Hopper) return 0; const int n = std::clamp(want, 0, t.n); t.n -= n; return n; }
    void SetRound(int id, Round r) { if (id >= 0 && id < s.nThings) { Thing& t = s.things[id]; if (t.kind == Kind::Gate || ((t.kind == Kind::Bay || t.kind == Kind::Hopper) && t.n == 0)) { t.round = r; Reroute(id); Bump(); } } }
    // Hands into the belt: takes one item off a lane so a jam can be cleared by a person with a bucket.
    bool Pluck(int id, Item& out) { if (id < 0 || id >= int(lanes.size()) || !lanes[id].n) return false; Lane& l = lanes[id]; out = l.it[0]; for (int i = 1; i < l.n; ++i) l.it[i - 1] = l.it[i]; --l.n; return true; }

    // ---- placing
    static void Dims(Kind k, int dir, int& w, int& h) { const KindDef& d = kKindDefs[int(k)]; w = dir & 1 ? d.wide : d.len; h = dir & 1 ? d.len : d.wide; }
    int At(int x, int y) const { return x < 0 || y < 0 || x >= GX || y >= GY ? -1 : grid[y * GX + x]; }
    bool HasWall(int section) const { return section >= s.wallA && section < s.wallA + s.wallN; }
    static bool RampAt(int section) { return section % 3 == 1; }              // any three neighbours include exactly one
    static bool RampCell(int x, int y) { if (x < 46) return false; for (int c = 1; c < kSections; c += 3) if (y >= 4 * c + 1 && y <= 4 * c + 2) return true; return false; }
    // Grid things use x,y as their lowest corner. Mounts use x as the mount number, walls as the section number.
    Result CanPlace(Kind k, int x, int y, int dir, int ignore = -1) const {
        switch (kKindDefs[int(k)].space) {
        case Space::Front: return x < 0 || x >= kSections ? Result::Blocked : HasWall(x) ? Result::Blocked : s.wallN == 0 || x == s.wallA - 1 || x == s.wallA + s.wallN ? Result::Ok : Result::NoWall;
        case Space::Mount: return x < 0 || x >= kMounts ? Result::Blocked : !HasWall(x / 2) ? Result::NoWall : mounts[x] >= 0 && mounts[x] != ignore ? Result::Blocked : Result::Ok;
        default: break;
        }
        int w, h; Dims(k, dir, w, h); if (x < 0 || y < 0 || x + w > GX || y + h > GY - 0 || x + w > 48) return Result::Blocked;
        for (int j = y; j < y + h; ++j) for (int i = x; i < x + w; ++i) { const int g = At(i, j); if (g >= 0 && g != ignore && !(IsLane(k) && IsLane(s.things[g].kind))) return Result::Blocked; if (blocked[j * GX + i] || RampCell(i, j)) return Result::Blocked; }
        return Result::Ok;
    }
    double Cost(Kind k) const { const KindDef& d = kKindDefs[int(k)]; const int base = k == Kind::Wall ? 3 : k == Kind::Bay ? 3 : k == Kind::Hopper || k == Kind::Scrap || k == HandTurret(s.start) ? 1 : 0; return d.cost * std::pow(d.growth, std::max(0, s.owned[int(k)] - base)); }
    int UnlockXp(Kind k) const { return k == HandTurret(s.start) ? 0 : kKindDefs[int(k)].xp; }
    bool Unlocked(Kind k) const { return s.xp >= UnlockXp(k) && (k != Kind::Wall || s.owned[int(k)] < kSections); }
    Result CanAfford(Kind k) const { return s.spare[int(k)] > 0 ? Result::Ok : s.phase == Phase::Build || !Unlocked(k) ? Result::Locked : s.money < Cost(k) ? Result::TooPoor : Result::Ok; }
    int lastPlaced = -1;
    Result Place(Kind k, int x, int y, int dir, Round r = Round::Count, bool flip = false) {
        Result c = CanAfford(k); if (c != Result::Ok) return c; c = CanPlace(k, x, y, dir); if (c != Result::Ok) return c;
        if (IsLane(k)) { const int g = At(x, y); if (g >= 0) { if (s.things[g].kind == k) { s.things[g].dir = uint8_t(dir); if (k == Kind::Gate) { s.things[g].round = r; s.things[g].flip = flip; } Reroute(g); Bump(); lastPlaced = g; return Result::Ok; } if (k == Kind::Belt) return Result::Blocked; } }
        if (kKindDefs[int(k)].space != Space::Front && s.nThings >= kMaxThings) return Result::Full;
        if (s.spare[int(k)] > 0) --s.spare[int(k)]; else { s.money -= Cost(k); ++s.owned[int(k)]; }
        if (k == Kind::Wall) { if (s.wallN == 0 || x < s.wallA) s.wallA = x; ++s.wallN; s.hp[x] = kWallHp[s.wallTier]; Bump(); return Result::Ok; }
        if (IsLane(k)) { const int g = At(x, y); if (g >= 0) Remove(g); }
        AddThing(k, x, y, dir, r, flip); return Result::Ok;
    }
    Result Move(int id, int x, int y, int dir) {
        if (id < 0 || id >= s.nThings) return Result::Blocked; const Result c = CanPlace(s.things[id].kind, x, y, dir, id); if (c != Result::Ok) return c;
        if (IsLane(s.things[id].kind)) { const int g = At(x, y); if (g >= 0 && g != id) return Result::Blocked; }
        s.things[id].x = int16_t(x); s.things[id].y = int16_t(y); s.things[id].dir = uint8_t(dir); Reroute(id); Reindex(); return Result::Ok;
    }
    // Back into the crate, free of charge. A bay with rounds in it can be moved but not packed.
    Result Remove(int id) {
        if (id < 0 || id >= s.nThings) return Result::Blocked; Thing t = s.things[id];
        if (t.kind == Kind::Bay && t.n > 0) return Result::NotEmpty;
        if (t.n > 0 && t.kind == Kind::Hopper) { const int b = FindBay(t.round); if (b < 0) return Result::NotEmpty; s.things[b].n += t.n; }
        if (IsTurret(t.kind) && t.n > 0) GiveBack(TurretDef(t.kind).round, t.n / 3);
        for (int i = 0; i < lanes[id].n; ++i) { const Item& it = lanes[id].it[i]; if (it.sorted) GiveBack(it.round, it.n); else UnDig(it.round, it.n); }
        for (Round r : queues[id]) UnDig(r, 1);
        ++s.spare[int(t.kind)]; const int last = s.nThings - 1; if (id != last) { s.things[id] = s.things[last]; lanes[id] = lanes[last]; queues[id] = std::move(queues[last]); }
        s.things[last] = Thing(); --s.nThings; lanes.pop_back(); queues.pop_back(); events.push_back({Event::Removed, Round::Count, id, last, 0}); Reindex(); return Result::Ok;
    }
    Result RemoveWall(int section) {
        if (!HasWall(section) || s.wallN <= 3 || (section != s.wallA && section != s.wallA + s.wallN - 1)) return Result::Blocked;
        if (mounts[section * 2] >= 0 || mounts[section * 2 + 1] >= 0) return Result::NotEmpty;
        if (section == s.wallA) ++s.wallA; --s.wallN; ++s.spare[int(Kind::Wall)]; if (s.emplacement >= 0) SlideEmplacement(0); Bump(); return Result::Ok;
    }
    void SetBlocked(int x, int y, bool b) { blocked[y * GX + x] = b; }
    int FindBay(Round r) const { for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Bay && s.things[i].round == r) return i; return -1; }
    int Mount(int m) const { return m < 0 || m >= kMounts ? -1 : mounts[m]; }
    int64_t InBays(Round r) const { int64_t n = 0; for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Bay && s.things[i].round == r) n += s.things[i].n; return n; }
    int64_t InHoppers(Round r) const { int64_t n = 0; for (int i = 0; i < s.nThings; ++i) if (s.things[i].kind == Kind::Hopper && s.things[i].round == r) n += s.things[i].n; return n; }
    int CountOf(Kind k) const { int n = 0; for (int i = 0; i < s.nThings; ++i) n += s.things[i].kind == k; return n; }
    double CentreX(const Thing& t) const { int w, h; Dims(t.kind, t.dir, w, h); return kX0 + (t.x + w * .5) * kCell; }
    double CentreY(const Thing& t) const { if (IsTurret(t.kind)) return MountY(t.x) + 0; int w, h; Dims(t.kind, t.dir, w, h); return kY0 + (t.y + h * .5) * kCell; }
    unsigned Version() const { return version; }                               // changes whenever the layout does

    // ---- ammunition at the wall
    int HopperFor(Round r, double y) const { int best = -1; double bd = kFeedReach; for (int i = 0; i < s.nThings; ++i) { const Thing& t = s.things[i]; if (t.kind != Kind::Hopper || t.round != r || CentreX(t) < -1100) continue; const double d = std::abs(CentreY(t) - y); if (d > kFeedReach) continue; const bool full = t.n > 0, had = best >= 0 && s.things[best].n > 0; if (best < 0 || (full && !had) || (full == had && d <= bd)) { bd = d; best = i; } } return best; }
    int DrawAt(Round r, double y, int want) { int got = 0; for (int pass = 0; pass < 4 && got < want; ++pass) { const int h = HopperFor(r, y); if (h < 0 || s.things[h].n == 0) break; const int n = std::min(want - got, s.things[h].n); s.things[h].n -= n; got += n; } return got; }
    // Turret magazines live in the thing itself, so moving a turret moves its rounds. One round is three shots.
    int& Magazine(int id) { return s.things[id].n; }
    double TurretDamage(Kind k) const { return TurretDef(k).damage * kTierDamage[s.tier[TurretIndex(k)]]; }
    double TurretRate(Kind k) const { return TurretDef(k).shotsPerSec * kTierRate[s.tier[TurretIndex(k)]]; }

    // ---- buying
    int TierXp(Kind k) const { const int t = s.tier[TurretIndex(k)] + 1; return int(std::max(500, UnlockXp(k)) * (t == 1 ? 1.5 : 3.0)) + (t == 1 ? 900 : 9000); }
    double TierCost(Kind k) const { const int t = s.tier[TurretIndex(k)] + 1; return t < kTiers ? kKindDefs[int(k)].cost * kTierCost[t] : 0; }
    Result BuyTier(Kind k) { int& t = s.tier[TurretIndex(k)]; if (t + 1 >= kTiers) return Result::Full; if (s.xp < TierXp(k) || !s.owned[int(k)]) return Result::Locked; return Pay(TierCost(k), [&] { ++t; Bump(); }); }
    const HandDef& Hand() const { return kHandDefs[s.start][s.handTier]; }
    Result BuyHand() { if (s.handTier + 1 >= kHandTiers) return Result::Full; const HandDef& d = kHandDefs[s.start][s.handTier + 1]; if (s.xp < d.xp) return Result::Locked; return Pay(d.cost, [&] { ++s.handTier; }); }
    Result BuyEmplacement() { if (s.emplacement + 1 >= kEmplacements) return Result::Full; const EmplacementDef& d = kEmplacementDefs[s.emplacement + 1]; if (s.xp < d.xp) return Result::Locked; return Pay(d.cost, [&] { if (++s.emplacement == 0) s.emplacementY = SectionY(s.wallA) + 200.0 * (s.wallN - 1); }); }
    void SlideEmplacement(double dy) { const double a = SectionY(s.wallA) - 130, b = SectionY(s.wallA + s.wallN - 1) + 130; s.emplacementY = std::clamp(s.emplacementY + dy, a, b); }
    Result BuyWall() { const int t = s.wallTier + 1; if (t >= kTiers) return Result::Full; if (s.xp < kWallXp[t]) return Result::Locked; return Pay(kWallCost[t], [&] { s.wallTier = t; for (double& h : s.hp) h = kWallHp[t]; Bump(); }); }
    double PerkCost(Perk p) const { return kPerkDefs[int(p)].cost * std::pow(kPerkDefs[int(p)].growth, s.perks[int(p)]); }
    Result BuyPerk(Perk p) { if (s.perks[int(p)] >= kPerkDefs[int(p)].max) return Result::Full; return Pay(PerkCost(p), [&] { ++s.perks[int(p)]; }); }
    int BucketSize() const { return 30 + 15 * s.perks[int(Perk::Bucket)]; }
    double DiggerRate() const { return 7.0 * std::pow(1.5, s.perks[int(Perk::Digger)]); }
    double BeltSpeed() const { return 1.3 * (1 + .35 * s.perks[int(Perk::BeltSpeed)]); }                        // squares a second
    double Cooling() const { return 1 + .3 * s.perks[int(Perk::Cooling)]; }

    // ---- noise, heat and who hears it
    int SectionAt(double y) const { return std::clamp(int((y + 2400) / 400), 0, kSections - 1); }
    void Noise(double y, Round r, double scale = 1) { s.heat[SectionAt(y)] += float(kRoundDefs[int(r)].noise * scale * std::pow(.88, s.perks[int(Perk::Quiet)])); }
    double Loudness() const { double v = 0; for (float h : s.heat) v += h; return v; }
    // Damage a second of everything on the wall. The horde sizes itself against this, so a stronger wall always draws a bigger crowd.
    double Strength() const {
        double v = Hand().damage * std::min(Hand().shotsPerSec, 8.0) * .30;
        for (int i = 0; i < s.nThings; ++i) if (IsTurret(s.things[i].kind)) { const GunDef& d = TurretDef(s.things[i].kind); v += TurretDamage(s.things[i].kind) * TurretRate(s.things[i].kind) * (1 + .35 * (d.maxHits - 1)); }
        if (s.emplacement >= 0) { const EmplacementDef& d = kEmplacementDefs[s.emplacement]; v += d.damage * d.shotsPerSec * .35; }
        return v;
    }
    double HeatFull() const { double v = Hand().shotsPerSec * .3 * kRoundDefs[s.start].noise; for (int i = 0; i < s.nThings; ++i) if (IsTurret(s.things[i].kind)) v += TurretRate(s.things[i].kind) * kRoundDefs[int(TurretDef(s.things[i].kind).round)].noise; return std::max(1.0, v * kHeatFade); }
    double HeatShare() const { return std::min(1.0, Loudness() / HeatFull()); }
    static constexpr double kHeatFade = 24;
    static constexpr int kHeatLevels = 6;
    double HeatMeter() const { return std::log2(1 + Loudness() / 14); }        // 0 to about 7
    // Visitors a second. Begins as one stray every ten seconds.
    double Pressure() const {
        if (s.phase != Phase::Work || s.time < s.lullEnds) return 0;
        const double grow = std::min(1.0, .10 + s.time / 200);                  // the first minutes stay quiet whatever is built
        return (.12 + .00125 * std::pow(s.felt, 1.18) * (.40 + .95 * HeatShare())) * grow * s.ease * (Rushing() ? 1.8 : 1);
    }
    bool Rushing() const { return s.time < s.rushEnds; }
    int AliveCap() const { return int(std::min(1500.0, 24 + Pressure() * 130)); }
    double ZombieHealth() const { return 22 * (1 + .30 * std::pow(s.felt / 60, .42)); }
    double KillPay() const { return 14.0 / (1 + s.felt / 320); }          // the first visitors are worth a great deal
    void Kill(double pay) { if (s.phase == Phase::Work || s.phase == Phase::Done) { ++s.kills; s.money += pay; } }

    // Returns true when a section gives way. Unlocks, XP and stockpiles are never taken.
    double WallMax() const { return kWallHp[s.wallTier]; }
    bool HitWall(int section, double dmg) {
        if (s.phase != Phase::Work) return false;
        if (!HasWall(section)) section = std::clamp(section, s.wallA, s.wallA + s.wallN - 1);
        s.hp[section] -= dmg; if (s.hp[section] > 0) return false;
        ++s.breaches; s.money -= std::max(s.money * .10, std::min(s.money, 20 + s.time / 8)); for (int i = 0; i < kSections; ++i) s.hp[i] = std::max(s.hp[i], WallMax() * .6);
        s.ease = std::max(.5, s.ease * .75); s.lullEnds = s.time + 12; s.rushEnds = -1; for (float& h : s.heat) h *= .4f; return true;
    }
    void Repair(int section, double hp) { if (HasWall(section)) s.hp[section] = std::min(WallMax(), s.hp[section] + hp); }
    double WallLow() const { double v = 1; for (int i = s.wallA; i < s.wallA + s.wallN; ++i) v = std::min(v, s.hp[i] / WallMax()); return v; }

    // ---- each step
    struct Event { enum Type : uint8_t { Sorted, Removed, HeatUp, Loose } type; Round round; int a, b; double v; };
    std::vector<Event> events;                                                  // read and cleared by the game every frame

    void Step(double dt) {
        if (s.phase == Phase::Work) {
            s.time += dt; s.opened = std::max(s.opened, DeepestLayer()); { const double now = Strength(); s.felt += (now - s.felt) * (now > s.felt ? 1 - std::exp(-dt / 45) : 1 - std::exp(-dt / 8)); }   // a new gun buys most of a minute of relief before word gets round
            const float fade = float(std::exp(-dt / kHeatFade)); for (float& h : s.heat) h *= fade;
            if (WallLow() >= .85) s.ease = std::max(s.ease, std::min(1.25, s.ease + .0025 * dt));
            const double rep = .6 + 4.0 * s.perks[int(Perk::Repair)]; for (int i = s.wallA; i < s.wallA + s.wallN; ++i) Repair(i, rep * dt);
            const double m = HeatMeter(); if (m > s.heatLevel + 1.1 && s.heatLevel < kHeatLevels) { ++s.heatLevel; if (s.heatLevel > s.heatPeak) { s.heatPeak = s.heatLevel; if (s.heatLevel >= 2) s.rushEnds = s.time + 35; events.push_back({Event::HeatUp, Round::Count, s.heatLevel, 1, 0}); } } else if (m < s.heatLevel - .35 && s.heatLevel > 0) --s.heatLevel;
            if (s.sorted >= kPile) s.phase = Phase::Done;
        }
        for (int q = 0; q < kRounds; ++q) if (s.reserve[q] > 0) { const int b = FindBay(Round(q)); if (b >= 0) { s.things[b].n += int(s.reserve[q]); s.reserve[q] = 0; } }
        if (s.phase != Phase::Choose) StepLine(float(dt));
    }

    // ---- the line. Items ride squares; each square hands its first item to whatever is ahead of it.
    std::vector<Lane> lanes; std::vector<std::deque<Round>> queues;             // same index as things
    bool Fed(int id) const { const Thing& t = s.things[id]; int w, h; Dims(t.kind, t.dir, w, h); for (int e = 0; e < 4; ++e) for (int k = 0; k < (e & 1 ? w : h); ++k) { int x, y; Edge(t, w, h, e, k, x, y); const int g = At(x, y); if (g >= 0 && IsLane(s.things[g].kind) && s.things[g].dir == (e + 2) % 4) return true; } return false; }
    void DiggerOut(const Thing& t, int& x, int& y) const { int w, h; Dims(t.kind, t.dir, w, h); Edge(t, w, h, t.dir, 1, x, y); }
    bool Stuck(int id) const { return id < int(lanes.size()) && lanes[id].n && lanes[id].it[0].wait > 4 && lanes[id].it[0].p >= 1; }
    // Why the first item on a square is waiting: 0 not stuck, 1 nothing ahead, 2 wrong caliber, 3 simply full.
    int StuckWhy(int id) const { if (!Stuck(id)) return 0; const Thing& t = s.things[id]; const Item& it = lanes[id].it[0]; const int g = At(t.x + DX[it.out], t.y + DY[it.out]); if (g < 0) return 1; const Thing& u = s.things[g];
        if (u.kind == Kind::Bay || u.kind == Kind::Hopper) return u.round != it.round && u.round != Round::Count ? 2 : u.kind == Kind::Bay ? 2 : 3; return IsLane(u.kind) ? (u.dir == (it.out + 2) % 4 ? 1 : 3) : 1; }
    int64_t OnBelts() const { int64_t n = 0; for (auto& l : lanes) for (int i = 0; i < l.n; ++i) if (!l.it[i].sorted) n += l.it[i].n; for (auto& q : queues) n += int64_t(q.size()); return n; }

    // Loads a saved state. The caller has checked its version and size. Rounds that were on belts go back where they came from first (see Settle).
    void Restore(const State& saved) { s = saved; lanes.assign(s.nThings, Lane()); queues.assign(s.nThings, {}); Reindex(); }
    // Makes a copy fit to save: nothing in the air, nothing lost.
    State Settled(const std::array<int, kRounds>& fresh, const std::array<int, kRounds>& sorted) const { Rules c = *this; for (size_t i = 0; i < c.lanes.size(); ++i) { for (int k = 0; k < c.lanes[i].n; ++k) { const Item& it = c.lanes[i].it[k]; if (it.sorted) c.GiveBack(it.round, it.n); else c.UnDig(it.round, it.n); } for (Round r : c.queues[i]) c.UnDig(r, 1); } for (int r = 0; r < kRounds; ++r) { c.UnDig(Round(r), fresh[r]); c.GiveBack(Round(r), sorted[r]); }
        // Every round dug is either sorted or in the air. Any that slipped through goes back to the pile, so a shift can always be finished.
        int64_t lost = c.Dug() - c.s.sorted; for (int l = kLayers - 1; l >= 0 && lost > 0; --l) { const int64_t n = std::min(lost, c.s.dug[l]); c.s.dug[l] -= n; lost -= n; } return c.s; }
    // Rounds a player drops or a removed belt was carrying. Unsorted ones count as still in the pile.
    void UnDig(Round r, int n) { for (int k = 0; k < n; ++k) { int l = r == Round::Junk ? 0 : kRoundDefs[int(r)].layer; for (int j = 0; j < kLayers && s.dug[l] == 0; ++j) l = (l + 1) % kLayers; if (s.dug[l] > 0) --s.dug[l]; } }
    void GiveBack(Round r, int n) { const int b = FindBay(r); if (b >= 0) s.things[b].n += n; else if (n > 0 && r != Round::Junk) s.reserve[int(r)] += n; }

private:
    State s; std::vector<int16_t> grid; std::array<int16_t, kMounts> mounts; std::vector<uint8_t> blocked; unsigned version = 1;
    void Bump() { ++version; }
    template <class F> Result Pay(double c, F f) { if (s.money < c) return Result::TooPoor; s.money -= c; f(); return Result::Ok; }
    static void Edge(const Thing& t, int w, int h, int e, int k, int& x, int& y) { x = e == 0 ? t.x + w : e == 2 ? t.x - 1 : t.x + k; y = e == 1 ? t.y + h : e == 3 ? t.y - 1 : t.y + k; }
    int AddThing(Kind k, int x, int y, int dir, Round r, bool flip = false) {
        if (s.nThings >= kMaxThings) return -1; Thing t; t.kind = k; t.x = int16_t(x); t.y = int16_t(y); t.dir = uint8_t(dir); t.round = r; t.flip = flip; s.things[s.nThings++] = t; lanes.push_back(Lane()); queues.push_back({}); Reindex(); return lastPlaced = s.nThings - 1;
    }
    void Reindex() {
        grid.assign(GX * GY, -1); mounts.fill(-1); for (int i = 0; i < s.nThings; ++i) { const Thing& t = s.things[i]; if (IsTurret(t.kind)) { mounts[t.x] = int16_t(i); continue; } int w, h; Dims(t.kind, t.dir, w, h); for (int b = t.y; b < t.y + h; ++b) for (int a = t.x; a < t.x + w; ++a) if (a >= 0 && b >= 0 && a < GX && b < GY) grid[b * GX + a] = int16_t(i); }
        Bump();
    }
    static uint8_t Way(const Thing& t, Round r) { return t.kind == Kind::Gate && r == t.round ? uint8_t((t.dir + (t.flip ? 3 : 1)) % 4) : t.dir; }
    void Reroute(int id) { if (IsLane(s.things[id].kind)) for (int i = 0; i < lanes[id].n; ++i) { Item& it = lanes[id].it[i]; it.out = Way(s.things[id], it.round); it.wait = 0; } }      // whatever is riding a square when it is turned or reset
    bool Enter(int id, int from, Item it) {
        Thing& t = s.things[id]; Lane& l = lanes[id]; if (l.n >= kLaneMax || (l.n && l.it[l.n - 1].p < kGap)) return false;
        if (t.dir == (from + 2) % 4) return false;                             // head on
        it.in = uint8_t(from); it.out = Way(t, it.round); it.p = 0; it.wait = 0;
        if (t.kind == Kind::Splitter) { for (int k = 0; k < 3; ++k) { const int turn[3] = {0, 1, 3}; const int o = (t.dir + turn[(int(t.t) + k) % 3]) % 4; if (o == (from + 2) % 4) continue; const int g = At(t.x + DX[o], t.y + DY[o]); if (g >= 0 && Would(g, o, it)) { it.out = uint8_t(o); t.t = float((int(t.t) + k + 1) % 3); break; } } }
        l.it[l.n++] = it; return true;
    }
    bool Would(int id, int d, const Item& it) const { const Thing& t = s.things[id]; if (IsLane(t.kind)) return t.dir != (d + 2) % 4 && lanes[id].n < kLaneMax && (!lanes[id].n || lanes[id].it[lanes[id].n - 1].p >= kGap); if (t.kind == Kind::Bay) return t.round == it.round || (t.round == Round::Count && it.round != Round::Junk); if (t.kind == Kind::Hopper) return (t.round == it.round || t.round == Round::Count) && t.n < kHopperCap && it.round != Round::Junk; return t.kind == Kind::Scrap; }
    // Hands an item on. A hopper takes only what fits; the rest of the batch waits on the belt.
    bool Hand(int id, int d, Item& it) {
        if (id < 0) return false; if (IsLane(s.things[id].kind)) return Enter(id, d, it); if (!Would(id, d, it)) return false;
        Thing& t = s.things[id]; if (t.kind == Kind::Scrap) { if (it.round == Round::Junk) Credit(it.round, it.n, id); else { if (it.sorted) GiveBack(it.round, it.n); else UnDig(it.round, it.n); events.push_back({Event::Loose, it.round, it.n, id, 0}); } return true; }   // good rounds are thrown back on the pile
        const int n = t.kind == Kind::Hopper ? std::min<int>(it.n, kHopperCap - t.n) : it.n;
        if (t.round == Round::Count) t.round = it.round; t.n += n; if (!it.sorted) Credit(it.round, n, id); it.n = int16_t(it.n - n); return it.n <= 0;
    }
    void StepLine(float dt) {
        const float v = float(BeltSpeed()) * dt; const double perLane = BeltSpeed() / kGap * .8;
        for (int i = 0; i < s.nThings; ++i) {
            Thing& t = s.things[i];
            if (IsLane(t.kind)) {
                Lane& l = lanes[i]; float room = 1;
                for (int k = 0; k < l.n; ++k) { Item& it = l.it[k]; it.p = std::min(it.p + v, std::max(it.p, room)); room = it.p - kGap; }
                if (l.n && l.it[0].p >= 1) { Item& it = l.it[0]; if (Hand(At(t.x + DX[it.out], t.y + DY[it.out]), it.out, it)) { for (int k = 1; k < l.n; ++k) l.it[k - 1] = l.it[k]; --l.n; } else l.it[0].wait += dt; }
            } else if (t.kind == Kind::Digger && !queues[i].empty()) {
                const int batch = std::max(1, int(std::ceil(DiggerRate() / perLane))); t.t = std::min(t.t + float(DiggerRate()) * dt, batch * 2.f); if (t.t < batch) continue;
                int x, y; DiggerOut(t, x, y); const int g = At(x, y); if (g < 0 || !IsLane(s.things[g].kind)) continue;
                auto& q = queues[i]; Item it{q.front(), 0, 0, false, 1, 0, -1, 0}; for (size_t k = 1; k < q.size() && k < 40 && it.n < batch; ++k) if (q[k] == it.round) ++it.n;
                if (!Enter(g, t.dir, it)) continue; int left = it.n; for (auto p = q.begin(); p != q.end() && left;) if (*p == it.round) { p = q.erase(p); --left; } else ++p; t.t -= it.n;
            } else if (t.kind == Kind::Bay && t.n > 0) {
                t.t += dt * float(BeltSpeed()) * 2; if (t.t < 1) continue; t.t = 1; int w, h; Dims(t.kind, t.dir, w, h);
                for (int e = 0; e < 4 && t.n > 0; ++e) for (int k = 0; k < (e & 1 ? w : h) && t.n > 0; ++k) { int x, y; Edge(t, w, h, e, k, x, y); const int g = At(x, y); if (g < 0 || !IsLane(s.things[g].kind) || s.things[g].dir != e) continue; Item it{t.round, 0, 0, true, int16_t(std::min(t.n, 4)), 0, -1, 0}; if (Enter(g, e, it)) { t.n -= it.n; t.t = 0; } }
            }
        }
    }
};
} // namespace wc
