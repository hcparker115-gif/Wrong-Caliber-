// The moving city: drives itself along the player's beacons, scoops the road, sorts, feeds its guns and sells what is left.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "City/CityOdd.h"
#include "City/CityField.h"
#include "City/CityLine.h"
#include "City/CityForge.h"
#include "City/CityPaint.h"
#include "City/CitySalvage.h"
#include "City/CityOrders.h"
#include "City/CityCrane.h"
#include "City/CityDrone.h"
#include "City/CityTower.h"
#include "City/CityTrain.h"
#include "City/CityUpstairs.h"
#include "Game/WCAssets.h"
#include "Game/WCYard.h"
#include "CityCrawler.generated.h"
class AWCRigs; class AWCField; class AWCMobs; class AWCFx; class UTextRenderComponent; class UInstancedStaticMeshComponent; class UStaticMeshComponent;

// What the base stands on. The first is built; the walker and the street are meant to slot in here with their own numbers and meshes.
struct FCityChassis { const TCHAR* Name; float HalfL, HalfW, DeckZ, Speed, Turn, Sweep; };
// The new Breakwater, act 1. Numbers are shared with the art: Docs/BREAKWATER-KIT.md.
namespace Ship
{
	// Hull 02 is the same ship cut across and pulled apart: each end moves out by Sx, the sides by Sy. Fit() sets every number that follows from that.
	inline int32 Tier = 0; inline bool bBig = false; inline float Sx = 0, Sy = 0, HalfL = 1200, HalfW = 800, HouseX = 556, DepotX = -117, PadX = -1420, PadHalfX = 220, PadHalfY = 330, RingX = 850, RingY = 500, HatchX = -1040, BayBack = -600, BogieX = 635, BogieY = 575; constexpr float Cut = -400, Long = 600, Wide = 200;
	inline void Fit(int32 t) { Tier = t; bBig = t > 0; Sx = Long * t; Sy = t > 1 ? 800 : t ? Wide : 0; HalfL = 1200 + Sx; HalfW = 800 + Sy; HouseX = 556 + Sx; DepotX = -117 + Sx; PadX = -1420 - Sx; PadHalfX = 220; PadHalfY = 330; RingX = 850 + Sx; RingY = 500 + Sy; HatchX = -1040 - Sx; BayBack = -600 - Sx; BogieX = 635 + Sx; BogieY = t ? 775 : 575; }
	// Where a spot on the old deck ended up, once Fit() has set the new size. The third hull is not cut: the ends move out, the middle stays, and whatever stood on the old outer walk goes out with the rail.
	inline FVector2D Moved(const FVector2D& Q, bool bEdge = false) { const double Side = Tier > 1 ? (bEdge ? 680 : 745) : (bEdge ? 480 : 545), Step = Tier > 1 ? 600 : Wide; return FVector2D(Q.X + (Tier > 1 ? (Q.X > 100 ? Long : Q.X < -1150 ? -Long : 0) : Q.X > Cut ? Long : -Long), Q.Y + (FMath::Abs(Q.Y) > Side ? FMath::Sign(Q.Y) * Step : 0)); }
	constexpr double CrawlY = 1330, CrawlA = 1642.6964775, CrawlLoop = 4 * CrawlA + 2 * PI * 130; constexpr int32 CrawlLinks = 146;      // the long side tracks
	constexpr float RimGun = 65, BayHalf = 290, BayZ = 92, StairY = 446, LinkR = 130, LinkHalf = 150, LinkLoop = 4 * LinkHalf + 2 * PI * LinkR; constexpr int32 Links = 28; constexpr float SmallZ[] = {72, 228}, SmallR = 45;
	inline float RampRun = 260; inline float FootX() { return -1380 - Sx - RampRun; }       // the wide ramp is longer
	inline bool InBay(const FVector& Q) { return Q.X > -HalfL && Q.X < BayBack && FMath::Abs(Q.Y) < BayHalf && Q.Z < 380; }
	inline bool OnRamp(const FVector& Q) { return Q.X <= -HalfL && Q.X > -HalfL - RampRun && FMath::Abs(Q.Y) < BayHalf; }
	inline bool OnPad(const FVector2D& Q, float Grow = 0) { return Q.X <= -HalfL + Grow && Q.X > PadX - PadHalfX - Grow && FMath::Abs(Q.Y) < PadHalfY + Grow && !(PadHalfY > 400 && Q.Y > 322 + Grow && Q.X > -1627 - Sx); }      // the big one leaves a notch for the ladder
	inline bool OnWalk(const FVector2D& Q) { return FMath::Abs(Q.X) > RingX + 45 || FMath::Abs(Q.Y) > RingY + 45; }     // the outer catwalk
}
constexpr FCityChassis kChassis[] = {{TEXT("Breakwater"), 1200, 800, 420, 150, 8, .03f}, {TEXT("Breakwater, Hull 02"), 1800, 1000, 420, 150, 7, .024f}, {TEXT("Breakwater, Outriggers"), 2400, 1600, 420, 150, 6, .02f}};

// Where the city is. Local: +X ahead, +Y to the right, Z from the ground.
struct FCityFrame
{
	FVector2D P = FVector2D::ZeroVector; float Yaw = 0;
	FVector Out(const FVector& L) const { const FVector2D Q = CityTurn(FVector2D(L.X, L.Y), Yaw); return FVector(P.X + Q.X, P.Y + Q.Y, L.Z); }
	FVector In(const FVector& W) const { const FVector2D Q = CityTurn(FVector2D(W.X, W.Y) - P, -Yaw); return FVector(Q.X, Q.Y, W.Z); }
	FVector DirOut(const FVector& L) const { const FVector2D Q = CityTurn(FVector2D(L.X, L.Y), Yaw); return FVector(Q.X, Q.Y, L.Z); }
	FVector DirIn(const FVector& W) const { const FVector2D Q = CityTurn(FVector2D(W.X, W.Y), -Yaw); return FVector(Q.X, Q.Y, W.Z); }
};
struct FCityStake { FVector2D P; float Yaw = 0; bool bAuto = false; };       // bAuto: put there by the autopilot to get round something
// Moves by distance, not by time, so the preview and the real thing follow the same line at any speed.
struct FCityDrive { FCityFrame F; float V = 0; int32 Leg = 0; bool bFacing = false; double Gone = 0; bool Step(const TArray<FCityStake>& Route, float Cap, float Dt); };
struct FCityPreview { TArray<FCityFrame> Line; int32 Blocked = -1; double Length = 0, Rounds = 0, Heavy = 0; float Deepest = 0; bool bDry = false; int32 DryAt = -1; };

enum class ECityThing : uint8 { Gun, Hopper, Panel, Heavy, Depot, House, Bench, Pad, Skip, Dock, Silo, Kiosk, Gunsmith, Signal, Chemist, Welder, Pawn, Wreck, Bus, Quad, Twin, Press, Assembly, Jig, Returns, DropBin, Cradle, Sidestep, Overboard, Bookends, Parallax, Keel, HighWindow, Bookmark, Fling, PlumbLine, SmallChange, BaleOut, Confetti, ChalkLight, SlowLane, RollCall, SecondHand, LowTide, Negative, Core, Belt, Picker, Edge, Count };      // the last three live on the line, not in Things
enum class ECityTrigger : uint8 { Direct, LineUp, TwoBeat, Count }; enum class ECityOddity : uint8 { None, Arc, Glass, Count };
// The big guns stand on plots, eat from belts, and only bother with what is far away.
inline bool CityBig(ECityThing K) { return K == ECityThing::Quad || K == ECityThing::Twin; }
inline int32 CityOddOf(ECityThing K) { return K >= ECityThing::Sidestep && K <= ECityThing::Negative ? int32(K) - int32(ECityThing::Sidestep) : -1; }
inline bool CityRim(ECityThing K) { const int32 k = CityOddOf(K); return k >= 0 && !kCityOdds[k].bPlot; }      // stands with its face against the rail
// These stand on plots too, but only make things.
inline bool CityPaired(ECityThing K) { return K == ECityThing::Press || K == ECityThing::Core; }      // lies lengthways across two plots
inline bool CityPlotted(ECityThing K) { return CityBig(K) || CityPaired(K) || K == ECityThing::Assembly || (CityOddOf(K) >= 0 && !CityRim(K)); }
struct FCityBarrel { const TCHAR* Name; const TCHAR* Tag; float Range, Damage, Rate; double Cost; }; extern const FCityBarrel kCityBarrels[3];
struct FCityBuilt { wc::Round R = wc::Round::R556; int32 Barrel = 0; ECityTrigger Trigger = ECityTrigger::Direct; ECityOddity Oddity = ECityOddity::None; FCityMake Make; FString Name() const; };      // a gun put together in the shop
struct FCityThingDef { const TCHAR* Name; FVector2D Half; float High; };
extern const FCityThingDef kCityThings[int(ECityThing::Count)];

USTRUCT()
struct FCityThing
{
	GENERATED_BODY()
	ECityThing Kind = ECityThing::Panel; FVector2D P = FVector2D::ZeroVector; float Yaw = 0; wc::Round R = wc::Round::Count; double N = 0; float HP = 0;
	ECityTrigger Trigger = ECityTrigger::Direct; ECityOddity Oddity = ECityOddity::None;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts; UPROPERTY() FWCGunRig Rig; UPROPERTY() TObjectPtr<UTextRenderComponent> Sign; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Heap; int32 HeapN = 0;
	bool bFoe = false; float FoeIn = 0; int32 Target = -1; float Cool = 0, Aim = 0, Pitch = 0, Think = 0, Seed = 0, Burst = 0, Reload = 0; int32 Mag = 0; bool bDry = false, bBlind = false, bOpen = false, bSell = false; UPROPERTY() TObjectPtr<UTextRenderComponent> Sign2; UPROPERTY() TObjectPtr<UStaticMeshComponent> Fill; int32 Kills = 0, Find = -1, Shot = 0, Spot = -1;      // Spot: which seat upstairs
	// the press hall and the assembly shop. Barrel belongs to any turret
	double Ore = 0, Out = 0, Rest = 0; wc::Round OutR = wc::Round::Count; float Turn = 0, Pace = 0, Work = -1; int32 Barrel = 0; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Moves;
	// treated rounds: what this gun asks for and has in its side clip; for a press, what it makes, which die it has and how warm that is
	int32 Pref = 0; bool bOnly = false; double Fine = 0, Owed = 0; int32 V = 1, Die = -1; float Cold = 0;
	// a gun put together part by part, and how it is doing: settling on a new target, how long on the same one, shots left in this string
	FCityMake Make; FCityWork Sum; float Idle = 9, Settle = 0, HeldT = 0; int32 Left = 0; bool bHush = false;
	FCityOdd Odd;
	bool Is(ECityThing K) const { return Kind == K; }
};
struct FCityShopItem { TFunction<FString()> Name, Note, Price; TFunction<bool()> Can, Shown; TFunction<void()> Buy; int32 Column = 0; };

enum class ECityHold : uint8 { None, NoOrder, Waiting, LastBite, Corner, NoFuel, Lockdown, Reverse, Crane };
enum class ECitySkiff : uint8 { Away, Coming, Loading, Leaving };

UCLASS()
class AWCCity : public AActor
{
	GENERATED_BODY()
public:
	AWCCity();
	void Setup(AWCField* InField, AWCMobs* InMobs, AWCFx* InFx, const TArray<FCityBlock>& InBlocks, int32 Caliber);
	void Advance(float Dt); void Enter(const TArray<FCityBlock>& InBlocks, const FVector2D& P);      // a new district
	const FCityChassis& Body() const { return kChassis[Ship::Tier]; }
	static constexpr float ShoeY = 440, ShoeHalf = 200, Reach = 420, FuelLeg = 50000,  FeedReach = 650;

	// ---- driving
	FCityDrive Drive; TArray<FCityStake> Route; bool bGo = false, bBiteOk = false, bBack = false, bGarageOpen = false, bHand = false; float Gas = 0, Wheel = 0, Swing = 0; ECityHold Hold = ECityHold::NoOrder; double Fuel = 2 * FuelLeg, FuelMax = 3 * FuelLeg;
	const FCityFrame& Frame() const { return Drive.F; }
	bool AddStake(const FCityStake& S); void DropStake(); void ToggleGo(); bool Moving() const { return FMath::Abs(Drive.V) > 5; } float LaneHigh() const;
	void Preview(const FCityStake* Extra, FCityPreview& Out) const;
	FVector2D Tail() const { return Route.Num() ? Route.Last().P : Drive.F.P; }
	double Range() const { return Fuel; } static double TankAt(int32 Lv) { static constexpr double Add[] = {50000, 75000, 100000, 100000, 125000}; double n = 3 * FuelLeg; for (int32 i = 0; i < FMath::Min(Lv, 5); ++i) n += Add[i]; return n; } /* six kilometres when everything is fitted */ float BackSpeed() const { return (bRear ? 250 : 130) * (Rare(6) ? 1.5f : 1.f); }
	int32 Beacons() const { int32 n = 0; for (int32 i = Drive.Leg; i < Route.Num(); ++i) n += !Route[i].bAuto; return n; }
	// ---- the corners, and the guns that hang under the rim and look down
	struct FDown { FVector2D P; float Yaw = 0, Aim = 0, Tilt = 0, Cool = 0, Think = 0; int32 Mag = 0, Target = -1, Kills = 0; USceneComponent* Yoke = nullptr; USceneComponent* Gun = nullptr; }; TArray<FDown> Downs; bool bCorner = false; int32 Manned = -1;
	static bool Tub(const FVector2D& P, FVector2D* At = nullptr, float* Yaw = nullptr) { const FVector2D C((P.X < 0 ? -1 : 1) * (Ship::HalfL - 41), (P.Y < 0 ? -1 : 1) * (Ship::HalfW - 41)); if (FVector2D::Distance(P, C) > 230) return false; if (At) *At = C; if (Yaw) *Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(FMath::Sign(P.Y), FMath::Sign(P.X)))); return true; }
	bool OpenEdge(const FVector2D& Q) const; bool Fenced(const FVector2D& From, const FVector2D& To) const; bool Post(const FVector2D& Q, float Up) const; 
	// Boarding ladders: one astern, one amidships on each side. They hang folded under the rim until the player wants one.
	struct FLadder { FVector2D P, Dir; float T = 0, Hold = 0, Half = 62, Out = 64, In = 52, Base = 0, Slide[2] = {137, 275}; bool bUp = false; USceneComponent* Root = nullptr; USceneComponent* Mid = nullptr; USceneComponent* Low = nullptr; USceneComponent* Bar[2] = {}; FVector Foot(float Z) const { return FVector(P + Dir * Out, Z); } FVector Top(float Z) const { return FVector(P - Dir * In, Z); } }; TArray<FLadder> Ladders; void HangLadders(); void Ladder(float Dt); bool LadderWay(const FCityBlock& B) const;      // bUp: this one goes from the deck to the gallery, Base above it
	FCityTower Tower; void HangTower(); static FVector2D TowerFoot() { return FVector2D(Ship::HouseX - 262, 106); } int32 BeaconMax() const { return Tower.bOn ? 8 : 4; }
	struct FHoist { FVector2D P, Hub = FVector2D::ZeroVector; float Yaw = 0; int32 Cell = -1, Gun = -1; }; TArray<FHoist> Hoists; void Hoist(float Dt); void HangHoists();  float HoistS = 0; TArray<UStaticMeshComponent*> HoistBits; UInstancedStaticMeshComponent* Buckets = nullptr;
	float Lift(const FCityThing& T) const { return (T.Is(ECityThing::Heavy) || T.Is(ECityThing::Gun)) && OnTub(T.P) ? TubTop : 0.f; }
	static constexpr float TubTop = 116, TubR = 164, TubGun = 92; bool OnTub(const FVector2D& P, float R = 105) const { FVector2D At; return bCorner && Tub(P, &At) && FVector2D::Distance(P, At) < R; } int32 FeedCell(const FCityThing& T) const;      // the corner platforms: how high, how wide, and how far from the middle a turret may stand

	// ---- marked rounds: wrong stamp, faintly warm. Each one read at the bench gives a bearing from where the ship stood
	int32 Marks = 0; double NextMark = 3000; struct FBearing { FVector2D From; float Yaw; }; TArray<FBearing> Bearings; bool bCrossed = false; static FVector2D Source(); void ReadMark();
	bool bRear = false, bDetour = false, bTaste = false, bFreight = false; FCityOrders Orders; bool SendSkiff(); void Reward(ECityOrder O); void Sound(const TCHAR* N); TArray<FCityStake> WayTo(const FCityStake& S) const;
	float Thick = 0; bool bInBank = false;

	// ---- stock
	FCityLot Tray{InPlace, 0.}, Bins{InPlace, 0.}, Seen{InPlace, 0.}; bool Known[wc::kRounds] = {}; double Sorted = 0, Sold = 0, Overboard = 0; double InTray() const { double n = 0; for (double v : Tray) n += v; return n; }
	double CrawlT[2] = {}; bool bMouth = false; double TrayMax() const { return bMouth ? 4800 : 3000; } bool Mouthful(double Y, double Slack) const { return FMath::Abs(FMath::Abs(Y) - ShoeY) < ShoeHalf + Slack || (bMouth && FMath::Abs(Y) < ShoeHalf + Slack); } double SortRate() const; bool bShoesUp = false, bHandSort = false; float Intake = 0;
	double Money = 150, Xp = 0, MoneyFlash = -10, XpFlash = -10; int32 Kills = 0; int32 Reserve = 400; double Keep[wc::kRounds] = {}; double Stocked(wc::Round R) const { double n = Bins[int(R)]; for (auto& T : Things) if (T.Is(ECityThing::Silo) && T.R == R) n += T.N; return n; } double Spend(wc::Round R, double N) { double g = FMath::Min(N, Bins[int(R)]); Bins[int(R)] -= g; for (auto& T : Things) if (g < N && T.Is(ECityThing::Silo) && T.R == R) { const double q = FMath::Min(N - g, T.N); T.N -= q; g += q; } return g; }
	double Surplus(double* Worth = nullptr) const; static double Price(wc::Round R); static constexpr double SiloMax = 12000; bool bBulk = false; uint32 Rares = 0; bool Rare(int32 k) const { return Rares >> k & 1; } void Fit(int32 k) { if (!Rare(k) && k == 3) { FuelMax += 200000; Fuel += 200000; } if (!Rare(k) && k >= 12) { ++Spare[int(ECityThing::SecondHand) + k - 12]; ++Version; } Rares |= 1u << k; }      // fitted to this ship, out of the towns: gearing, economy, teeth, tank, motor, till
	double Pays(wc::Round R) const { return (Rare(5) ? 1.2 : 1) * Price(R) * (bBulk ? 1.15 : 1) * (1 + .1 * Perk(ECityThing::Kiosk)); } void Silos(float Dt); void BigPad(); double ForSale() const { double n = 0; for (auto& T : Things) if (T.Is(ECityThing::Silo) && T.bSell) n += T.N; return n; }
	bool CallSkiff(); ECitySkiff Skiff = ECitySkiff::Away; float SkiffT = 0; bool bStanding = true; double SkiffPay = 0, SkiffN = 0;

	// ---- the line
	FCityLine Line; void Stock(int32 r, double n); bool Tip(const FVector2D& At, wc::Round R, float N, int32 V = 0); bool Wrong(const FVector2D& At, wc::Round R, int32 V = 0) const; int32 EdgeRoom(wc::Round R, int32 V = 0) const; float PickerRest() const { return .5f / (1 + Level[6]); }

	// ---- the crane, and what it needs from the ship
	friend struct FCityCrane; friend struct FCityDrone; FCityCrane Crane; FCityDrone Drone; void Drop(int32 i); void Forget(); void Pit(const FVector2D& P, float Yaw); TArray<FVector> Holes; TArray<USceneComponent*> HoleParts; void Hole(const FVector& H); void Settle(const FVector2D& P, float Yaw); void SetWall(int32 i, const FCityBlock& B); int32 AddWall(const FCityBlock& B) { return Blocks.Add(B); } UPROPERTY() TObjectPtr<AWCRigs> Rigs; void Struck(const FVector& From, const FVector& To, float D); void GiveBearing(); TFunction<void(const FVector&)> OnShell; float Ground(const FVector2D& P) const; AWCMobs* Mob() const { return Mobs; } void FxPlay(const TCHAR* N, const FVector& At, float V); void FxDust(const FVector& At, float S); static constexpr float SmithR = 900;

	// ---- the deck
	UPROPERTY() TArray<FCityThing> Things; int32 Spare[int(ECityThing::Count)] = {}, SpareGun[wc::kRounds] = {}; int32 Triggers[int(ECityTrigger::Count)] = {}, Oddities[int(ECityOddity::Count)] = {};
	bool CanPut(ECityThing K, const FVector2D& P, float Yaw, int32 Skip = -1, FString* Why = nullptr) const;
	int32 Put(ECityThing K, const FVector2D& P, float Yaw, wc::Round R = wc::Round::Count); void Move(int32 i, const FVector2D& P, float Yaw); void Pack(int32 i);
	void MakeParts(FCityThing& T, USceneComponent* Parent, bool bGhost); static void DropParts(FCityThing& T);
	FCityBlock Foot(const FCityThing& T, float Grow = 0) const { FVector2D H = kCityThings[int(T.Kind)].Half; return {T.P, H + FVector2D(Grow, Grow), T.Yaw, kCityThings[int(T.Kind)].High}; }
	int32 HopperFor(int32 Gun) const; int32 DryGuns() const; void Fit(int32 Gun, bool bOddity); const TCHAR* TriggerName(ECityTrigger T) const; const TCHAR* OddityName(ECityOddity T) const;
	int32 HeavyThing() const { if (Things.IsValidIndex(Manned) && Things[Manned].Is(ECityThing::Heavy)) return Manned; for (int32 i = 0; i < Things.Num(); ++i) if (Things[i].Is(ECityThing::Heavy)) return i; return -1; }
	FVector2D BinAt(int32 k) const { return FVector2D(Ship::DepotX - 195, -180 + 90 * k); } static wc::Round BinRound(int32 k); static wc::Round PickRound(int32 k) { return k > 4 ? wc::Round::R40mm : BinRound(k); }
	bool ClearShot(const FVector& From, const FVector& To, int32 Skip, int32 SkipWall = -1) const; float HouseHP = 1000; float HouseMax() const { return (1000.f + 500 * Level[3]) * (Rare(8) ? 1.4f : 1.f); } void HurtHouse(float D); void HurtPanel(int32 i, float D); float PanelMax() const { return 260.f * (1 + .6f * Level[3]) * (Rare(8) ? 1.4f : 1.f); }
	// ---- the manufactory. CityWorks.cpp
	TArray<FCityBuilt> Rack; double Pressed = 0; bool Paired(const FVector2D& P) const; bool StandsOn(const FCityThing& T, const FVector2D& Plot) const; FVector2D SnapPlot(ECityThing K, const FVector2D& P) const; static bool PressPort(const FCityThing& T, const FVector2D& P); wc::Round Pressing(const FCityThing& T) const; bool Press(FCityThing& T, wc::Round R, double N); static FCityBuilt Built(const FCityThing& T); double BuildCost(const FCityThing& T) const; void Choose(FCityThing& T, int32 What); bool StartBuild(FCityThing& T, FString* Why = nullptr); bool TakeBuilt(FCityThing& T); void Dress(int32 i, const FCityBuilt& B); void PartsOfWorks(FCityThing& T, USceneComponent* N, bool bGhost); void Shopfloor(float Dt);
	// ---- salvage and the hand press. CitySalvage.cpp
	FCitySalvage Salv; void Shelve(wc::Round R, double N, int32 V); void PutBack(wc::Round R, double N, int32 V); void Prefer(FCityThing& T, int32 V, bool bOnly); static double FineMax(const FCityThing& T); static constexpr double Port = 114; static FString LoadName(const FCityThing& T); bool OpenCrate(); bool CutPanel(); int32 DieSeats() const; int32 DiesIn() const; float PressTime() const; bool PressLot(FCityThing& T, FString* Why = nullptr); bool FitDie(FCityThing& T, FString* Why = nullptr); void Jigs(float Dt); int32 PortOf(const FCityThing& T) const; static FVector JigHead(float Down); int32 FireFine(const FCityThing& T, int32 V, const FVector& From, const FVector& To, const FVector& Dir, float Dm, float Range, FVector& End); static float FineOnRig(wc::Round R, int32 V);
	// ---- guns the player builds. CityForge.cpp
	int32 Frames = 0, Loose[FCityMake::Socks][6] = {}; FCityThing* MadeGun(int32 Id); void IssueFrame(); bool CanMake(int32 Sock, int32 k, FString* Why = nullptr) const; void MakeCost(const FCityMake& Was, const FCityMake& Want, double& S, double& D) const; bool Refit(FCityThing& T, const FCityMake& Want, FString* Why = nullptr); void Rebuild(FCityThing& T, const FCityMake* Show = nullptr); bool MakeReady(FCityThing& T, float Dt); void MakeShot(FCityThing& T, float& Dm, int32& Pierce, float& Noisy); int32 MakePick(const FCityThing& T, const FVector& Eye, float Range, TFunctionRef<bool(const FVector&)> Clear) const;
	// ---- what came from the middle. CityCore.cpp
	void PartsOfCore(FCityThing& T, USceneComponent* N, bool bGhost); void Hearts(float Dt); void NextCradle(FCityThing& T); FString CoreSay(const FCityThing& T) const; static const TCHAR* CradleName(int32 v); bool bCore = false; float CoreLoad = 0; int32 Deepest = 0;
	// ---- eighteen guns with a job each. CityOdd.cpp
	void PartsOfOdd(FCityThing& T, USceneComponent* N, bool bGhost); void Tend18(FCityThing& T, int32 i, float Dt, float Far); void OddShot(FCityThing& T, const FVector& From, const FVector& To, float Dm, int32 Pierce, float Extra, float Loud, float Wide = 2.4f); void Launch(const FCityThing& T, const FVector& From, const FVector& To, int32 K, float Dm, float R, float Dur, float Arc); void Shells(float Dt); void Rope(FCityThing& T, int32 n, const FVector& A, const FVector& B, float R); void Bend(FCityThing& T, int32 n, const FVector& A, const FVector& A1, const FVector& B1, const FVector& B, float R); TArray<FCityShell> Air; FString OddSay(const FCityThing& T) const; void OddUse(FCityThing& T); static int32 OddCap(const FCityThing& T); void FeedOdd(FCityThing& T, float Dt); bool OddWants(const FCityThing& T, wc::Round R) const { return CityOddOf(T.Kind) >= 0 && OddCap(T) > 0 && T.R == R && T.N < OddCap(T); }
	// ---- upstairs, and the train on the stern. Guns up there are a list of their own: nothing on deck can bump into them
	FCityUpstairs Attic; FCityTrain Train; UPROPERTY() TArray<FCityThing> Upper; void HangGallery(int32 k); int32 PutUp(wc::Round R, int32 Seat); void PackUp(int32 i); void Stow(FCityThing& T); void Fit(FCityThing& T, bool bOddity); void Dress(FCityThing& T, const FCityBuilt& B); void Tend(FCityThing& T, int32 i, float Dt, float Far, const TArray<FVector2D>& Smith);
	int32 Version = 0; float Lock = 0; float Heat = 0; void Noise(float N) { Heat = FMath::Min(100.f, Heat + N * (Rare(11) ? .67f : 1.f) * (1 - Heat / 130)); }

	// ---- upgrades
	int32 Level[8] = {};                     // sorter, shoes and drive, guns, armour, hand weapon, tank, picker heads, crane bucket
	FCityPaint Paint; bool bPaintAsk = false; int32 PanelAsk = 0; /* 1 the truck, 2 the wardrobe */ void Repaint();      // the owner's colors. Repaint after every change
	TArray<FCityShopItem> Shop; bool Buy(int32 i); void BuildShop(); void GiveFuel(double N) { Fuel = FMath::Min(FuelMax, Fuel + N); }
	uint8 Found = 0;                         // salvaged parts brought home at least once
	TFunction<void(const FString&, const FString&)> Announce; TFunction<void(const FString&)> Toast; TFunction<void(int32)> OnCrush; static constexpr float Crushable = 300; int32 Caliber = 1; double Time = 0; int64 ShotsFired = 0;
	FVector LinkAt(int32 i) const { return LinkT.IsValidIndex(i) ? Frame().Out(LinkT[i].GetLocation()) : FVector::ZeroVector; }
	void BeginWorks(); void AddDown(double X, double Y); void Splice(); int32 Pieces(const TCHAR* Name) const; void Works(float Dt); bool RoomToGrow() const; float WorksT = -1; bool bWide = false; struct FPlot { FVector2D P; UStaticMeshComponent* Part = nullptr; }; TArray<FPlot> Plots; int32 PlotKey = -1; void ShowPlots(); bool Bolted(const FVector2D& P) const { for (auto& Q : Plots) if (FVector2D::Distance(Q.P, P) < 1) return true; return false; } float Perk(ECityThing K) const { float b = 0; for (auto& T : Things) if (T.Is(K)) b = FMath::Max(b, Bolted(T.P) ? 1.5f : 1.f); return b; } TFunction<void()> OnSplice;      // the refit, and how far along it is
	TArray<FCityBlock> Fixed;                // parts of the ship itself that stand on deck: intakes. Local
	int32 Wall(int32 i, const FCityBlock& B) { if (!Blocks.IsValidIndex(i)) return Blocks.Add(B); Blocks[i] = B; return i; }      // a new one if i is none of ours. Tell the visitors yourself
	const TArray<FCityBlock>& Walls() const { return Blocks; } FCityBlock HullBlock(const FCityFrame& F, float Grow = 0) const { return {F.P, FVector2D(Body().HalfL + Grow, Body().HalfW + Grow), F.Yaw, Body().DeckZ}; }
	void Toss(wc::Round R, const FVector& LocalFrom, const FVector& LocalTo, float Sec, float Arc); FVector SkiffAt() const;
	UPROPERTY() TObjectPtr<USceneComponent> RampPart;
private:
	bool Plan(const FVector2D& A, float Yaw0, const FVector2D& B, TArray<FVector2D>& Out) const; bool Swept(const FVector2D& A, float Yaw0, const FVector2D& B) const; UPROPERTY() TObjectPtr<USceneComponent> RailPart; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> BackLamps;
	mutable FVector2D WayFrom = FVector2D(1e9, 0), WayGoal = FVector2D(1e9, 0); mutable TArray<FVector2D> WayLast;
	void Roll(float Dt); void Scoop(float Dt); void ClearLane(float Dt); void Flatten(const FCityBlock& Hull); void Sort(float Dt); void Feed(float Dt); void Chutes(); UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> ChuteSet; void Guns(float Dt); void Under(float Dt); void Fire(FCityThing& T, const FVector& To, bool bFoe = false); void FlySkiff(float Dt); void Draw(float Dt); void Tracks(); void Heaps();
	UPROPERTY() TObjectPtr<AWCField> Field; UPROPERTY() TObjectPtr<AWCMobs> Mobs; UPROPERTY() TObjectPtr<AWCFx> Fx; TArray<FCityBlock> Blocks; FRandomStream Rng;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Shoes; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> LinkSet; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> BigSet; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> SmallSet; TArray<FTransform> LinkT, BigT, SmallT; TArray<FVector> TrunkLine[3]; double Tread[2] = {}; FCityFrame TreadF; bool bTread = false; UPROPERTY() TObjectPtr<USceneComponent> SkiffRoot; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Fans; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> SkiffLoad;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> RoundSets; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> BinSets; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> TrayMix; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> FeedSet; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> FeedGlass;
	FWCInstPool RoundPool[13]; struct FFlight { wc::Round R; FVector A, B; float T, Dur, Arc; int32 Slot = -1; }; TArray<FFlight> Flights;
	UPROPERTY() TObjectPtr<USceneComponent> WorksRoot; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Lifters; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Slabs; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> LifterFans; float SparkIn = 0;
	TArray<int32> TrunkRide[3], TrunkR[3]; float BeltT = 0, ShoeUp = 0, TossAcc = 0, HeapIn = 0, SettleIn = 0, LaneIn = 0; int32 BinShown[8] = {}, FeedKey = -1; double Acc = 0; float Rumble = 0;
};
