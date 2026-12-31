#include "City/CityCrawler.h"
#include "City/CityTruck.h"
#include "City/CityLand.h"
#include "City/CityRigs.h"
#include "City/CityMobs.h"
#include "Game/WCFx.h"
#include "WrongCaliber.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
using namespace wc;

const FCityThingDef kCityThings[int(ECityThing::Count)] = {{TEXT("Turret"), {42, 42}, 190}, {TEXT("Ammo hopper"), {98, 98}, 130}, {TEXT("Armour panel"), {17, 150}, 145}, {TEXT("Water-cooled gun"), {62, 62}, 120},
	{TEXT("Receiving depot"), {250, 250}, 260}, {TEXT("Control house"), {200, 160}, 300}, {TEXT("Gun bench"), {45, 110}, 190}, {TEXT("Courier pad"), {330, 220}, 0}, {TEXT("Sale skip"), {72, 62}, 84}, {TEXT("Loading dock"), {150, 60}, 108}, {TEXT("Silo"), {126, 126}, 560}, {TEXT("Newsagent's"), {130, 180}, 285}, {TEXT("Gunsmith's"), {150, 200}, 285}, {TEXT("Signal cabin"), {150, 150}, 285}, {TEXT("Chemist's"), {150, 200}, 285}, {TEXT("Welder's"), {150, 200}, 285}, {TEXT("Pawnbroker's"), {150, 200}, 285}, {TEXT("Wrecked car"), {210, 90}, 140}, {TEXT("Wrecked bus"), {550, 140}, 260}, {TEXT("Four-barrel station"), {190, 190}, 430}, {TEXT("Twin forty station"), {190, 190}, 430}, {TEXT("Press hall"), {440, 200}, 520}, {TEXT("Assembly shop"), {190, 190}, 445}, {TEXT("Hand press"), {63, 68}, 120}, {TEXT("Return bin"), {56, 56}, 60}, {TEXT("Drop hopper"), {110, 110}, 126}, {TEXT("Drone cradle"), {134, 118}, 120},
	{TEXT("Sidestep"), {120, 200}, 252}, {TEXT("Overboard"), {120, 110}, 367}, {TEXT("Bookends"), {120, 200}, 238}, {TEXT("Parallax"), {120, 110}, 342}, {TEXT("Keel"), {192, 100}, 335}, {TEXT("High Window"), {120, 100}, 280}, {TEXT("Bookmark"), {190, 190}, 440}, {TEXT("Fling"), {190, 190}, 440}, {TEXT("Plumb Line"), {190, 190}, 440},
	{TEXT("Small Change"), {190, 190}, 440}, {TEXT("Bale Out"), {190, 190}, 440}, {TEXT("Confetti"), {190, 190}, 440}, {TEXT("Chalk Light"), {120, 105}, 300}, {TEXT("Slow Lane"), {120, 140}, 215}, {TEXT("Roll Call"), {120, 90}, 410}, {TEXT("Second Hand"), {190, 190}, 440}, {TEXT("Low Tide"), {190, 190}, 440}, {TEXT("Negative"), {190, 190}, 440}, {TEXT("Power cradle"), {416, 178}, 550}, {TEXT("Belt"), {48, 44}, 50}, {TEXT("Caliber picker"), {50, 50}, 130}, {TEXT("Edge belt"), {48, 44}, 50}};
static const TCHAR* Txt(ECityTrigger T) { static const TCHAR* N[] = {TEXT("Direct trigger"), TEXT("Line-up trigger"), TEXT("Two-beat trigger")}; return N[int(T)]; }
static const TCHAR* Txt(ECityOddity T) { static const TCHAR* N[] = {TEXT("Plain muzzle"), TEXT("Arc coil"), TEXT("Long glass")}; return N[int(T)]; }
// Centreline of the starboard intake tread, from the art. Port is its mirror.
static const FVector3f kIntake[] = {{1200.f, 440.f, 184.f}, {1183.33f, 439.38f, 192.25f}, {1166.67f, 437.58f, 200.5f}, {1150.f, 434.71f, 208.75f}, {1133.33f, 430.89f, 217.f}, {1116.67f, 426.21f, 225.25f}, {1100.f, 420.78f, 233.5f}, {1083.33f, 414.71f, 241.75f}, {1066.67f, 408.11f, 250.f}, {1050.f, 401.08f, 258.25f}, {1033.33f, 393.73f, 266.5f}, {1016.67f, 386.17f, 274.75f}, {1000.f, 378.5f, 283.f}, {983.33f, 370.83f, 291.25f}, {966.67f, 363.27f, 299.5f}, {950.f, 355.92f, 307.75f}, {933.33f, 348.89f, 316.f}, {916.67f, 342.29f, 324.25f}, {900.f, 336.22f, 332.5f}, {883.33f, 330.79f, 340.75f}, {866.67f, 326.11f, 349.f}, {850.f, 322.29f, 357.25f}, {833.33f, 319.42f, 365.5f}, {816.67f, 317.62f, 373.75f}, {800.f, 317.f, 382.f}, {780.f, 317.f, 392.f}, {760.f, 317.f, 404.f}, {740.f, 317.f, 422.f}, {640.f, 317.f, 512.f}, {620.f, 317.f, 526.f}, {600.f, 317.f, 534.f}, {580.f, 317.f, 538.f}, {560.f, 317.f, 540.f}, {375.f, 317.f, 540.f}, {361.28f, 316.33f, 540.f}, {347.69f, 314.31f, 540.f}, {334.36f, 310.97f, 540.f}, {321.42f, 306.34f, 540.f}, {309.f, 300.47f, 540.f}, {297.22f, 293.41f, 540.f}, {286.18f, 285.22f, 540.f}, {276.01f, 275.99f, 540.f}, {266.78f, 265.82f, 540.f}, {258.59f, 254.78f, 540.f}, {251.53f, 243.f, 540.f}, {245.66f, 230.58f, 540.f}, {241.03f, 217.64f, 540.f}, {237.69f, 204.31f, 540.f}, {235.67f, 190.72f, 540.f}, {235.f, 177.f, 540.f}, {235.f, 160.f, 540.f}, {234.59f, 151.67f, 540.f}, {233.37f, 143.42f, 540.f}, {231.34f, 135.33f, 540.f}, {228.53f, 127.47f, 540.f}, {224.96f, 119.93f, 540.f}, {220.67f, 112.78f, 540.f}, {215.71f, 106.08f, 540.f}, {210.1f, 99.9f, 540.f}, {203.92f, 94.29f, 540.f}, {197.22f, 89.33f, 540.f}, {190.07f, 85.04f, 540.f}, {182.53f, 81.47f, 540.f}, {174.67f, 78.66f, 540.f}, {166.58f, 76.63f, 540.f}, {158.33f, 75.41f, 540.f}, {150.f, 75.f, 540.f}, {78.f, 75.f, 543.f}};
static const GunDef GQuad{Round::R50, 480, 11, 110, 5, 9800}, GTwin{Round::R40mm, 48, 1.7, 210, 14, 10500}; constexpr float BigEye = 344, BigLow = -8, BigHigh = 65;
static const GunDef& DefOf(const FCityThing& T) { return T.Is(ECityThing::Quad) ? GQuad : T.Is(ECityThing::Twin) ? GTwin : kTurretDefs[int(T.R)]; }
static float Norm(float A) { return FRotator::NormalizeAxis(A); }
static FString Cash(double V) { return TEXT("$") + FText::AsNumber(FMath::CeilToInt64(V)).ToString(); }
static const FTransform GNo(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector);

// ---------------------------------------------------------------- driving
bool FCityDrive::Step(const TArray<FCityStake>& Route, float Cap, float Dt)
{
	const FCityChassis& B = kChassis[Ship::Tier]; if (!Route.IsValidIndex(Leg)) { V = FMath::Max(0.f, V - 200 * Dt); return false; }
	const FCityStake& S = Route[Leg]; const FVector2D To = S.P - F.P, Fwd = CityTurn(FVector2D(1, 0), F.Yaw); const double D = To.Size(); const bool bLast = Leg == Route.Num() - 1;
	if (!bFacing && (D < 90 || (D < 700 && (To | Fwd) < 0))) { if (bLast) bFacing = true; else { ++Leg; return true; } }
	if (bFacing) { V = 0; const float E = Norm(S.Yaw - F.Yaw), T = B.Turn * Dt; F.Yaw += FMath::Clamp(E, -T, T); if (FMath::Abs(E) <= T) { bFacing = false; ++Leg; } return true; }
	const float E = Norm(float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))) - F.Yaw);
	if (FMath::Abs(E) > 28) { V = 0; const float T = B.Turn * Dt; F.Yaw += FMath::Clamp(E, -T, T); return true; }
	const float Want = bLast ? FMath::Min(Cap, float(D) * .7f + 30) : Cap; V = V < Want ? FMath::Min(Want, V + 70 * Dt) : FMath::Max(Want, V - 160 * Dt); const float M = V * Dt;
	F.Yaw += FMath::Clamp(E * .004f, -B.Sweep, B.Sweep) * M; F.P += CityTurn(FVector2D(1, 0), F.Yaw) * M; Gone += M; return true;
}

AWCCity::AWCCity() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Rng.Initialize(7); }
wc::Round AWCCity::BinRound(int32 k) { static const Round R[] = {Round::R556, Round::R9mm, Round::Slug, Round::R762, Round::R50}; return R[k]; }
double AWCCity::Price(Round R) { static const double P[] = {.045, .035, .06, .13, .42, .55, 25, .012}; return P[int(R)]; }
double AWCCity::SortRate() const { return (Rare(4) ? 1.33 : 1) * (bMouth ? 105 : 70) * FMath::Pow(1.55, double(Level[0])) + (bHandSort ? 160 : 0); }
const TCHAR* AWCCity::TriggerName(ECityTrigger T) const { return Txt(T); }
const TCHAR* AWCCity::OddityName(ECityOddity T) const { return Txt(T); }

// ---------------------------------------------------------------- what the railing stops
bool AWCCity::OpenEdge(const FVector2D& Q) const { return Q.X < 0 && FMath::Abs(Q.Y) < 306; }
bool AWCCity::Fenced(const FVector2D& From, const FVector2D& To) const
{
	// The way over the side is by a ladder or the pad. Nobody is stopped from coming back in.
	const double Hx = Ship::HalfL - 34, Hy = Ship::HalfW - 40; const FVector2D A = From.GetAbs(), B = To.GetAbs(); if (A.X > Ship::HalfL + 2 || A.Y > Ship::HalfW + 2) return false;
	if (B.Y > Hy && B.Y > A.Y + 1e-4) return true; if (B.X > Hx && !OpenEdge(To)) return B.X > A.X + 1e-4 || OpenEdge(From); return false;
}
bool AWCCity::Post(const FVector2D& Q, float Up) const
{
	// Corner tubs, and the guard round the hatch.
	if (FVector2D At; bCorner && Up < 214 && Tub(Q, &At)) if (const double d = FVector2D::Distance(Q, At); d < 196)
	{
		// From the deck it is a drum. From on top only the shield is in the way, and the drop beside it.
		if (Up < 75) { if (d < 184) return true; } else if (d > 112) { float Yw = 0; Tub(Q, nullptr, &Yw); const FVector2D V = Q - At; if (FMath::Abs(Norm(float(FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X))) - Yw)) < 94 || FMath::Abs(Q.X) > Ship::HalfL - 34 || FMath::Abs(Q.Y) > Ship::HalfW - 40) return true; }
	}
	for (auto& h : Hoists) if (Up < 200 && FVector2D::Distance(Q, h.P) < 62) return true; if (Attic.Post(Q, Up)) return true;
	const FVector2D D = Q - FVector2D(Ship::HatchX, 0); return Up < 108 && D.X > -98 && D.X < 86 && FMath::Abs(D.Y) < 92 && (FMath::Abs(D.Y) > 44 || D.X < -44);
}
void AWCCity::HangLadders()
{
	const float DZ = Body().DeckZ; for (int32 k = 0; k < Ladders.Num(); ++k) { FLadder& A = Ladders[k]; if (A.bUp) continue; A.Dir = k ? FVector2D(0, k == 1 ? -1 : 1) : FVector2D(-1, 0); A.P = k ? FVector2D(0, A.Dir.Y * Ship::HalfW) : FVector2D(-Ship::HalfL, Ship::StairY); A.Root->SetRelativeLocationAndRotation(FVector(A.P, DZ), FRotator(0, float(FMath::RadiansToDegrees(FMath::Atan2(A.Dir.Y, A.Dir.X))), 0)); A.Hold = 0; A.T = .001f; } Ladder(1);
}
void AWCCity::HangTower()
{
	// The same idea as the ones over the side, folded up under the gallery instead of under the rim.
	FLadder A; A.bUp = true; A.Base = FCityTower::Walk; A.Half = 50; A.Out = 48; A.In = 61; A.Slide[0] = 97; A.Slide[1] = 194; A.Dir = FVector2D(-1, 0); A.P = FVector2D(Ship::HouseX - 214, 106); A.T = .001f; auto* N = NewObject<USceneComponent>(this); N->SetMobility(EComponentMobility::Movable); N->SetupAttachment(RootComponent); N->SetRelativeLocation(FVector(A.P, Body().DeckZ)); N->RegisterComponent(); AddInstanceComponent(N); A.Root = N;
	WCA::AddMesh(this, N, TEXT("BT_Ladder_Top"), FTransform::Identity); A.Mid = WCA::AddMesh(this, N, TEXT("BT_Ladder_Mid"), FTransform::Identity); A.Low = WCA::AddMesh(this, N, TEXT("BT_Ladder_Low"), FTransform::Identity); for (auto& B : A.Bar) B = WCA::AddBox(this, N, FVector::ZeroVector, FRotator::ZeroRotator, FVector(A.Half * 2, 5, 5), TEXT("M_Hazard"), true, false); Ladders.Add(A);
}
void AWCCity::HangGallery(int32 k)
{
	const double s = FCityUpstairs::Side(k); FLadder A; A.bUp = true; A.Base = FCityUpstairs::Walk; A.Half = 50; A.Out = 62; A.In = 58; A.Slide[0] = 102; A.Slide[1] = 204; A.Dir = FVector2D(0, -s); A.P = FCityUpstairs::On(k, 0, -18); A.T = .001f; auto* N = NewObject<USceneComponent>(this); N->SetMobility(EComponentMobility::Movable); N->SetupAttachment(RootComponent); N->SetRelativeLocationAndRotation(FVector(A.P, Body().DeckZ), FRotator(0, 90 * s, 0)); N->RegisterComponent(); AddInstanceComponent(N); A.Root = N;
	WCA::AddMesh(this, N, TEXT("UP_Ladder_Top"), FTransform::Identity); A.Mid = WCA::AddMesh(this, N, TEXT("UP_Ladder_Mid"), FTransform::Identity); A.Low = WCA::AddMesh(this, N, TEXT("UP_Ladder_Low"), FTransform::Identity); for (auto& B : A.Bar) B = WCA::AddBox(this, N, FVector::ZeroVector, FRotator::ZeroRotator, FVector(A.Half * 2, 5, 5), TEXT("M_Hazard"), true, false); Ladders.Add(A);
}
bool AWCCity::LadderWay(const FCityBlock& B) const { for (auto& A : Ladders) if (A.bUp ? CityOverlap(B, {FVector2D(A.Foot(0)), A.Dir.X != 0 ? FVector2D(36, 40) : FVector2D(40, 36), 0}) : CityOverlap(B, {A.P - A.Dir * 50, FVector2D(A.Dir.X != 0 ? 50 : 40, A.Dir.X != 0 ? 40 : 50), 0})) return true; return false; }
void AWCCity::Ladder(float Dt)
{
	for (FLadder& A : Ladders)
	{
		const bool bWant = A.Hold > 0; A.Hold -= Dt; const float To = bWant ? 1 : 0; if (A.T == To) continue; if (A.T == 0 || A.T == 1) Fx->Play(TEXT("Purchase_Clunk"), 4, Frame().Out(FVector(A.P, Body().DeckZ)), .35f, .1f, 1600);
		A.T = FMath::FInterpConstantTo(A.T, To, Dt, bWant ? 2.4f : 1.3f); const float e = FMath::SmoothStep(0.f, 1.f, A.T); A.Mid->SetRelativeLocation(FVector(0, 0, -A.Slide[0] * e)); A.Low->SetRelativeLocation(FVector(0, 0, -A.Slide[1] * e));
		// The bars across the gap swing up like a level crossing.
		for (int32 b = 0; b < 2; ++b) { const float a = 84 * e, c = FMath::Cos(FMath::DegreesToRadians(a)), s = FMath::Sin(FMath::DegreesToRadians(a)); A.Bar[b]->SetRelativeLocationAndRotation(FVector((A.bUp ? 12 : -10) - 6 * b, -A.Half + A.Half * c, A.Base + 58 + 46 * b + A.Half * s), FRotator(a, 90, 0)); }
	}
}
void AWCCity::Setup(AWCField* InField, AWCMobs* InMobs, AWCFx* InFx, const TArray<FCityBlock>& InBlocks, int32 Cal)
{
	Attic = FCityUpstairs(); Attic.Setup(this); Train = FCityTrain(); Upper.Reset(); Line.bOwn = false; Ship::Fit(0); FCityOrders::DockX = -740; FCityOrders::BoardX = -930; Field = InField; Mobs = InMobs; Fx = InFx; Blocks = InBlocks; Caliber = Cal; HouseHP = HouseMax(); Known[0] = Known[1] = Known[2] = Known[7] = true;
	auto Node = [&](USceneComponent* P, const FVector& At) { USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocation(At); C->RegisterComponent(); return C; };
	auto Mesh = [&](const TCHAR* N, USceneComponent* P, const FVector& At, float Yaw = 0) { return WCA::AddMesh(this, P, N, FTransform(FRotator(0, Yaw, 0), At)); };
	auto Box = [&](USceneComponent* P, const FVector& At, const FRotator& R, const FVector& S, const TCHAR* M) { return WCA::AddBox(this, P, At, R, S, M, true, false); };
	const float DZ = Body().DeckZ; const FRotator R0 = FRotator::ZeroRotator;
	for (auto* N : {TEXT("BW_Hull"), TEXT("BW_PadArm")}) if (WCA::Mesh(N)) Mesh(N, RootComponent, FVector::ZeroVector);
	if (!WCA::Mesh(TEXT("BW_Hull"))) { Box(RootComponent, FVector(0, 0, 400), R0, FVector(2400, 1600, 40), TEXT("M_Metal")); Box(RootComponent, FVector(300, 0, 235), R0, FVector(1790, 610, 290), TEXT("M_Metal")); Box(RootComponent, FVector(-900, 0, 82), R0, FVector(600, 600, 20), TEXT("M_Metal")); for (float S : {-1.f, 1.f}) Box(RootComponent, FVector(-900, S * 312, 236), R0, FVector(600, 24, 290), TEXT("M_Metal")); }
	Ship::RampRun = 260; if (WCA::Mesh(TEXT("BW_Rails_1"))) RailPart = Mesh(TEXT("BW_Rails_1"), RootComponent, FVector::ZeroVector);
	Ladders.Reset(); for (int32 k = 0; k < 3; ++k)
	{
		FLadder A; A.Half = k ? 62 : 80; A.Root = Node(RootComponent, FVector::ZeroVector); Mesh(TEXT("BW_Ladder_Top"), A.Root, FVector::ZeroVector); A.Mid = Mesh(TEXT("BW_Ladder_Mid"), A.Root, FVector::ZeroVector); A.Low = Mesh(TEXT("BW_Ladder_Low"), A.Root, FVector::ZeroVector); for (int32 b = 0; b < 2; ++b) A.Bar[b] = Box(A.Root, FVector::ZeroVector, R0, FVector(A.Half * 2, 5, 5), TEXT("M_Hazard")); Ladders.Add(A);
	}
	HangLadders();
	const bool bNewIntake = WCA::Mesh(TEXT("BW_Intake_R")) != nullptr;
	// Four bogies. The links and wheels are instances that really go round.
	for (float X : {-Ship::BogieX, Ship::BogieX}) for (float Y : {-Ship::BogieY, Ship::BogieY}) if (WCA::Mesh(TEXT("BW_Bogie"))) WCA::AddMesh(this, RootComponent, TEXT("BW_Bogie"), FTransform(FVector(X, Y, 0))); else Box(RootComponent, FVector(X, Y, 150), R0, FVector(420, 60, 120), TEXT("M_Metal"));
	auto Set = [&](const TCHAR* N, TArray<FTransform>& T, int32 Num) { auto* M = WCA::Mesh(N); if (!M) M = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); auto* C = WCA::AddInstanced(this, RootComponent, M); T.Init(FTransform::Identity, Num); C->AddInstances(T, false, false, false); return C; };
	LinkSet = Set(TEXT("BW_Link"), LinkT, 4 * Ship::Links); BigSet = Set(TEXT("BW_BigWheel"), BigT, 8); SmallSet = Set(TEXT("BW_SmallWheel"), SmallT, 8);
	for (float S : {-1.f, 1.f})
	{
		auto* Pin = Node(RootComponent, FVector(Ship::HalfL, S * ShoeY, 160)); Shoes.Add(Pin);
		if (WCA::Mesh(TEXT("City_Shoe"))) Mesh(TEXT("City_Shoe"), Pin, FVector::ZeroVector); else Box(Pin, FVector(210, 0, -80), FRotator(-20, 0, 0), FVector(420, 400, 60), TEXT("M_Hazard"));
		if (bNewIntake) for (auto* N : {TEXT("BW_Intake_R"), TEXT("BW_Intake_L"), TEXT("BW_Intake_R_Surface"), TEXT("BW_Intake_L_Surface")}) { if (S > 0 && WCA::Mesh(N)) Mesh(N, RootComponent, FVector::ZeroVector); }
		else if (WCA::Mesh(TEXT("City_Trunk"))) { Mesh(TEXT("City_Trunk"), RootComponent, FVector(Ship::HalfL, S * ShoeY, 160)); Mesh(TEXT("City_Trunk_Surface"), RootComponent, FVector(Ship::HalfL, S * ShoeY, 160)); }
		else Box(RootComponent, FVector(950, S * ShoeY, 335), FRotator(-36.5f, 0, 0), FVector(620, 150, 30), TEXT("M_Metal"));
	}
	if (WCA::Mesh(TEXT("BW_Ramp_1"))) RampPart = Mesh(TEXT("BW_Ramp_1"), RootComponent, FVector(-1200, 0, Ship::BayZ)); else { auto* H = Node(RootComponent, FVector(-1200, 0, Ship::BayZ)); Box(H, FVector(-138, 0, -5), R0, FVector(276, 580, 10), TEXT("M_Hazard")); RampPart = H; }
	for (int32 r = 0; r < 8; ++r) { auto* C = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(Round(r))), false, false); C->SetCullDistances(5000, 6000); RoundSets.Add(C); RoundPool[r].Comp = C; }
	// Salvage rides on the belts as single pieces, treated rounds under a little flag.
	static const TCHAR* const Bits[] = {TEXT("SV_Angle"), TEXT("SV_Spool"), TEXT("SV_PacketFlag"), TEXT("SV_PacketFlag"), TEXT("SV_PacketFlag")}, *const Faces[] = {nullptr, nullptr, nullptr, TEXT("SV_DieHead"), TEXT("SV_HandJig")}; for (int32 k = 0; k < 5; ++k) { auto* Me = WCA::Mesh(Bits[k]); auto* C = WCA::AddInstanced(this, RootComponent, Me ? Me : WCA::Mesh(k ? TEXT("WK_Drum") : TEXT("WK_Receiver")), false, false); C->SetCullDistances(5000, 6000); if (Me && Faces[k]) if (auto* Src = WCA::Mesh(Faces[k])) C->SetMaterial(0, Src->GetMaterial(0)); RoundPool[8 + k].Comp = C; } Salv = FCitySalvage();
	auto Lamp = [&](const FVector& At, float Cd, const FLinearColor& C) { auto* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetRelativeLocation(At); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(C); L->SetAttenuationRadius(900); L->SetCastShadows(false); L->RegisterComponent(); AddInstanceComponent(L); };
	Lamp(FVector(290, 0, DZ + 230), 30, FLinearColor(1, .7f, .38f)); Lamp(FVector(-1040, 420, DZ + 190), 22, FLinearColor(1, .7f, .38f)); Lamp(FVector(-900, 0, 330), 34, FLinearColor(1, .62f, .3f)); for (float X : {-Ship::BogieX, Ship::BogieX}) for (float Y : {-880.f, 880.f}) Lamp(FVector(X, Y, 330), 16, FLinearColor(1, .72f, .42f)); Lamp(FVector(-430, 0, DZ + 290), 26, FLinearColor(1, .8f, .55f));
	FeedSet = WCA::AddInstanced(this, RootComponent, WCA::Mesh(TEXT("BW_Feed"))); FeedGlass = WCA::AddInstanced(this, RootComponent, WCA::Mesh(TEXT("BW_Feed_Window")), false, false); for (auto& B : {FeedSet, FeedGlass}) B->SetHasPerInstancePrevTransforms(false); Line.Setup(this);
	Put(ECityThing::House, FVector2D(Ship::HouseX, 0), 0); Put(ECityThing::Depot, FVector2D(Ship::DepotX, 0), 0); Put(ECityThing::Bench, FVector2D(-230, -395), 90); Put(ECityThing::Pad, FVector2D(Ship::PadX, 0), 90); Put(ECityThing::Skip, FVector2D(-650, 90), 0); Put(ECityThing::Dock, FVector2D(FCityOrders::DockX, FCityOrders::DockY), -90); Orders.Setup(this, BinRound(Cal));
	// Where the road comes aboard. Rounds ride along this line; people walk round it.
	for (int32 s = 0; s < 2; ++s)
	{
		const float S = s ? 1 : -1; for (auto& P : kIntake) TrunkLine[s].Add(FVector(P.X, P.Y * S, P.Z + 3));
		static const FVector2D Bend[] = {{750, 317}, {375, 317}, {300, 294}, {250, 240}, {235, 165}, {205, 94}, {150, 75}};
		for (int32 i = 1; i < 7; ++i) { const FVector2D A(Bend[i - 1].X, Bend[i - 1].Y * S), B(Bend[i].X, Bend[i].Y * S), D = B - A; Fixed.Add({(A + B) / 2, FVector2D(D.Size() / 2 + 8, 50), float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))), 140}); }
	}

	// Bins fill with the real thing; the tray shows what the road is made of.
	for (int32 k = 0; k < 5; ++k)
	{
		auto* C = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(BinRound(k))), false, false); C->SetHasPerInstancePrevTransforms(false); C->SetCullDistances(4000, 5000); TArray<FTransform> H; H.Init(GNo, 220); C->AddInstances(H, false, false, false); BinSets.Add(C);
		auto* L = NewObject<UTextRenderComponent>(this); L->SetupAttachment(RootComponent); L->SetRelativeLocationAndRotation(FVector(BinAt(k).X - 49, BinAt(k).Y, DZ + 76), FRotator(0, 180, 0)); L->SetText(FText::FromString(WCA::RoundName(BinRound(k)).ToString().ToUpper())); L->SetWorldSize(BinRound(k) == Round::Slug ? 11 : 15);
		L->SetHorizontalAlignment(EHTA_Center); L->SetVerticalAlignment(EVRTA_TextCenter); L->SetTextRenderColor(FColor(235, 225, 200)); L->RegisterComponent(); AddInstanceComponent(L);
	}
	TrayMix = WCA::AddInstanced(this, RootComponent, WCA::Mesh(TEXT("Pile_L0")), false, false); { TArray<FTransform> H; H.Init(GNo, 26); TrayMix->AddInstances(H, false, false, false); }

	// The courier: an unmanned freight drone with two bulk bins.
	Drone.Begin(this); SkiffRoot = Node(RootComponent, FVector::ZeroVector);
	if (WCA::Mesh(TEXT("Courier_Skiff"))) { Mesh(TEXT("Courier_Skiff"), SkiffRoot, FVector::ZeroVector); Mesh(TEXT("Courier_Skiff_Lens"), SkiffRoot, FVector::ZeroVector); }
	else { Box(SkiffRoot, FVector(0, 0, 60), R0, FVector(420, 180, 50), TEXT("M_Metal")); for (float X : {-220.f, 220.f}) for (float Y : {-130.f, 130.f}) Box(SkiffRoot, FVector(X, Y, 90), R0, FVector(140, 140, 30), TEXT("M_Hazard")); }
	for (const FVector& At : {FVector(220, 100, 112), FVector(220, -100, 112), FVector(-220, 100, 112), FVector(-220, -100, 112)}) if (WCA::Mesh(TEXT("Courier_Fan"))) Fans.Add(Mesh(TEXT("Courier_Fan"), SkiffRoot, At));
	for (float X : {-69.f, 69.f}) { if (WCA::Mesh(TEXT("Courier_Bin"))) Mesh(TEXT("Courier_Bin"), SkiffRoot, FVector(X, 0, 38)); auto* L = WCA::AddMesh(this, SkiffRoot, TEXT("Pile_L0"), FTransform(FQuat::Identity, FVector(X, 0, 74), FVector(.95f))); SkiffLoad.Add(L); }
	SkiffRoot->SetVisibility(false, true);
	Spare[int(ECityThing::Jig)] = Spare[int(ECityThing::Returns)] = 1; Spare[int(ECityThing::Panel)] = 6; Spare[int(ECityThing::Hopper)] = 1; Spare[int(ECityThing::Belt)] = 14; Spare[int(ECityThing::Picker)] = 1; SpareGun[Cal] = 2; Bins[Cal] = 300; for (int32 r = 0; r < 3; ++r) Tray[r] = 420; Tray[int(Round::Junk)] = 60; Oddities[0] = Triggers[0] = 99; for (int32& b : BinShown) b = 0; BuildShop(); Draw(0);
}

bool AWCCity::AddStake(const FCityStake& S) { if (Beacons() >= BeaconMax()) return false; const TArray<FCityStake> W = WayTo(S); if (Drive.Leg >= Route.Num()) { Route.Reset(); Drive.Leg = 0; Drive.bFacing = false; } Route.Append(W); return true; }
void AWCCity::DropStake() { if (Route.Num() > Drive.Leg) { Route.Pop(); while (Route.Num() > Drive.Leg && Route.Last().bAuto) Route.Pop(); if (Drive.Leg >= Route.Num()) Drive.bFacing = false; } }
void AWCCity::ToggleGo()
{
	if (Hold == ECityHold::LastBite && (bGo || bHand)) { bBiteOk = true; Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); return; }
	bGo = !bGo; Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}

void AWCCity::Preview(const FCityStake* Extra, FCityPreview& Out) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_Preview);
	Out = FCityPreview(); FCityDrive D = Drive; TArray<FCityStake> R = Route; if (D.Leg >= R.Num()) { R.Reset(); D.Leg = 0; D.bFacing = false; } if (Extra) R.Append(WayTo(*Extra)); if (R.IsEmpty()) return;
	const double From = D.Gone; TSet<int32> Been; FCityFrame Last = D.F; Out.Line.Add(D.F);
	for (int32 i = 0; i < (Tower.bOn ? 24000 : 9000) && D.Step(R, Body().Speed, .2f); ++i)
	{
		if (i % 2 == 0) { const FCityBlock Hull = HullBlock(D.F, 10); for (auto& B : Blocks) if (B.High > Crushable && CityOverlap(Hull, B)) { Out.Blocked = Out.Line.Num(); break; } }
		if (Out.Blocked >= 0) { Out.Line.Add(D.F); break; }
		if (!bCore && Out.DryAt < 0 && D.Gone - From > Fuel) Out.DryAt = Out.Line.Num();
		if (FVector2D::Distance(D.F.P, Last.P) < 95 && FMath::Abs(Norm(D.F.Yaw - Last.Yaw)) < 4) continue;
		Last = D.F; Out.Line.Add(D.F); if (Out.DryAt >= 0) continue;
		for (float y = -590; y <= 590; y += 100)
		{
			if (!Mouthful(y, 0)) continue; const FVector P = D.F.Out(FVector(Ship::HalfL + 380, y, 0)); const int32 x = AWCField::IX(P.X), c = AWCField::IY(P.Y); if (!Field->In(x, c)) continue; bool bWas = false; Been.Add(c * AWCField::NX + x, &bWas); if (bWas) continue;
			const float h = Field->Raw(x, c); Out.Rounds += h; Out.Heavy += FMath::Max(0.f, h - 110) * .6; Out.Deepest = FMath::Max(Out.Deepest, h);
		}
	}
	Out.Length = D.Gone - From; Out.bDry = Out.DryAt >= 0;
}

void AWCCity::Roll(float Dt)
{
	if (Lock > 0 || WorksT >= 0 || Tower.Busy() || Attic.Busy()) { Hold = ECityHold::Lockdown; Drive.V = 0; return; }
	if (Crane.Out()) { Hold = ECityHold::Crane; Drive.V = 0; return; } if (Hold == ECityHold::Crane) Hold = ECityHold::Waiting;
	if (bBack)
	{
		// Back out the way it came. A wall it is already touching never stops it leaving.
		if (Hold != ECityHold::Reverse) { Hold = ECityHold::Reverse; Drive.V = 0; bGo = false; Drive.bFacing = false; } Drive.V = FMath::Max(-BackSpeed(), Drive.V - 110 * Dt); FCityFrame To = Drive.F; To.P += CityTurn(FVector2D(1, 0), To.Yaw) * Drive.V * Dt;
		Flatten(HullBlock(To)); for (auto& B : Blocks) if (CityOverlap(HullBlock(To), B) && !CityOverlap(HullBlock(Drive.F), B)) { Drive.V = 0; return; } if (!CityLand::Open(To.P, 5000)) { Drive.V = 0; return; } Drive.F = To; Noise(Dt * 1.5f); return;
	}
	if (Hold == ECityHold::Reverse) Drive.V = 0;
	if (!bHand && !Route.IsValidIndex(Drive.Leg)) { Hold = ECityHold::NoOrder; Drive.V = 0; bGo = false; return; }
	if (!bHand && !bGo) { Hold = ECityHold::Waiting; Drive.V = FMath::Max(0.f, Drive.V - 260 * Dt); return; }
	if (Fuel <= 0 && !(bHand && Gas < 0)) { if (Hold != ECityHold::NoFuel && Announce) Announce(TEXT("OUT OF FUEL"), TEXT("Bring a drum home, or have one delivered  [Tab]")); Hold = ECityHold::NoFuel; Drive.V = 0; return; }

	// How much standing ammunition is left between the nose and daylight?
	Thick = 0; float First = -1, End = 0;
	for (float X = 1290; X < 6200; X += 100)
	{
		float h = 0; for (float Y : {-650.f - Ship::Sy, -300.f, 0.f, 300.f, 650.f + Ship::Sy}) { const FVector P = Drive.F.Out(FVector(X + Ship::Sx, Y, 0)); h = FMath::Max(h, Field->HeightAt(P.X, P.Y)); }
		if (h > AWCField::Tall) { if (First < 0) First = X; End = X; } else if (First >= 0 && X - End > 320) break;
	}
	if (First >= 0 && First < 1950) Thick = End - 1290 + 100;
	const bool bAtIt = !bHand || Gas > 0;      // turning on the spot beside a heap is not eating through a bank
	if (Thick > 900 && bAtIt) bInBank = true;
	if (Thick <= 0) { if (bInBank && Announce) Announce(TEXT("THROUGH"), TEXT("Whatever was waiting on the other side has stopped waiting")); bInBank = false; bBiteOk = false; }
	if (bInBank && Thick <= 650 && !bBiteOk && bAtIt)
	{
		if (Hold != ECityHold::LastBite) { if (Announce) Announce(TEXT("LAST BITE"), TEXT("One more scoop opens the street. Set your guns, then press F.")); Fx->PlayUI(TEXT("Unlock_Chime"), .4f); }
		Hold = ECityHold::LastBite; Drive.V = 0; return;
	}
	// The scoops can only swallow so much a second, so deep ground is slow ground.
	double Deep = 0; int32 n = 0; for (float X = 1450; X < 1700; X += 80) for (float Y = -750 - Ship::Sy; Y <= 750 + Ship::Sy; Y += 100) { const FVector P = Drive.F.Out(FVector(X + Ship::Sx, Y, 0)); Deep += Field->HeightAt(P.X, P.Y); ++n; } Deep /= n;
	const double Bite = (Rare(2) ? 1.35 : 1) * (bMouth ? 2300 : 1600) * (1 + .3 * Level[1]); const float Cap = FMath::Clamp(float(Bite / FMath::Max(1., Deep * .16)), 16.f, Body().Speed * (1 + .15f * Level[1]) * (Rare(0) ? 1.2f : 1.f));
	// Learned taste: linger while the tray cannot keep up, hurry where there is nothing to eat. Hands are always a little quicker.
	const bool bBare = Deep < 7; const float Drive1 = bHand ? 1.1f * (bBare ? 1.35f : 1) : !bTaste ? 1 : InTray() > TrayMax() * .85 ? .55f : bBare ? 1.35f : 1;
	if (bHand)
	{
		// By hand: two levers and a great deal of weight. It turns on the spot, slowly, and leans on what it touches without losing the plan.
		FCityDrive D = Drive; const float Want = Gas > 0 ? Cap * Drive1 : Gas < 0 ? -BackSpeed() : 0.f; D.V = D.V < Want ? FMath::Min(Want, D.V + (D.V < 0 ? 200 : 70) * Dt) : FMath::Max(Want, D.V - (Want < 0 && D.V <= 0 ? 110 : 160) * Dt); Swing = FMath::FInterpTo(Swing, Wheel, Dt, 2.2f); if (Wheel == 0 && FMath::Abs(Swing) < .02f) Swing = 0;
		D.F.Yaw += Swing * Body().Turn * (Rare(6) ? 1.5f : 1.f) * Dt; D.F.P += CityTurn(FVector2D(1, 0), D.F.Yaw) * D.V * Dt; D.Gone += FMath::Max(0.f, D.V) * Dt; Drive.bFacing = D.bFacing = FMath::Abs(Swing) > .05f; bool bHit = !CityLand::Open(D.F.P, 5000);
		Flatten(HullBlock(D.F)); for (auto& B : Blocks) if (CityOverlap(HullBlock(D.F), B) && !CityOverlap(HullBlock(Drive.F), B)) bHit = true;
		if (bHit) { if (FMath::Abs(Drive.V) > 60) Fx->Play(TEXT("Wall_Hit"), 3, Drive.F.Out(FVector(Ship::HalfL, 0, 200)), .9f, .1f, 9000); if (Hold != ECityHold::Corner && Toast) Toast(TEXT("Up against something. Back off, or turn away from it.")); Hold = ECityHold::Corner; Drive.V = 0; Swing = 0; return; }
		Fuel = FMath::Max(0., Fuel - (D.Gone - Drive.Gone) * (bCore ? 0 : Rare(1) ? .75 : 1)); Drive = D; if (Gas != 0 || Swing != 0 || Hold != ECityHold::Corner) Hold = ECityHold::None; if (Moving() || Drive.bFacing) Noise(Dt * 2.3f); return;
	}
	FCityDrive D = Drive; D.Step(Route, Cap * Drive1, Dt); const FCityBlock Hull = HullBlock(D.F, 6);
	Flatten(Hull); for (int32 k = 0; k < 2; ++k) if (Rigs && Rigs->R[k].Lives() && CityOverlap(Hull, Rigs->R[k].Box()))
	{
		// Somebody is parked in the way. They have an engine; wait for them to use it.
		if (Hold != ECityHold::Waiting && Toast) Toast(k ? TEXT("They are parked in the road. Give them a moment.") : TEXT("The guild is parked there. Plan a way round  [Q]")); Hold = ECityHold::Waiting; Drive.V = 0; return;
	}
	/* the wall of a rig that moves is a step behind it, and the rig itself was asked above */ for (int32 i = 0; i < Blocks.Num(); ++i) if (const FCityBlock& B = Blocks[i]; !(Rigs && ((Rigs->R[0].Lives() && Rigs->R[0].Wall == i) || (Rigs->R[1].Lives() && Rigs->R[1].Wall == i))) && CityOverlap(Hull, B)) { UE_LOG(LogWC, Display, TEXT("corner blocked by %d at %.0f %.0f half %.0f %.0f high %.0f, rig walls %d %d"), i, B.C.X, B.C.Y, B.Half.X, B.Half.Y, B.High, Rigs ? Rigs->R[0].Wall : -1, Rigs ? Rigs->R[1].Wall : -1); if (Announce) Announce(TEXT("CORNER BLOCKED"), TEXT("That building was here first. Hold V to back out, then plan again.")); Hold = ECityHold::Corner; Drive.V = 0; bGo = false; Route.SetNum(Drive.Leg); return; }
	Fuel = FMath::Max(0., Fuel - (D.Gone - Drive.Gone) * (bCore ? 0 : Rare(1) ? .75 : 1)); Drive = D; Hold = ECityHold::None; Noise(Dt * 2.3f);
}

void AWCCity::Enter(const TArray<FCityBlock>& InBlocks, const FVector2D& P)
{
	Train.Snap(); for (auto* H : HoleParts) if (H) H->DestroyComponent(); HoleParts.Reset(); Holes.Reset(); Blocks = InBlocks; const double Gone = Drive.Gone; Drive = FCityDrive(); Drive.Gone = Gone; Drive.F.P = P; Drive.F.Yaw = 0; Route.Reset(); bGo = bInBank = bBiteOk = bBack = bTread = false; Thick = Swing = 0; Hold = ECityHold::NoOrder; WayFrom = WayGoal = FVector2D(1e9, 0); WayLast.Reset();
	SetActorLocationAndRotation(FVector(P, GetActorLocation().Z), FRotator::ZeroRotator);
}

// Cars and buses are not buildings.
void AWCCity::Flatten(const FCityBlock& Hull)
{
	for (int32 i = 0; i < Blocks.Num(); ++i) if (FCityBlock& B = Blocks[i]; B.High <= Crushable && B.High > 0 && CityOverlap(Hull, B)) { Fx->Dust(FVector(B.C, 80), 260); Fx->Play(TEXT("Wall_Hit"), 3, FVector(B.C, 80), 1.f, .1f, 9000); B.High = 0; B.C = FVector2D(-1e6, -1e6); if (OnCrush) OnCrush(i); Crane.Crushed(i); }
}

void AWCCity::Scoop(float Dt)
{
	// The two shoes take what they pass over. Everything else in front of the hull is shoved to the sides.
	Intake = FMath::FInterpTo(Intake, 0, Dt, 3); bShoesUp = InTray() > TrayMax() * .97; const FCityFrame& F = Drive.F; const bool bRoll = FMath::Abs(Drive.V) > 2; ClearLane(Dt); if (!bRoll && !Drive.bFacing && Time > 1) return;
	const FVector2D C(F.Out(FVector(150, 0, 0))); const int32 R = Ship::Tier > 1 ? 33 : Ship::bBig ? 25 : 20, cx = AWCField::IX(C.X), cy = AWCField::IY(C.Y); bool bAny = false; double Room = FMath::Max(0., TrayMax() - InTray());
	for (int32 y = cy - R; y <= cy + R; ++y) for (int32 x = cx - R; x <= cx + R; ++x)
	{
		if (!Field->In(x, y)) continue; const float h = Field->Raw(x, y); if (h < 3) continue;
		const FVector L = F.In(FVector(AWCField::Mid(x, y), 0)); const float ay = FMath::Abs(float(L.Y)), Side = L.Y >= 0 ? 1 : -1; if (L.X > 1640 + Ship::Sx || L.X < -1230 - Ship::Sx || ay > 835 + Ship::Sy) continue;
		const bool bShoe = L.X > 1240 + Ship::Sx && Mouthful(L.Y, 20); if (!bShoe && L.X > 1420 + Ship::Sx) continue;
		if (bShoe && !bShoesUp && Room > 1)
		{
			FCityLot Lot{InPlace, 0.}; const float Want = bInBank ? h : FMath::Min(h, FMath::Max(4.f, h * Dt * 9)); const double Got = Field->Take(x, y, FMath::Min(Want, float(Room)), &Lot);
			for (int32 r = 0; r < kRounds; ++r) Tray[r] += Lot[r]; Room -= Got; Intake += float(Got) * 3; bAny = true; if (Room > 1) continue;
		}
		// Shoved aside: it piles up along the flanks and stays there. In a deep bank the overflow goes further back and higher.
		const float Left = Field->Raw(x, y); if (Left < 3) continue; const bool bDeep = bInBank && L.X > 1240 + Ship::Sx; const double G = Field->Take(x, y, Left, nullptr); if (bDeep) Overboard += G; bAny = true;
		int32 tx = 0, ty = 0; float Low = 1e9f;                       // into the lowest gap of a few, so it makes a bank and not a row of spires
		for (int32 k = 0; k < (bDeep ? 7 : Ship::Tier > 1 ? 4 : 2) || (k < 16 && Low > 330); ++k)
		{
			// Never a wall that looms over the walk: once the near bank is waist high to the deck, it is thrown further out.
			const bool bFar = k >= (bDeep ? 7 : 4); const FVector To = F.Out(bFar ? FVector(L.X - Rng.FRandRange(-100.f, 700.f), Side * (Ship::Sy + Rng.FRandRange(1150.f, 2900.f)), 0) : bDeep ? FVector(L.X - Rng.FRandRange(200.f, 1500.f), Side * (Ship::Sy + Rng.FRandRange(930.f, 1750.f)), 0) : FVector(L.X + Rng.FRandRange(-80.f, 80.f), Side * (Ship::Sy + (bMouth ? 230 : 0) + Rng.FRandRange(870.f, Ship::Tier > 1 ? 1300.f : 1010.f)), 0));
			const int32 qx = AWCField::IX(To.X), qy = AWCField::IY(To.Y); if (const float q = Field->Raw(qx, qy); q < Low) { Low = q; tx = qx; ty = qy; }
		}
		if (Low < 620) Field->Pour(tx, ty, float(G));
	}
	if (bAny && (SettleIn -= Dt) <= 0) { SettleIn = .15f; Field->Settle(cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4); }
	if (bAny && bRoll) { Noise(Dt * .8f); if (Rng.FRand() < Dt * 9) { const FVector P = F.Out(FVector(1600 + Ship::Sx, Rng.FRandRange(-750.f, 750.f), 40)); Fx->Dust(P, 90); Fx->Play(TEXT("Rounds_Pour"), 4, P, .5f, .22f, 5000); } }
}

// The way into the garage. Whatever the hull pushed out there is pushed on, clear of the ramp.
static float LaneCap(double X) { return 12 + FMath::Max(0.f, float(-X) - 1750 - Ship::Sx) * .34f; }
float AWCCity::LaneHigh() const { float h = 0; for (float X = -1700; X <= -1260; X += 100) for (float Y = -200; Y <= 200; Y += 100) { const FVector P = Drive.F.Out(FVector(X - Ship::Sx, Y, 0)); h = FMath::Max(h, Field->HeightAt(P.X, P.Y)); } return h; }
void AWCCity::ClearLane(float Dt)
{
	if (Moving() && !bGarageOpen) return; const FCityFrame& F = Drive.F; const FVector2D C(F.Out(FVector(-1750 - Ship::Sx, 100, 0))); const int32 R = 9, cx = AWCField::IX(C.X), cy = AWCField::IY(C.Y); bool bAny = false;
	for (int32 y = cy - R; y <= cy + R; ++y) for (int32 x = cx - R; x <= cx + R; ++x)
	{
		if (!Field->In(x, y)) continue; const FVector L = F.In(FVector(AWCField::Mid(x, y), 0)); if (L.Y < -320 || L.Y > 560 || L.X > -1180 - Ship::Sx || L.X < -2350 - Ship::Sx) continue; const float Over = Field->Raw(x, y) - LaneCap(L.X); if (Over < 4) continue;
		int32 tx = 0, ty = 0; float Low = 1e9f; for (int32 k = 0; k < 7; ++k) { const FVector To = F.Out(FVector(Rng.FRandRange(-2200.f, -1250.f) - Ship::Sx, k & 1 ? Rng.FRandRange(720.f, 1400.f) : -Rng.FRandRange(480.f, 1200.f), 0)); const int32 qx = AWCField::IX(To.X), qy = AWCField::IY(To.Y); if (Field->In(qx, qy) && Field->Raw(qx, qy) < Low) { Low = Field->Raw(qx, qy); tx = qx; ty = qy; } }
		if (Low < 620) { Field->Pour(tx, ty, float(Field->Take(x, y, FMath::Min(Over, Over * Dt * 7 + 2), nullptr))); bAny = true; }
	}
	if (bAny && (LaneIn -= Dt) <= 0) { LaneIn = .15f; Field->Settle(cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3); }
}

void AWCCity::Stock(int32 r, double m)
{
	Sorted += m; Xp += m * kRoundDefs[r].xp * .1; if (Round(r) == Round::Junk) { Money += m * Price(Round::Junk); return; } Bins[r] += m; if (Bins[r] < 60 || Known[r]) return;
	Known[r] = true; Fx->PlayUI(TEXT("Unlock_Chime"), .4f); if (Round(r) == Round::R762) Spare[int(ECityThing::Heavy)] = 1;
	if (Announce) { if (Round(r) == Round::R762) Announce(TEXT("7.62 FOUND"), TEXT("A water-cooled gun came up with it, 1917. Place it on deck  [B]")); else Announce(WCA::RoundName(Round(r)).ToString().ToUpper() + TEXT(" FOUND"), TEXT("Deep rounds. The courier pays well for these.")); }
}
bool AWCCity::Tip(const FVector2D& P, Round R, float N, int32 V)
{
	if (V)
	{
		// Salvage goes in the return bin. Treated rounds go to a gun that asked, or back on the shelf.
		for (auto& T : Things)
		{
			if (T.Is(ECityThing::Pad) || !CityOverlap({P, FVector2D(18, 18), 0}, Foot(T))) continue; if (T.Is(ECityThing::Returns) || T.Is(ECityThing::Skip) || T.Is(ECityThing::Jig)) { Shelve(R, N, V); return true; }
			if ((T.Is(ECityThing::Gun) || CityBig(T.Kind)) && T.R == R && T.Pref == V && T.Fine < FineMax(T)) { T.Fine += N; return true; } return false;
		}
		return false;
	}
	// The end of a belt. Whatever stands there takes what it can use, and the belt waits if it cannot.
	for (auto& T : Things)
	{
		if (T.Is(ECityThing::Pad) || !CityOverlap({P, FVector2D(18, 18), 0}, Foot(T))) continue;
		if (T.Is(ECityThing::Dock)) { if (Orders.Need(R) <= 0) return false; Orders.Give(R, N); Sorted += N; Xp += N * kRoundDefs[int(R)].xp * .1; return true; }
		if (T.Is(ECityThing::Skip)) { Stock(int(R), N); return true; } if (T.Is(ECityThing::Jig)) { if (R != T.R) return false; Stock(int(R), N); return true; } if (T.Is(ECityThing::Returns)) { if (R != Round::Junk) return false; Stock(int(R), N); return true; }
		if (T.Is(ECityThing::Press)) { if (!PressPort(T, P) || !Press(T, R, N)) return false; const FVector2D D = CityTurn(FVector2D(1, 0), T.Yaw); Toss(R, FVector(T.P - D * 495, Body().DeckZ + 50), FVector(T.P - D * 400, Body().DeckZ + 50), .95f, 0); return true; }
		if (T.Is(ECityThing::Silo)) { if (R == Round::Junk || (T.R != R && T.N >= 1) || T.N + N > SiloMax) return false; T.R = R; T.N += N; Sorted += N; Xp += N * kRoundDefs[int(R)].xp * .1; return true; }
		if (T.Is(ECityThing::Hopper)) { if (R == Round::Junk || (T.R != R && T.R != Round::Count && T.N >= 1) || T.N + N > 400) return false; if (T.R != R) { T.R = R; T.N = 0; if (T.Heap) T.Heap->DestroyComponent(); T.Heap = nullptr; if (T.Sign) T.Sign->SetText(FText::FromString(WCA::RoundName(R).ToString().ToUpper())); ++Version; } T.N += N; Sorted += N; Xp += N * kRoundDefs[int(R)].xp * .1; return true; }
		if (OddWants(T, R)) { T.N += N; if (R != Round::Junk) { Sorted += N; Xp += N * kRoundDefs[int(R)].xp * .1; } return true; } if (CityBig(T.Kind) && T.R == R && T.N < DefOf(T).magazine) { T.N += N; Sorted += N; Xp += N * kRoundDefs[int(R)].xp * .1; return true; } if (T.Is(ECityThing::Gun) && !T.bOnly && T.R == R && T.N < kTurretDefs[int(R)].magazine * 2) { T.N += N; return true; } if (T.Is(ECityThing::Heavy) && R == Round::R762 && T.Mag < 300) { T.Mag += int32(N); return true; } return false;
	}
	return false;
}
bool AWCCity::Wrong(const FVector2D& P, Round R, int32 V) const
{
	if (V) { for (auto& T : Things) if (!T.Is(ECityThing::Pad) && CityOverlap({P, FVector2D(18, 18), 0}, Foot(T))) return !((T.Is(ECityThing::Gun) || CityBig(T.Kind)) && T.R == R && T.Pref == V); return false; }
	for (auto& T : Things) if (!T.Is(ECityThing::Pad) && CityOverlap({P, FVector2D(18, 18), 0}, Foot(T))) return T.Is(ECityThing::Jig) ? R != T.R : T.Is(ECityThing::Returns) ? R != Round::Junk : T.Is(ECityThing::Press) ? !PressPort(T, P) : T.Is(ECityThing::Silo) ? R == Round::Junk || (T.R != R && T.N >= 1) || T.N + 20 > SiloMax : T.Is(ECityThing::Hopper) || T.Is(ECityThing::Gun) || CityBig(T.Kind) || CityOddOf(T.Kind) >= 0 ? T.R != R && T.R != Round::Count : T.Is(ECityThing::Heavy) ? R != Round::R762 : false;
	return false;
}
int32 AWCCity::FeedCell(const FCityThing& T) const { if (const int32 e = Line.EdgeNear(T.P); e >= 0) return e; if (Lift(T) > 0) for (auto& h : Hoists) if (FVector2D::Distance(h.Hub, T.P) < 110) return h.Cell; return -1; }
int32 AWCCity::EdgeRoom(Round R, int32 V) const { if (R == Round::Junk) return 0; int32 n = 0; if (V) { for (auto& T : Things) n += T.Is(ECityThing::Gun) && T.R == R && T.Pref == V && T.Fine < FineMax(T) * .7 && FeedCell(T) >= 0; n += Attic.Wants(R, V); return FMath::Min(24, n * 6); } for (auto& T : Things) if (((T.Is(ECityThing::Gun) && T.R == R && !T.bOnly) || (T.Is(ECityThing::Heavy) && R == Round::R762) || OddWants(T, R)) && FeedCell(T) >= 0) ++n; n += Attic.Wants(R); return FMath::Min(Line.bTwin ? 108 : 54, n * 12); }
void AWCCity::Sort(float Dt)
{
	// Belts are served first. With one running, the machine only takes what they leave behind.
	const double Have = InTray() - (Line.Live() && !bHandSort ? 900 : 0); if (Have < .01) return; const double f = FMath::Min(Have, SortRate() * Dt) / InTray(); const float DZ = Body().DeckZ;
	for (int32 r = 0; r < kRounds; ++r)
	{
		const double m = Tray[r] * f; if (m <= 0) continue; Tray[r] -= m; Stock(r, m); if (Round(r) == Round::Junk) { const double q = m * FCitySalvage::Piece / FCityLine::Lot; Salv.Steel += q * FCitySalvage::Angles * FCitySalvage::PieceS; Salv.Drives += q * (1 - FCitySalvage::Angles) * FCitySalvage::PieceD; }
	}
	// A few of them, for show.
	TossAcc += Dt * FMath::Min(26.f, float(SortRate()) / 12);
	while (TossAcc > 1) { TossAcc -= 1; float u = Rng.FRand(); int32 k = 0; for (; k < 4 && (u -= AWCField::Mix(bInBank ? 1 : 0, AWCField::Rich(Frame().P))[int(BinRound(k))]) > 0; ++k) {} if (k == 4 && !Known[4]) k = 0; const FVector2D B = BinAt(k); Toss(BinRound(k), FVector(Ship::DepotX - 70, B.Y * .5f, DZ + 200), FVector(B.X + Rng.FRandRange(-25.f, 25.f), B.Y + Rng.FRandRange(-25.f, 25.f), DZ + 85), .45f, 45); }
	Fx->Play(TEXT("Round_Bin"), 8, Frame().Out(FVector(Ship::DepotX - 170, 0, DZ + 100)), .22f, .09f, 1600);
}

// ---------------------------------------------------------------- the courier
double AWCCity::Surplus(double* Worth) const { double n = 0, w = 0; for (int32 r = 0; r < 7; ++r) { const double s = FMath::Max(0., Bins[r] - Reserve - Keep[r] - Orders.Need(Round(r))); n += s; w += s * Pays(Round(r)); } for (auto& T : Things) if (T.Is(ECityThing::Silo) && T.bSell) { n += T.N; w += T.N * Pays(T.R); } if (Worth) *Worth = w; return n; }
bool AWCCity::CallSkiff() { if (Skiff != ECitySkiff::Away || Surplus() < 200) return false; Skiff = ECitySkiff::Coming; SkiffT = 0; SkiffRoot->SetVisibility(true, true); for (auto& L : SkiffLoad) L->SetVisibility(false); SkiffRoot->SetRelativeLocation(SkiffAt()); return true; }
bool AWCCity::SendSkiff() { if (Skiff != ECitySkiff::Away) return false; bFreight = true; Skiff = ECitySkiff::Coming; SkiffT = 0; SkiffRoot->SetVisibility(true, true); for (auto& L : SkiffLoad) L->SetVisibility(false); SkiffRoot->SetRelativeLocation(SkiffAt()); return true; }
void AWCCity::Sound(const TCHAR* N) { Fx->PlayUI(N, .4f); }
FVector AWCCity::SkiffAt() const
{
	FVector Pad(Ship::PadX, 0, Body().DeckZ + 8); for (auto& T : Things) if (T.Is(ECityThing::Pad)) Pad = FVector(T.P, Body().DeckZ + 8); const FVector High = Pad + FVector(0, 0, 900), Far = Pad + FVector(-5200, -7000, 3800);
	auto Path = [&](float a) { return a < .62f ? FMath::Lerp(Far, High, FMath::InterpEaseOut(0.f, 1.f, a / .62f, 2.f)) : FMath::Lerp(High, Pad, FMath::InterpEaseInOut(0.f, 1.f, (a - .62f) / .38f, 2.f)); };
	return Skiff == ECitySkiff::Coming ? Path(FMath::Min(1.f, SkiffT / 9)) : Skiff == ECitySkiff::Leaving ? Path(1 - FMath::Min(1.f, SkiffT / 8)) : Pad;
}
void AWCCity::FlySkiff(float Dt)
{
	if (Skiff == ECitySkiff::Away) { if (bStanding && !Orders.Busy() && Surplus() > 5000) CallSkiff(); return; }
	SkiffT += Dt; const FVector At = SkiffAt(), Go = (At - SkiffRoot->GetRelativeLocation()) / FMath::Max(Dt, .001f); const bool bDown = Skiff == ECitySkiff::Loading;
	SkiffRoot->SetRelativeLocation(At + (bDown ? FVector::ZeroVector : FVector(0, 0, FMath::Sin(SkiffT * 2.3f) * 6))); const FRotator Lean(bDown ? 0 : FMath::Clamp(float(-Go.Y) * .012f, -14.f, 14.f), 90, bDown ? 0 : FMath::Clamp(float(-Go.X) * .012f, -14.f, 14.f));
	SkiffRoot->SetRelativeRotation(FMath::RInterpTo(SkiffRoot->GetRelativeRotation(), Lean, Dt, 3)); for (int32 i = 0; i < Fans.Num(); ++i) Fans[i]->AddLocalRotation(FRotator(0, (bDown ? 500 : 1900) * Dt * (i & 1 ? 1 : -1), 0));
	if (Skiff == ECitySkiff::Coming && SkiffT > 9) { Skiff = ECitySkiff::Loading; SkiffT = 0; Fx->Dust(Frame().Out(At), 220); SkiffPay = SkiffN = 0; if (bFreight) Orders.Landing(); }
	else if (Skiff == ECitySkiff::Loading && bFreight) { if (SkiffT > 4) { Skiff = ECitySkiff::Leaving; SkiffT = 0; Orders.Touch(); Sound(TEXT("Purchase_Clunk")); } }
	else if (Skiff == ECitySkiff::Loading)
	{
		// Bin after bin goes over the side of the cradle. Whatever fits in seven seconds.
		for (int32 r = 0; r < 7; ++r) { const double s = FMath::Min(FMath::Max(0., Bins[r] - Reserve - Keep[r] - Orders.Need(Round(r))), FMath::Max(300., Bins[r] * .8) * Dt); Bins[r] -= s; SkiffN += s; SkiffPay += s * Pays(Round(r)); }
		for (auto& T : Things) if (T.Is(ECityThing::Silo) && T.bSell) { const double s = FMath::Min(T.N, 2600. * Dt); T.N -= s; SkiffN += s; SkiffPay += s * Pays(T.R); if (T.N < .01) { T.N = 0; T.bSell = false; } }
		for (int32 i = 0; i < SkiffLoad.Num(); ++i) { SkiffLoad[i]->SetVisibility(true); SkiffLoad[i]->SetRelativeLocation(FVector(i ? 69 : -69, 0, 74 + 44 * FMath::Clamp(SkiffT / 3 - i, 0.f, 1.f))); }
		if (Rng.FRand() < Dt * 22) { const int32 k = Rng.RandRange(0, 3); if (Bins[int(BinRound(k))] > Reserve * .5) Toss(BinRound(k), FVector(BinAt(k), Body().DeckZ + 100), At + FVector(Rng.FRandRange(-90.f, 90.f), Rng.FRandRange(-30.f, 30.f), 110), .9f, 190); Fx->Play(TEXT("Rounds_Pour"), 4, Frame().Out(At), .4f, .3f, 3000); }
		if (SkiffT > 7) { Skiff = ECitySkiff::Leaving; SkiffT = 0; Money += SkiffPay; Sold += SkiffN; MoneyFlash = GetWorld()->GetTimeSeconds(); Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); if (Toast) Toast(FString::Printf(TEXT("Courier bought %s rounds for %s"), *FText::AsNumber(int64(SkiffN)).ToString(), *Cash(SkiffPay))); }
	}
	else if (Skiff == ECitySkiff::Leaving && SkiffT > 8) { Skiff = ECitySkiff::Away; SkiffRoot->SetVisibility(false, true); if (bFreight) { bFreight = false; Orders.Gone(); } }
}

// ---------------------------------------------------------------- the deck
bool AWCCity::CanPut(ECityThing K, const FVector2D& P, float Yaw, int32 Skip, FString* Why) const
{
	FCityThing T; T.Kind = K; T.P = P; T.Yaw = Yaw; const FCityBlock B = Foot(T); auto No = [&](const FString& S) { if (Why) *Why = S; return false; };
	if (FVector2D At; bCorner && K == ECityThing::Heavy && Tub(P, &At) && FVector2D::Distance(P, At) < 1) { for (int32 i = 0; i < Things.Num(); ++i) if (i != Skip && CityOverlap(B, Foot(Things[i], -2))) return No(FString::Printf(TEXT("In the way: %s"), kCityThings[int(Things[i].Kind)].Name)); return true; }
	if (FVector2D At; bCorner && K == ECityThing::Gun && Tub(P, &At) && FVector2D::Distance(P, At) <= TubGun + 1) { for (int32 i = 0; i < Things.Num(); ++i) if (i != Skip && CityOverlap(B, Foot(Things[i], -2))) return No(FString::Printf(TEXT("In the way: %s"), kCityThings[int(Things[i].Kind)].Name)); return true; }
	if (FVector2D At; bCorner && K != ECityThing::Pad && Tub(P, &At) && CityOverlap(B, {At, FVector2D(116, 116), 45})) return No(TEXT("The corner platform stands here"));
	if (K == ECityThing::Pad || K == ECityThing::Depot) return No(TEXT("That is welded down"));
	if (CityRim(K) && FMath::Min(Body().HalfL - FMath::Abs(float(P.X)), Body().HalfW - FMath::Abs(float(P.Y))) > B.Half.X + 12) return No(TEXT("This one leans out over the rail. Stand it at the edge")); if ((K == ECityThing::Gun || K == ECityThing::Heavy) && !Ship::OnWalk(P)) return No(TEXT("Guns stand on the outer walk"));
	for (float X : {-1.f, 1.f}) for (float Y : {-1.f, 1.f}) { const FVector2D C = P + CityTurn(FVector2D(B.Half.X * X, B.Half.Y * Y), Yaw); if (FMath::Abs(C.X) > Body().HalfL - 6 || FMath::Abs(C.Y) > Body().HalfW - 6) return No(TEXT("Hangs over the edge")); }
	if (Tower.Any() && K == ECityThing::House) return No(TEXT("There is a tower standing on it")); if (Tower.Any() && kCityThings[int(K)].High > 295 && Tower.Under(B)) return No(TEXT("Too tall to stand under the gallery"));
	if (CityPaired(K) && (!Paired(P) || FMath::Abs(FMath::Sin(FMath::DegreesToRadians(Yaw))) > .01f)) return No(Plots.Num() ? K == ECityThing::Core ? TEXT("The cradle lies lengthways across two plots") : TEXT("The hall stands lengthways across two plots") : TEXT("This one needs two plots, and this ship has none"));
	if (CityPlotted(K) && !CityPaired(K) && !Bolted(P)) return No(Plots.Num() ? TEXT("This one has to be bolted to a plot") : TEXT("This one needs a plot, and this ship has none"));
	if (K == ECityThing::DropBin && (!Crane.bOn || P.X < FCityCrane::X0 || P.X > FCityCrane::X1 || FMath::Abs(P.Y) > 560)) return No(TEXT("The crane cannot reach over here"));
	if (LadderWay(B)) return No(TEXT("Keep the way to the ladder clear")); if (FString S; Attic.Any() && Attic.Blocks(B, B.High, &S)) return No(S);
	if (CityOverlap(B, {FVector2D(Ship::HatchX, 0), FVector2D(80, 80), 0})) return No(TEXT("Keep the garage hatch clear"));
	for (auto& X : Fixed) if (CityOverlap(B, X)) return No(X.High > 400 ? TEXT("A crane leg stands here") : TEXT("The intake belts run here")); for (auto& h : Hoists) if (CityOverlap(B, {h.P, FVector2D(46, 46), h.Yaw})) return No(TEXT("A bucket lift stands here"));
	if (CityOverlap(B, {FVector2D(Ship::DepotX - 295, 0), FVector2D(45, 230), 0})) return No(TEXT("Leave room in front of the bins"));
	for (int32 i = 0; i < FCityLine::Cells; ++i) if (Line.Is(i) && CityOverlap(B, {FCityLine::Mid(i), FVector2D(47, 41), 0})) return No(TEXT("There is a belt there"));
	for (int32 i = 0; i < Things.Num(); ++i) if (i != Skip && CityOverlap(B, Foot(Things[i], -2))) return No(FString::Printf(TEXT("In the way: %s"), kCityThings[int(Things[i].Kind)].Name));
	return true;
}
void AWCCity::DropParts(FCityThing& T)
{
	T.Rig.Destroy(); if (T.Sign) T.Sign->DestroyComponent(); T.Sign = nullptr; if (T.Heap) T.Heap->DestroyComponent(); T.Heap = nullptr; T.HeapN = 0;
	for (int32 i = T.Parts.Num() - 1; i >= 0; --i) if (T.Parts[i]) T.Parts[i]->DestroyComponent(); T.Parts.Reset(); T.Moves.Reset();
}
void AWCCity::MakeParts(FCityThing& T, USceneComponent* Parent, bool bGhost)
{
	USceneComponent* N = NewObject<USceneComponent>(this); N->SetMobility(EComponentMobility::Movable); N->SetupAttachment(Parent); if (!bGhost) N->SetRelativeLocationAndRotation(FVector(T.P, Body().DeckZ + (T.Spot >= 0 ? FCityUpstairs::Seat : 0)), FRotator(0, T.Yaw, 0)); N->RegisterComponent(); T.Parts.Add(N);
	auto Add = [&](const TCHAR* M) { if (!WCA::Mesh(M)) return false; T.Parts.Add(WCA::AddMesh(this, N, M, FTransform::Identity)); return true; };
	auto Box = [&](const FVector& At, const FVector& S, const TCHAR* M = TEXT("M_Metal")) { T.Parts.Add(WCA::AddBox(this, N, At, FRotator::ZeroRotator, S, M, true, false)); };
	switch (T.Kind)
	{
	case ECityThing::Gun: if (!Add(TEXT("BW_Station")) && !Add(TEXT("City_Stand"))) Box(FVector(0, 0, 77), FVector(36, 36, 155)); if (T.Make.On()) { T.Sum = FCityWork(T.Make); T.Rig.BuildOwn(this, N, FTransform(FVector(0, 0, 155)), T.Make); break; } T.Rig.BuildTurret(this, N, FTransform(FVector(0, 0, 155)), Kind(int(Kind::T556) + int(T.R)), FMath::Min(2, Level[2])); T.Rig.Fit(this, T.Barrel); break;
	case ECityThing::Press: case ECityThing::Assembly: PartsOfWorks(T, N, bGhost); break;
	case ECityThing::Core: PartsOfCore(T, N, bGhost); break;
	case ECityThing::Jig: case ECityThing::Returns:
	{
		const bool bJig = T.Is(ECityThing::Jig); if (!Add(bJig ? TEXT("SV_HandJig") : TEXT("SV_ReturnBin"))) { Box(FVector(0, 0, 45), bJig ? FVector(170, 110, 90) : FVector(130, 110, 90)); if (bJig) for (float y : {-40.f, 40.f}) Box(FVector(0, y, 130), FVector(14, 14, 80), TEXT("M_Hazard")); }
		if (bJig) { auto* H = WCA::Mesh(TEXT("SV_DieHead")) ? WCA::AddMesh(this, N, TEXT("SV_DieHead"), FTransform(JigHead(0))) : WCA::AddBox(this, N, JigHead(0), FRotator::ZeroRotator, FVector(50, 60, 24), TEXT("M_Metal"), true, false); T.Parts.Add(H); if (!bGhost) T.Moves.Add(H); if (T.R == Round::Count) T.R = Round(Caliber); } if (bGhost) break;
		T.Sign = NewObject<UTextRenderComponent>(this); T.Sign->SetupAttachment(N); T.Sign->SetRelativeLocationAndRotation(bJig ? FVector(-20.6f, 0, 109) : FVector(0, 59.5, 27), FRotator(0, bJig ? 180 : 90, 0)); T.Sign->SetWorldSize(bJig ? 6 : 10); T.Sign->SetHorizontalAlignment(EHTA_Center); T.Sign->SetVerticalAlignment(EVRTA_TextCenter); T.Sign->SetTextRenderColor(FColor(235, 214, 160)); T.Sign->RegisterComponent(); AddInstanceComponent(T.Sign); break;
	}
	case ECityThing::Sidestep: case ECityThing::Overboard: case ECityThing::Bookends: case ECityThing::Parallax: case ECityThing::Keel: case ECityThing::HighWindow: case ECityThing::Bookmark: case ECityThing::Fling: case ECityThing::PlumbLine: case ECityThing::SmallChange: case ECityThing::BaleOut: case ECityThing::Confetti: case ECityThing::ChalkLight: case ECityThing::SlowLane: case ECityThing::RollCall: case ECityThing::SecondHand: case ECityThing::LowTide: case ECityThing::Negative: PartsOfOdd(T, N, bGhost); break;
	case ECityThing::Cradle: if (!Add(TEXT("DR_Pad"))) Box(FVector(0, 0, 4), FVector(240, 220, 8)); break;
	case ECityThing::DropBin: if (!Add(TEXT("SV_Grab_Hopper"))) Box(FVector(0, 0, 62), FVector(220, 220, 124)); break;
	case ECityThing::Hopper:
		Add(TEXT("AmmoHopper")); if (bGhost) break;
		T.Sign = NewObject<UTextRenderComponent>(this); T.Sign->SetupAttachment(N); T.Sign->SetRelativeLocationAndRotation(FVector(-83, 0, 100), FRotator(0, 180, 0)); T.Sign->SetText(FText::FromString(T.R == Round::Count ? FString(TEXT("EMPTY")) : WCA::RoundName(T.R).ToString().ToUpper())); T.Sign->SetWorldSize(20);
		T.Sign->SetHorizontalAlignment(EHTA_Center); T.Sign->SetVerticalAlignment(EVRTA_TextCenter); T.Sign->SetTextRenderColor(FColor(26, 25, 22)); T.Sign->RegisterComponent(); AddInstanceComponent(T.Sign); break;
	case ECityThing::Panel: if (!Add(TEXT("City_Panel"))) Box(FVector(0, 0, 72), FVector(30, 296, 145)); break;
	case ECityThing::Heavy: T.Rig.BuildEmplacement(this, N, FTransform::Identity, 0); break;
	case ECityThing::Depot: if (Add(TEXT("City_Depot"))) break; Box(FVector(0, 0, 120), FVector(240, 460, 240)); Box(FVector(160, 0, 35), FVector(120, 270, 70)); for (int32 k = 0; k < 5; ++k) Box(FVector(-195, -180 + 90 * k, 17), FVector(86, 86, 34)); break;
	case ECityThing::House: if (!Add(Tower.Down > 0 && !bGhost ? TEXT("BT_Base") : TEXT("City_House"))) Box(FVector(0, 0, 150), FVector(400, 320, 300)); break;
	case ECityThing::Skip:
	{
		if (!Add(TEXT("Courier_Bin"))) Box(FVector(0, 0, 40), FVector(130, 120, 80)); if (bGhost) break; break;
	}
	case ECityThing::Picker: Add(TEXT("BW_Picker")); if (WCA::Mesh(TEXT("BW_Picker_Head"))) T.Parts.Add(WCA::AddMesh(this, N, TEXT("BW_Picker_Head"), FTransform(FVector(0, 0, 101)))); break;
	case ECityThing::Bench: if (!Add(TEXT("City_Bench"))) Box(FVector(0, 0, 47), FVector(90, 220, 95)); break;
	case ECityThing::Silo:
		Add(TEXT("BW2_Silo")); if (bGhost) break; T.Fill = WCA::AddMesh(this, N, TEXT("BW2_Silo_Fill"), FTransform(FRotator::ZeroRotator, FVector(0, 129.6, 226), FVector(1, 1, .01))); T.Parts.Add(T.Fill); T.HeapN = -1;
		for (int32 k = 0; k < 2; ++k)
		{
			auto* S = NewObject<UTextRenderComponent>(this); S->SetupAttachment(N); S->SetRelativeLocationAndRotation(FVector(k ? -128 : 128, 0, 348.4), FRotator(0, k ? 180 : 0, 0)); S->SetWorldSize(26); S->SetHorizontalAlignment(EHTA_Center); S->SetVerticalAlignment(EVRTA_TextCenter); S->SetTextRenderColor(FColor(26, 25, 22)); S->SetText(FText::FromString(TEXT("EMPTY"))); S->RegisterComponent(); AddInstanceComponent(S); (k ? T.Sign2 : T.Sign) = S; T.Parts.Add(S);
		} break;
	case ECityThing::Kiosk: if (!Add(TEXT("FK_Kiosk"))) Box(FVector(0, 0, 142), FVector(260, 360, 285)); Add(TEXT("FK_Kiosk_Lens")); break;
	case ECityThing::Gunsmith: if (!Add(TEXT("FK_Gunsmith"))) Box(FVector(0, 0, 142), FVector(300, 400, 285)); Add(TEXT("FK_Gunsmith_Lens")); break;
	case ECityThing::Signal: if (!Add(TEXT("FK_Signal"))) Box(FVector(0, 0, 142), FVector(300, 300, 285)); Add(TEXT("FK_Signal_Lens")); break;
	case ECityThing::Chemist: if (!Add(TEXT("FK_Chemist"))) Box(FVector(0, 0, 142), FVector(300, 400, 285)); Add(TEXT("FK_Chemist_Lens")); break;
	case ECityThing::Welder: if (!Add(TEXT("FK_Welder"))) Box(FVector(0, 0, 142), FVector(300, 400, 285)); Add(TEXT("FK_Welder_Lens")); break;
	case ECityThing::Pawn: if (!Add(TEXT("FK_Pawn"))) Box(FVector(0, 0, 142), FVector(300, 400, 285)); Add(TEXT("FK_Pawn_Lens")); break;
	case ECityThing::Quad: case ECityThing::Twin: if (!Add(TEXT("GS_Drum"))) Box(FVector(0, 0, 100), FVector(360, 360, 200)); T.Rig.BuildStation(this, N, T.Is(ECityThing::Twin)); break;
	case ECityThing::Wreck: if (!Add(TEXT("CarWreck"))) Box(FVector(0, 0, 70), FVector(420, 180, 140)); break;
	case ECityThing::Bus: if (!Add(TEXT("Bus_Wreck"))) Box(FVector(0, 0, 130), FVector(1100, 280, 260)); break;
	case ECityThing::Pad: if (Ship::PadHalfY > 400 && Add(TEXT("BW2_Pad"))) break; if (!Add(TEXT("City_Pad"))) Box(FVector(0, 0, 4), FVector(660, 440, 8), TEXT("M_Hazard")); break;
	default: break;
	}
	if (bGhost) for (auto* L : {&T.Parts, &T.Rig.Parts}) for (auto& P : *L) if (auto* S = Cast<UStaticMeshComponent>(P)) S->SetCastShadow(false);
}
int32 AWCCity::Put(ECityThing K, const FVector2D& P, float Yaw, Round R)
{
	if (K == ECityThing::Assembly && R == Round::Count) R = Round(Caliber); if (K == ECityThing::Jig && R == Round::Count) R = Round(Caliber); if (CityBig(K)) R = K == ECityThing::Quad ? Round::R50 : Round::R40mm; if (const int32 Od = CityOddOf(K); Od >= 0 && (R == Round::Count || kCityOdds[Od].R != Round::R9mm)) R = kCityOdds[Od].R; const int32 i = Things.AddDefaulted(); FCityThing& T = Things[i]; T.Kind = K; T.P = P; T.Yaw = Yaw; T.R = R; T.HP = PanelMax(); T.Seed = Rng.FRand() * 10; T.Work = -1; T.bOpen = K == ECityThing::Jig; if (K == ECityThing::Gun) T.Mag = kTurretDefs[int(R)].magazine / 2; MakeParts(T, RootComponent, false); if (const float Up = Lift(T); Up > 0 && T.Parts.Num()) T.Parts[0]->AddRelativeLocation(FVector(0, 0, Up)); ++Version; return i;
}
void AWCCity::Move(int32 i, const FVector2D& P, float Yaw) { FCityThing& T = Things[i]; T.P = P; T.Yaw = Yaw; if (T.Parts.Num()) T.Parts[0]->SetRelativeLocationAndRotation(FVector(P, Body().DeckZ + Lift(T)), FRotator(0, Yaw, 0)); ++Version; if (Mobs) Mobs->Forget(); }
void AWCCity::Pack(int32 i)
{
	Stow(Things[i]); Manned = -1; Things.RemoveAt(i); ++Version; Mobs->Forget();
}
int32 AWCCity::PutUp(Round R, int32 Seat) { const int32 i = Upper.AddDefaulted(); FCityThing& T = Upper[i]; T.Kind = ECityThing::Gun; T.Spot = Seat; T.P = FCityUpstairs::SeatAt(Seat); T.Yaw = FCityUpstairs::SeatYaw(Seat); T.R = R; T.Seed = Rng.FRand() * 10; T.Mag = kTurretDefs[int(R)].magazine / 2; MakeParts(T, RootComponent, false); ++Version; return i; }
void AWCCity::PackUp(int32 i) { Stow(Upper[i]); Upper.RemoveAt(i); ++Version; }
void AWCCity::Stow(FCityThing& T)
{
	const bool bOwn = T.Is(ECityThing::Gun) && (T.Barrel > 0 || T.Make.On()); if (bOwn) Rack.Add(Built(T)); else if (T.Is(ECityThing::Gun)) ++SpareGun[int(T.R)]; else ++Spare[int(T.Kind)];
	if (T.Is(ECityThing::Press) && T.OutR != Round::Count) Bins[int(T.OutR)] += T.Out; if (T.Is(ECityThing::Assembly) && T.Work >= 0 && !TakeBuilt(T)) { ++Orders.Parts; Money += BuildCost(T); }
	if ((T.Is(ECityThing::Hopper) || T.Is(ECityThing::Silo)) && T.R != Round::Count) Bins[int(T.R)] += T.N; if (T.Is(ECityThing::Heavy)) Bins[int(Round::R762)] += T.Mag;
	if (T.Is(ECityThing::Gun) || CityBig(T.Kind)) { Bins[int(T.R)] += T.Mag + T.N; if (T.Fine > 0) PutBack(T.R, T.Fine, T.Pref); T.Fine = 0; if (int(T.Trigger) && !bOwn) ++Triggers[int(T.Trigger)]; if (int(T.Oddity) && !bOwn) ++Oddities[int(T.Oddity)]; }
	if (CityOddOf(T.Kind) >= 0 && OddCap(T) > 0 && T.R != Round::Junk) Bins[int(T.R)] += T.Mag + T.N; if (T.Is(ECityThing::Jig) && T.Work >= 0) { Salv.Fine[int(T.R)][T.V] += T.Owed; T.Owed = 0; }
	DropParts(T);
}
void AWCCity::Drop(int32 i) { DropParts(Things[i]); Manned = -1; Things.RemoveAt(i); ++Version; Forget(); }
void AWCCity::Forget() { if (Mobs) Mobs->Forget(); }
void AWCCity::SetWall(int32 i, const FCityBlock& B) { if (!Blocks.IsValidIndex(i)) return; const FVector2D Old = Blocks[i].C; Blocks[i] = B; if (Mobs) { Mobs->Rewall(Old); Mobs->Rewall(B.C); } WayFrom = FVector2D(1e9, 0); }
void AWCCity::Pit(const FVector2D& P, float Yaw)
{
	// What a small shop leaves behind.
	const int32 x = AWCField::IX(P.X), y = AWCField::IY(P.Y); for (int32 b = -1; b <= 1; ++b) for (int32 a = -1; a <= 1; ++a) Field->Take(x + a, y + b, 1000, nullptr); Hole(FVector(P, Yaw));
}
void AWCCity::Hole(const FVector& H) { Holes.Add(H); if (WCA::Mesh(TEXT("FK_Hole"))) HoleParts.Add(WCA::AddMesh(Field, Field->GetRootComponent(), TEXT("FK_Hole"), FTransform(FRotator(0, H.Z, 0), FVector(H.X, H.Y, 0)))); }
float AWCCity::Ground(const FVector2D& P) const { return Field->DriveAt(P.X, P.Y); }
void AWCCity::FxPlay(const TCHAR* N, const FVector& At, float V) { Fx->Play(N, FCString::Strstr(N, TEXT("Wall_Hit")) ? 3 : FCString::Strstr(N, TEXT("Flesh")) ? 5 : 1, At, V, .1f, 7000); }
void AWCCity::FxDust(const FVector& At, float S) { Fx->Dust(At, S); }
void AWCCity::Fit(int32 g, bool bOdd) { Fit(Things[g], bOdd); }
void AWCCity::Fit(FCityThing& T, bool bOdd)
{
	if (T.Make.On()) return;      // those have parts of their own
	// Round the shelf to the next part that is actually there. The old one goes back.
	int32* Shelf = bOdd ? Oddities : Triggers; const int32 Max = bOdd ? int32(ECityOddity::Count) : int32(ECityTrigger::Count), k = bOdd ? int32(T.Oddity) : int32(T.Trigger); int32 n = k;
	do n = (n + 1) % Max; while (n && n != k && Shelf[n] <= 0);
	if (n == k) { Fx->PlayUI(TEXT("Error_Buzz"), .2f); return; } if (k) ++Shelf[k]; if (n) --Shelf[n]; if (bOdd) T.Oddity = ECityOddity(n); else T.Trigger = ECityTrigger(n); Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}
int32 AWCCity::HopperFor(int32 g) const { if (!Things.IsValidIndex(g)) return -1; const FCityThing& G = Things[g]; int32 B = -1; double Bd = FeedReach; for (int32 i = 0; i < Things.Num(); ++i) if (Things[i].Is(ECityThing::Hopper) && Things[i].R == G.R) { const double d = FVector2D::Distance(G.P, Things[i].P); if (d < Bd) { Bd = d; B = i; } } return B; }
int32 AWCCity::DryGuns() const { int32 n = 0; for (auto& T : Things) n += (T.Is(ECityThing::Gun) || CityBig(T.Kind) || (CityOddOf(T.Kind) >= 0 && T.R != Round::Junk)) && T.bDry; return n; }
void AWCCity::HurtHouse(float D)
{
	if (Lock > 0) return; HouseHP -= D; if (HouseHP > 0) return;
	Lock = 9; HouseHP = HouseMax() * .6f; Mobs->Evict(1900); if (Announce) Announce(TEXT("BREAKER TRIPPED"), TEXT("Everybody off. Normal service will resume shortly.")); Fx->PlayUI(TEXT("Wall_Breach"), .6f);
}
void AWCCity::HurtPanel(int32 i, float D)
{
	if (!Things.IsValidIndex(i) || !Things[i].Is(ECityThing::Panel)) return; Things[i].HP -= D; const FVector At = Frame().Out(FVector(Things[i].P, Body().DeckZ + 80)); Fx->Play(TEXT("Wall_Hit"), 3, At, .4f, .2f, 3500); if (Things[i].HP > 0) return;
	Fx->Explosion(At, 60); if (Toast) Toast(TEXT("An armour panel is gone")); DropParts(Things[i]); Things.RemoveAt(i); ++Version; Mobs->Forget();
}

static bool Cut(const FVector& P, const FVector& Q, const FCityBlock& K, float Lo, float Hi)
{
	const FVector2D p = CityTurn(FVector2D(P.X, P.Y) - K.C, -K.Yaw), q = CityTurn(FVector2D(Q.X, Q.Y) - K.C, -K.Yaw), d = q - p; double t0 = 0, t1 = 1;
	for (int32 k = 0; k < 2; ++k) { const double pp = k ? p.Y : p.X, dd = k ? d.Y : d.X, h = k ? K.Half.Y : K.Half.X; if (FMath::Abs(dd) < 1e-6) { if (FMath::Abs(pp) > h) return false; continue; } double u = (-h - pp) / dd, v = (h - pp) / dd; if (u > v) Swap(u, v); t0 = FMath::Max(t0, u); t1 = FMath::Min(t1, v); }
	if (t0 >= t1) return false; const double z0 = FMath::Lerp(P.Z, Q.Z, t0), z1 = FMath::Lerp(P.Z, Q.Z, t1); return FMath::Min(z0, z1) < Hi && FMath::Max(z0, z1) > Lo;
}
bool AWCCity::ClearShot(const FVector& A, const FVector& B, int32 Skip, int32 SkipWall) const
{
	// Over the edge of the deck, over the armour, past the buildings, over the ammunition.
	const FVector a = Frame().In(A), b = Frame().In(B); const float DZ = Body().DeckZ;
	if (b.Z < DZ - 30 && Cut(a, b, {FVector2D::ZeroVector, FVector2D(Body().HalfL, Body().HalfW), 0}, 90, DZ)) return false;
	for (int32 i = 0; i < Things.Num(); ++i) if (i != Skip && !Things[i].Is(ECityThing::Pad) && Cut(a, b, Foot(Things[i]), DZ, DZ + kCityThings[int(Things[i].Kind)].High - (Things[i].Is(ECityThing::Gun) ? 60 : 0))) return false;
	for (auto& S : Tower.Solids()) if (S.H.X > 100 && Cut(a, b, {FVector2D(Ship::HouseX + S.C.X, S.C.Y), FVector2D(S.H.X, S.H.Y), 0}, DZ + S.C.Z - S.H.Z, DZ + S.C.Z + S.H.Z)) return false;
	for (int32 i = 0; i < Blocks.Num(); ++i) if (i != SkipWall && Cut(A, B, Blocks[i], 0, Blocks[i].High)) return false;
	for (float t = .3f; t < .96f; t += .11f) { const FVector P = FMath::Lerp(A, B, t); if (Field->HeightAt(P.X, P.Y) > P.Z) return false; }
	return true;
}

// A shell from somebody else's rig. Armour in the way takes it; a turret that is hit stops for a while.
void AWCCity::Struck(const FVector& A, const FVector& B, float D)
{
	const FVector a = Frame().In(A), b = Frame().In(B); const float DZ = Body().DeckZ; int32 i = -1; double Bd = 1e18; for (int32 k = 0; k < Things.Num(); ++k) if (Things[k].Is(ECityThing::Panel) && Cut(a, b, Foot(Things[k], 12), DZ, DZ + kCityThings[int(ECityThing::Panel)].High + 120)) if (const double d = FVector2D::DistSquared(FVector2D(a), Things[k].P); d < Bd) { Bd = d; i = k; }      // the one in front
	if (i >= 0) { const FVector P = Frame().Out(FVector(Things[i].P, DZ + 90)); Fx->Explosion(P, 90); if (OnShell) OnShell(P); HurtPanel(i, D * 1.5f); return; }
	Fx->Explosion(B, 130); Fx->Play(TEXT("Wall_Hit"), 3, B, .9f, .05f, 9000); if (OnShell) OnShell(B);
	for (auto& T : Things) if ((T.Is(ECityThing::Gun) || CityBig(T.Kind)) && FVector2D::Distance(T.P, FVector2D(b)) < (CityBig(T.Kind) ? 200 : 110)) { T.Cool = CityBig(T.Kind) ? 3.f : 6.f; HurtHouse(D * .25f); return; } HurtHouse(D);
}
void AWCCity::GiveBearing() { ++Marks; const int32 n = Marks; ReadMark(); if (Marks == n && Toast) Toast(TEXT("Same bearing as yours. They let you keep the round.")); }
void AWCCity::BigPad()
{
	bBulk = true; Ship::PadX = -1520 - Ship::Sx; Ship::PadHalfX = 320; Ship::PadHalfY = 430; for (int32 i = 0; i < Things.Num(); ++i) if (Things[i].Is(ECityThing::Pad)) { DropParts(Things[i]); MakeParts(Things[i], RootComponent, false); Move(i, FVector2D(Ship::PadX, 0), 0); } Orders.PlaceBox();
}
void AWCCity::Silos(float Dt)
{
	// A silo is a savings account. It keeps one caliber out of the courier's sight and tops the bin back up when that runs low.
	for (auto& T : Things)
	{
		if (!T.Is(ECityThing::Silo)) continue; T.Cool = FMath::Max(0.f, T.Cool - Dt); if (T.R != Round::Count && T.N >= 1 && !T.bSell && Bins[int(T.R)] < 250) { const double n = FMath::Min(T.N, 120. * Dt); T.N -= n; Bins[int(T.R)] += n; }
		if (T.bOpen && T.Cool <= 0 && T.N >= FCityLine::Lot && T.R != Round::Count) { T.Cool = .28f; if (Line.Pour(FCityLine::At(T.P + CityTurn(FVector2D(200, 0), T.Yaw)), T.R, FCityLine::Lot)) T.N -= FCityLine::Lot; } if (T.N < 1 && !T.bOpen && T.R != Round::Count) T.R = Round::Count;
		const int32 Key = int32(T.R) * 1000 + FMath::CeilToInt32(T.N / SiloMax * 240); if (Key == T.HeapN) continue; T.HeapN = Key; const double f = T.N / SiloMax; if (T.Fill) { T.Fill->SetVisibility(f > .003); T.Fill->SetRelativeScale3D(FVector(1, 1, FMath::Max(.01, 240 * f))); } const FText S = FText::FromString(T.R == Round::Count ? FString(TEXT("EMPTY")) : WCA::RoundName(T.R).ToString().ToUpper()); for (auto& X : {T.Sign, T.Sign2}) if (X) X->SetText(S);
	}
}
void AWCCity::HangHoists()
{
	// An old gun in a corner tub stands too high for the belt. Once there are lifts, the nearest square of edge lane sends rounds up to it.
	for (auto* B : HoistBits) if (B) B->DestroyComponent(); HoistBits.Reset(); Hoists.Reset(); if (!Line.bTwin) return; const float DZ = Body().DeckZ;
	for (int32 g = 0; g < Things.Num(); ++g)
	{
		if (Lift(Things[g]) <= 0) continue; FVector2D G = Things[g].P; float Out = 0; Tub(G, &G, &Out); if (Hoists.ContainsByPredicate([&](const FHoist& h) { return FVector2D::Distance(h.Hub, G) < 1; })) continue; int32 c = -1; double Bd = 460; for (int32 i = 0; i < FCityLine::Cells; ++i) if (Line.C[i].K == FLineCell::Edge) if (const double d = FVector2D::Distance(FCityLine::Mid(i), G); d < Bd) { Bd = d; c = i; } if (c < 0 || Bd < 320) continue;
		FHoist h; const FVector2D M = FCityLine::Mid(c), Ax = CityTurn(FVector2D(1, 0), Out), Sd(-Ax.Y, Ax.X); const double Beside = ((M - G) | Sd) < 0 ? -112 : 112; h.Hub = G; const FVector2D End = G - Ax * 66 + Sd * Beside; h.P = End - Ax * FMath::Max(150., ((End - M) | Ax) - 92); FVector2D D = Ax;      // beside the steps, never over them
		// Better still inside the belt ring, where nobody walks past, with the trough overhead. The outer walk is narrow enough.
		{
			const FVector2D K(FMath::Sign(G.X) * Ship::RingX, FMath::Sign(G.Y) * Ship::RingY), In = K - FVector2D(FMath::Sign(G.X), FMath::Sign(G.Y)) * 96; bool bFree = FVector2D::Distance(M, K) < 160; for (float a : {-40.f, 40.f}) for (float b : {-40.f, 40.f}) bFree &= !Line.Is(FCityLine::At(In + FVector2D(a, b)));
			for (auto& T : Things) if (!T.Is(ECityThing::Pad) && CityOverlap({In, FVector2D(46, 46), 45}, Foot(T))) bFree = false; if (bFree) { h.P = In; D = (End - In).GetSafeNormal(); }
		}
		Bd = FVector2D::Distance(h.P, End) + 108 + 60; h.Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(-D.Y, -D.X))); h.Cell = c; h.Gun = g; bool bRoom = true; for (auto& T : Things) if (&T != &Things[g] && !T.Is(ECityThing::Pad) && CityOverlap({h.P, FVector2D(44, 44), h.Yaw}, Foot(T))) bRoom = false; if (!bRoom) continue;
		HoistBits.Add(WCA::AddMesh(this, RootComponent, TEXT("BW2_Lift"), FTransform(FRotator(0, h.Yaw, 0), FVector(h.P, DZ)))); const double A = 14, B = Bd - 108 - 60; const FVector2D Mid = h.P + D * (A + B) / 2;
		HoistBits.Add(WCA::AddBox(this, RootComponent, FVector(Mid, DZ + 193), FRotator(4, h.Yaw, 0), FVector(B - A, 24, 5), TEXT("M_Metal"), true, false)); for (float s : {-13.f, 13.f}) HoistBits.Add(WCA::AddBox(this, RootComponent, FVector(Mid + CityTurn(FVector2D(0, s), h.Yaw), DZ + 198), FRotator(4, h.Yaw, 0), FVector(B - A, 3, 14), TEXT("M_Hazard"), true, false));
		Hoists.Add(h);
	}
	if (!Buckets) { Buckets = WCA::AddInstanced(this, RootComponent, WCA::Mesh(TEXT("BW2_Lift_Bucket"))); } Buckets->ClearInstances(); TArray<FTransform> T; T.Init(FTransform(FVector(0, 0, -9000)), Hoists.Num() * 12); if (T.Num()) Buckets->AddInstances(T, false, false, false); HoistS += .01f; Hoist(0);
}
void AWCCity::Hoist(float Dt)
{
	if (!Hoists.Num() || !Buckets) return; bool bRun = false; for (int32 r = 0; r < 5; ++r) bRun |= Line.OnEdge(Round(r)) > 0; if (!bRun && Dt > 0) return; HoistS = FMath::Fmod(HoistS + 60 * Dt, 374.796f); TArray<FTransform> T; const float DZ = Body().DeckZ;
	for (auto& h : Hoists) for (int32 k = 0; k < 12; ++k)
	{
		const float s = FMath::Fmod(HoistS + 31.233f * k, 374.796f), Arc = 75.398f; float X, Z, Th; if (s < 112) { X = 24; Z = 44 + s; Th = 0; } else if (s < 112 + Arc) { Th = (s - 112) / 24; X = 24 * FMath::Cos(Th); Z = 156 + 24 * FMath::Sin(Th); } else if (s < 224 + Arc) { Th = PI; X = -24; Z = 156 - (s - 112 - Arc); } else { Th = PI + (s - 224 - Arc) / 24; X = 24 * FMath::Cos(Th); Z = 44 + 24 * FMath::Sin(Th); }
		T.Add(FTransform(FRotator(FMath::RadiansToDegrees(Th), 0, 0), FVector(X, 0, Z)) * FTransform(FRotator(0, h.Yaw, 0), FVector(h.P, DZ)));
	}
	Buckets->BatchUpdateInstancesTransforms(0, T, false, true, false);
}
void AWCCity::Chutes()
{
	// A short trough from the end of a belt into the side of a gun station, only where a belt ends there.
	if (!WCA::Mesh(TEXT("GS_Chute"))) return; if (!ChuteSet) ChuteSet = WCA::AddInstanced(this, RootComponent, WCA::Mesh(TEXT("GS_Chute")), true, false); ChuteSet->ClearInstances(); TArray<FTransform> F;
	for (auto& T : Things) if (CityBig(T.Kind)) for (int32 d = 0; d < 4; ++d) { const FVector2D N = CityTurn(FVector2D(1, 0), d * 90.f); const int32 c = FCityLine::At(T.P + N * 300); if (Line.Is(c) && FCityLine::Next(c, Line.C[c].Out) == FCityLine::At(T.P + N * 200)) F.Add(FTransform(FRotator(0, d * 90.f, 0), FVector(T.P + N * 180, Body().DeckZ))); } if (F.Num()) ChuteSet->AddInstances(F, false, false, false);
}
void AWCCity::Feed(float Dt)
{
	Line.Advance(Dt); Hoist(Dt); Silos(Dt); Shopfloor(Dt); Jigs(Dt); for (auto& H : Things)
	{
		if (H.Is(ECityThing::Hopper) && H.R == Round::Count)
		{
			// An empty hopper takes its caliber from the nearest gun.
			int32 g = -1; double Bd = FeedReach; for (int32 i = 0; i < Things.Num(); ++i) if (Things[i].Is(ECityThing::Gun) || CityBig(Things[i].Kind)) if (const double d = FVector2D::Distance(Things[i].P, H.P); d < Bd) { Bd = d; g = i; }
			if (g >= 0) { H.R = Things[g].R; if (H.Sign) H.Sign->SetText(FText::FromString(WCA::RoundName(H.R).ToString().ToUpper())); ++Version; } continue;
		}
		// Guns at the rail help themselves from the edge lane as it goes by.
		if (CityOddOf(H.Kind) >= 0) { FeedOdd(H, Dt); continue; } const bool bGun = H.Is(ECityThing::Gun), bHeavy = H.Is(ECityThing::Heavy); if (!bGun && !bHeavy) continue; if (bGun && H.Pref && H.Fine < FineMax(H)) if (const int32 e = FeedCell(H); e >= 0) if (const float n = Line.Tap(e, H.R, H.Pref); n > 0) { H.Fine += n; Fx->Play(TEXT("Round_Bin"), 8, Frame().Out(FVector(H.P, Body().DeckZ + 60)), .12f, .1f, 1200); } if (bGun && H.bOnly) continue; if (bGun ? H.N >= kTurretDefs[int(H.R)].magazine * 2 : H.Mag >= 300) continue; const int32 e = FeedCell(H); if (e < 0) continue;
		if (const float n = Line.Tap(e, bGun ? H.R : Round::R762); n > 0) { if (bGun) H.N += n; else H.Mag += int32(n); Sorted += n; Xp += n * kRoundDefs[int(bGun ? H.R : Round::R762)].xp * .1; Fx->Play(TEXT("Round_Bin"), 8, Frame().Out(FVector(H.P, Body().DeckZ + 60)), .12f, .1f, 1200); }
	}
	if (const int32 Key = Version * 1000 + Line.Version; Key != FeedKey) { FeedKey = Key; HangHoists(); Chutes(); TArray<FTransform> F; for (auto& T : Things) if (T.Is(ECityThing::Gun) || T.Is(ECityThing::Heavy)) { FVector2D At; float Yw = 0; if (Line.EdgeNear(T.P, &At, &Yw) >= 0 && FVector2D::Distance(At, T.P) > 110) F.Add(FTransform(FRotator(0, Yw, 0), FVector(At, Body().DeckZ))); } for (auto& B : {FeedSet, FeedGlass}) { B->ClearInstances(); if (F.Num()) B->AddInstances(F, false, false, false); } }
}

// ---------------------------------------------------------------- what the courier brings
void AWCCity::Reward(ECityOrder O)
{
	const float DZ = Body().DeckZ; auto Swap = [&](TObjectPtr<USceneComponent>& P, const TCHAR* N, const FVector& At) { if (!WCA::Mesh(N)) return; if (P) P->DestroyComponent(true); P = WCA::AddMesh(this, RootComponent, N, FTransform(At)); };
	switch (O)
	{
	case ECityOrder::FirstLine: if (Line.EdgeKind < 1) Line.SetEdge(1); Spare[int(ECityThing::Belt)] += 10; ++Spare[int(ECityThing::Picker)]; break;
	case ECityOrder::FullCircle: Line.SetEdge(2); Spare[int(ECityThing::Belt)] += 10; if (!bCorner) Swap(RailPart, TEXT("BW_Rails_3"), FVector::ZeroVector); break;
	case ECityOrder::Business:
		bRear = true; Ship::RampRun = 580; Swap(RampPart, TEXT("BW_Ramp_4"), FVector(-1200, 0, Ship::BayZ));
		for (auto* N : {TEXT("BW_Plough_L"), TEXT("BW_Plough_R")}) WCA::AddMesh(this, RootComponent, N, FTransform::Identity);
		for (float Y : {-751.f, 751.f}) { WCA::AddMesh(this, RootComponent, TEXT("BW_Reverse_Lamp"), FTransform(FVector(-948, Y, DZ))); BackLamps.Add(WCA::AddMesh(this, RootComponent, TEXT("BW_Reverse_Lamp_Lens"), FTransform(FVector(-948, Y, DZ)))); } break;
	case ECityOrder::Corner:
		bCorner = true; ++Spare[int(ECityThing::Heavy)]; Swap(RailPart, TEXT("BW_Rails_4"), FVector::ZeroVector);
		for (float X : {-1.f, 1.f}) for (float Y : {-1.f, 1.f})
		{
			WCA::AddMesh(this, RootComponent, TEXT("BW_Tub"), FTransform(FRotator(0, float(FMath::RadiansToDegrees(FMath::Atan2(Y, X))), 0), FVector(X * 1159, Y * 759, DZ)));
			AddDown(X * 700, Y * 800);
		}
		// An old gun already standing in a corner moves up into its tub.
		for (int32 i = 0; i < Things.Num(); ++i) { FVector2D At; float Yw = 0; if (Things[i].Is(ECityThing::Heavy) && Tub(Things[i].P, &At, &Yw) && CanPut(ECityThing::Heavy, At, Yw, i)) Move(i, At, Yw); }
		for (int32 i = Things.Num() - 1; i >= 0; --i) { FVector2D At; float Yw = 0; if (!Things[i].Is(ECityThing::Gun) || !Tub(Things[i].P, &At, &Yw) || !CityOverlap(Foot(Things[i]), {At, FVector2D(116, 116), 45})) continue; FVector2D V = Things[i].P - At; if (V.Size() > TubGun) V *= TubGun / V.Size(); if (CanPut(ECityThing::Gun, At + V, Yw, i)) Move(i, At + V, Yw); else Pack(i); } break;
	case ECityOrder::Opinion: bDetour = true; WayFrom = FVector2D(1e9, 0); break;
	case ECityOrder::Taste: bTaste = true; break;
	case ECityOrder::ShipA: Spare[int(ECityThing::Belt)] += 30; ++Spare[int(ECityThing::Picker)]; break;
	case ECityOrder::WideA: Spare[int(ECityThing::Belt)] += 40; ++Spare[int(ECityThing::Picker)]; Spare[int(ECityThing::Panel)] += 4; break;
	case ECityOrder::ShipB: case ECityOrder::WideB: BeginWorks(); break;
	case ECityOrder::Quad: ++Spare[int(ECityThing::Quad)]; Spare[int(ECityThing::Belt)] += 20; ++Spare[int(ECityThing::Picker)]; break;
	case ECityOrder::Twin: ++Spare[int(ECityThing::Twin)]; Spare[int(ECityThing::Belt)] += 20; ++Spare[int(ECityThing::Picker)]; break;
	case ECityOrder::Works: ++Spare[int(ECityThing::Press)]; ++Spare[int(ECityThing::Assembly)]; Spare[int(ECityThing::Belt)] += 40; ++Spare[int(ECityThing::Picker)]; break;
	case ECityOrder::Finders: Crane.Build(); break;
	case ECityOrder::Middle: ++Spare[int(ECityThing::Core)]; break;
	case ECityOrder::View: Tower.Setup(this); Tower.Begin(); break;
	case ECityOrder::Upstairs: Attic.Setup(this); Attic.Begin(); Train.Setup(this); break;
	case ECityOrder::Savings: Spare[int(ECityThing::Silo)] += 2; Spare[int(ECityThing::Belt)] += 20; BigPad(); break;
	case ECityOrder::Lanes: Line.Double(); FeedKey = -1; Spare[int(ECityThing::Belt)] += 20; ++Spare[int(ECityThing::Picker)]; break;
	case ECityOrder::Mouth:
	{
		if (!Ship::bBig || bMouth) break; bMouth = true; const TArray<USceneComponent*> All = RootComponent->GetAttachChildren(); for (auto* C : All) if (auto* S = Cast<UStaticMeshComponent>(C)) if (S->GetStaticMesh() && S->GetStaticMesh()->GetName() == TEXT("SM_BW2_BlankingPlate")) S->DestroyComponent();
		for (auto* N : {TEXT("BW2_Nose"), TEXT("BW2_SidePlough_L"), TEXT("BW2_SidePlough_R"), TEXT("BW2_Intake_M"), TEXT("BW2_Intake_M_Surface")}) WCA::AddMesh(this, RootComponent, N, FTransform::Identity);
		auto* Pin = NewObject<USceneComponent>(this); Pin->SetMobility(EComponentMobility::Movable); Pin->SetupAttachment(RootComponent); Pin->SetRelativeLocation(FVector(Ship::HalfL, 0, 160)); Pin->RegisterComponent(); Shoes.Add(Pin); WCA::AddMesh(this, Pin, TEXT("City_Shoe"), FTransform::Identity);
		// Down the middle, under the control house, up through the deck and over the lip of the tray. From the art.
		TrunkLine[2] = {FVector(1800, 0, 187), FVector(1740, 0, 199), FVector(1620, 0, 227), FVector(1500, 0, 254), FVector(1380, 0, 281), FVector(1260, 0, 308), FVector(1140, 0, 335), FVector(1020, 0, 354), FVector(970, 0, 363), FVector(946, 0, 369), FVector(930, 0, 376), FVector(916, 0, 387), FVector(900, 0, 403), FVector(810, 0, 509), FVector(794, 0, 525), FVector(780, 0, 535), FVector(765, 0, 541), FVector(678, 0, 543)};
		Fixed.Add({FVector2D(840, 0), FVector2D(108, 56), 0, 130}); Fx->Dust(Frame().Out(FVector(Ship::HalfL + 200, 0, 60)), 260); break;
	}
	default: break;
	}
	++Version; Sound(TEXT("Unlock_Chime")); if (Mobs) Mobs->Forget();
}

// ---------------------------------------------------------------- the refit
void AWCCity::AddDown(double X, double Y)
{
	auto Pin = [&](USceneComponent* P, const FVector& At, float Yw) { auto* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocationAndRotation(At, FRotator(0, Yw, 0)); C->RegisterComponent(); return C; };
	FDown& D = Downs.AddDefaulted_GetRef(); D.P = FVector2D(X, Y); D.Yaw = Y > 0 ? 90 : -90; auto* Base = Pin(RootComponent, FVector(D.P, Body().DeckZ), D.Yaw); WCA::AddMesh(this, Base, TEXT("BW_Down_Base"), FTransform::Identity);
	D.Yoke = Pin(Base, FVector(102, 0, -73), 0); WCA::AddMesh(this, D.Yoke, TEXT("BW_Down_Yoke"), FTransform::Identity); D.Gun = Pin(D.Yoke, FVector(0, 0, -52), 0); WCA::AddMesh(this, D.Gun, TEXT("BW_Down_Gun"), FTransform::Identity);
}
bool AWCCity::RoomToGrow() const { const FCityBlock N{Drive.F.P, Ship::bBig ? FVector2D(2460, 1980) : FVector2D(1860, 1330), Drive.F.Yaw}; for (auto& B : Blocks) if (B.High > Crushable && CityOverlap(N, B)) return false; return CityLand::Open(Drive.F.P, 5000); }
void AWCCity::BeginWorks()
{
	if (Ship::Tier > 1 || WorksT >= 0) return; WorksT = 0; bWide = Ship::bBig; Route.Reset(); Drive.Leg = 0; Drive.V = 0; Drive.bFacing = false; bGo = bBack = false;
	auto Pin = [&](USceneComponent* P, const FVector& At) { auto* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocation(At); C->RegisterComponent(); return C; };
	WorksRoot = Pin(RootComponent, FVector::ZeroVector); if (bWide) for (float X : {-1800.f, -600.f, 600.f, 1800.f}) { WCA::AddMesh(this, WorksRoot, TEXT("BW2_Scaffold"), FTransform(FVector(X, 1800, 0))); WCA::AddMesh(this, WorksRoot, TEXT("BW2_Scaffold_L"), FTransform(FVector(X, -1800, 0))); } else WCA::AddMesh(this, WorksRoot, TEXT("BW2_Scaffold"), FTransform(FVector(Ship::Cut, 1160, 0))); if (!bWide) WCA::AddMesh(this, WorksRoot, TEXT("BW2_Scaffold_L"), FTransform(FVector(Ship::Cut, -1160, 0)));
	for (int32 k = 0; k < (bWide ? 4 : 3); ++k)
	{
		auto* N = Pin(WorksRoot, FVector(0, 0, -9000)); Lifters.Add(N); WCA::AddMesh(this, N, TEXT("BW2_BigSkiff"), FTransform::Identity); WCA::AddMesh(this, N, TEXT("BW2_BigSkiff_Lens"), FTransform::Identity);
		for (float X : {-326.f, 326.f}) for (float Y : {-228.f, 228.f}) LifterFans.Add(WCA::AddMesh(this, N, TEXT("BW2_BigSkiff_Fan"), FTransform(FVector(X, Y, 171)))); Slabs.Add(bWide ? WCA::AddMesh(this, N, TEXT("BW3_Outrigger"), FTransform(FRotator(0, k & 1 ? 180 : 0, 0), FVector(0, 0, -300))) : WCA::AddMesh(this, N, TEXT("BW2_Section"), FTransform(FVector(0, 0, -190))));
	}
	for (float s : {-1.f, 1.f}) Fx->Dust(Drive.F.Out(FVector(Ship::Cut, s * 1230, 60)), 300); Sound(TEXT("Purchase_Clunk")); if (Announce) Announce(TEXT("HOLD STILL"), bWide ? TEXT("Nothing gets cut in half this time. They were a little disappointed.") : TEXT("They are going to cut it in half. The guns still work. They will need to."));
}
void AWCCity::Works(float Dt)
{
	if (WorksT < 0) return; const float Was = WorksT, T = WorksT += Dt; constexpr float CutAt = 30, Gone = 44; auto On = [&](float a) { return Was < a && T >= a; }; Heat = FMath::Max(Heat, 96.f); const float DZ = Body().DeckZ;
	for (int32 k = 0; k < Lifters.Num(); ++k)
	{
		// In from the east one behind the other, wait above the cut, and away again with empty hooks.
		const float Late = bWide ? FMath::Clamp((T - 19) / 10, 0.f, 1.f) : 0; const FVector Hover = bWide ? FVector(k < 2 ? 1200 : -1200, k & 1 ? 1300 : -1300, FMath::Lerp(DZ + 780., 660., double(FMath::SmoothStep(0.f, 1.f, Late)))) : FVector(Ship::bBig ? 0 : Ship::Cut, (k - 1) * 760, DZ + 780 + (k & 1) * 240), Far = Hover + FVector(-9000, (k - 1) * 3500, 4200); const float In = FMath::Clamp((T - 2 - k * 4) / 13, 0.f, 1.f), Out = FMath::Clamp((T - CutAt - 1.5f - k * 1.5f) / 9, 0.f, 1.f); const float a = Out > 0 ? 1 - Out * Out : FMath::InterpEaseOut(0.f, 1.f, In, 2.5f);
		Lifters[k]->SetRelativeLocation(In <= 0 || Out >= 1 ? FVector(0, 0, -9000) : FMath::Lerp(Far, Hover, a) + FVector(FMath::Sin(T * 1.3f + k) * 8, FMath::Cos(T * 1.1f + k * 2) * 8, FMath::Sin(T * 2 + k) * 7)); Lifters[k]->SetRelativeRotation(FRotator(Out > 0 ? -7 * (1 - Out) : 9 * (1 - a), 0, 0));
	}
	for (int32 i = 0; i < LifterFans.Num(); ++i) LifterFans[i]->AddLocalRotation(FRotator(0, 1500 * Dt * (i & 1 ? 1 : -1), 0));
	if (T > 12 && T < CutAt && (SparkIn -= Dt) <= 0)
	{
		// The cut walks across the deck from both rails towards the middle.
		SparkIn = .06f + Rng.FRand() * .08f; const float q = (T - 12) / (CutAt - 12), S = Rng.FRand() < .5f ? -1 : 1; const FVector At = Drive.F.Out(FVector(Ship::Cut + Rng.FRandRange(-6.f, 6.f), S * 800 * (1 - q), DZ + 6)) * (bWide ? 0 : 1) + (bWide ? Drive.F.Out(FVector(S * 1800 * (1 - q), Rng.FRand() < .5f ? -1000 : 1000, DZ + 6)) : FVector::ZeroVector); Fx->Flash(At, FVector(0, 0, 1), .3f + Rng.FRand() * .3f, Rng.FRand() < .3f); if (Rng.FRand() < .25f) Fx->Dust(At, 60);
	}
	if (On(26)) { if (Announce) Announce(TEXT("MIND THE GAP"), bWide ? TEXT("There is going to be a lot more deck. Try not to be where it arrives.") : TEXT("Stand on whichever half you would like to keep")); }
	if (On(CutAt)) { Splice(); for (auto& S : Slabs) S->SetVisibility(false); Fx->Play(TEXT("Wall_Hit"), 3, Drive.F.Out(FVector(0, 0, DZ)), 1.f, .1f, 12000); for (int32 i = 0; i < 9; ++i) Fx->Dust(Drive.F.Out(FVector(Rng.FRandRange(-600.f, 600.f), (i & 1 ? 1 : -1) * Ship::HalfW, 90)), 260); }
	if (On(Gone)) { for (float s : {-1.f, 1.f}) Fx->Dust(Drive.F.Out(FVector(Ship::Cut, s * 1230, 60)), 300); TArray<USceneComponent*> All; WorksRoot->GetChildrenComponents(true, All); for (auto* C : All) C->DestroyComponent(); WorksRoot->DestroyComponent(); WorksRoot = nullptr; Lifters.Reset(); Slabs.Reset(); LifterFans.Reset(); WorksT = -1; Heat = 100; if (Announce) { if (bWide) Announce(TEXT("OUTRIGGERS"), TEXT("Forty-eight metres by thirty-two. Some of it used to be a harbour.")); else Announce(TEXT("HULL 02"), TEXT("Thirty-six metres by twenty. The new part says TEMPORARY.")); } Sound(TEXT("Unlock_Chime")); }
}
int32 AWCCity::Pieces(const TCHAR* Name) const { int32 n = 0; for (USceneComponent* C : RootComponent->GetAttachChildren()) if (auto* S = Cast<UStaticMeshComponent>(C)) n += S->GetStaticMesh() && S->GetStaticMesh()->GetName() == FString(TEXT("SM_")) + Name; return n; }
void AWCCity::Splice()
{
	if (Ship::Tier > 1) return; const bool bThird = Ship::bBig, bHadCrane = Crane.bOn; Crane.Strip(); TSet<USceneComponent*> Mine; for (auto& T : Things) if (T.Parts.Num()) Mine.Add(T.Parts[0]);
	Ship::Fit(Ship::Tier + 1); if (bBulk) { Ship::PadX = -1520 - Ship::Sx; Ship::PadHalfX = 320; Ship::PadHalfY = 430; } Line.Splice(); FCityOrders::DockX -= Ship::Long; FCityOrders::BoardX -= Ship::Long;
	// Every part keeps its shape and goes with its own end of the ship. Parts drawn from the ship's middle are told apart by name.
	const TArray<USceneComponent*> All = RootComponent->GetAttachChildren(); for (USceneComponent* C : All)
	{
		if (!C || Mine.Contains(C) || C == SkiffRoot || C == WorksRoot || C->IsA<UInstancedStaticMeshComponent>()) continue; auto* S = Cast<UStaticMeshComponent>(C); FString N = S && S->GetStaticMesh() ? S->GetStaticMesh()->GetName() : FString(); N.RemoveFromStart(TEXT("SM_"));
		if (N == TEXT("BW_Hull") || N == TEXT("BW_Bogie") || N.StartsWith(TEXT("BW_Rails")) || N == TEXT("BW2_Hull") || N == TEXT("BW2_Rails") || N == TEXT("BW2_BlankingPlate") || N == TEXT("BW2_Nose") || N.StartsWith(TEXT("BW2_SidePlough"))) { C->DestroyComponent(); continue; } FVector At = C->GetRelativeLocation(); if (bThird && N.StartsWith(TEXT("BW_Reverse_Lamp"))) At.Y = FMath::Sign(At.Y) * 932; if (bThird && FMath::Abs(At.Y) < 1 && FMath::Abs(At.X + Ship::Long) < 1) C->SetRelativeLocation(At - FVector(Ship::Long, 0, 0)); else if (At.Size2D() < 1) C->SetRelativeLocation(At + FVector(N.Contains(TEXT("Intake")) ? Ship::Long : -Ship::Long, 0, 0)); else C->SetRelativeLocation(FVector(Ship::Moved(FVector2D(At)), At.Z));
	}
	if (bThird)
	{
		for (auto* N : {TEXT("BW3_Hull"), TEXT("BW3_Flank_L"), TEXT("BW3_Flank_R"), TEXT("BW3_Nose"), TEXT("BW3_SidePlough_L"), TEXT("BW3_SidePlough_R")}) WCA::AddMesh(this, RootComponent, N, FTransform::Identity); for (float Y : {-1.f, 1.f}) WCA::AddMesh(this, RootComponent, TEXT("BW3_Crawler"), FTransform(FVector(0, Y * Ship::CrawlY, 0)));
		for (float Y : {-1000.f, 1000.f}) for (float X = -1550; X < 1000; X += 500) Plots.Add({FVector2D(X, Y), WCA::AddMesh(this, RootComponent, TEXT("BW3_Plot"), FTransform(FVector(X, Y, Body().DeckZ)))});
	}
	else for (auto* N : {TEXT("BW2_Hull"), TEXT("BW2_BlankingPlate")}) WCA::AddMesh(this, RootComponent, N, FTransform::Identity); RailPart = WCA::AddMesh(this, RootComponent, bThird ? TEXT("BW3_Rails") : TEXT("BW2_Rails"), FTransform::Identity);
	for (float X : {-Ship::BogieX, 0.f, Ship::BogieX}) for (float Y : {-Ship::BogieY, Ship::BogieY}) WCA::AddMesh(this, RootComponent, TEXT("BW_Bogie"), FTransform(FVector(X, Y, 0)));
	auto More = [&](UInstancedStaticMeshComponent* I, TArray<FTransform>& T, int32 n) { TArray<FTransform> A; A.Init(FTransform::Identity, n); T.Append(A); I->AddInstances(A, false, false, false); }; if (bThird) { More(LinkSet, LinkT, 2 * Ship::CrawlLinks); More(BigSet, BigT, 4); More(SmallSet, SmallT, 78); } else { More(LinkSet, LinkT, 2 * Ship::Links); More(BigSet, BigT, 4); More(SmallSet, SmallT, 4); } bTread = false;
	HangLadders();
	for (auto& D : Downs) D.P = Ship::Moved(D.P); if (bThird) { AddDown(-650, -1600); AddDown(-650, 1600); } else { AddDown(190, -1000); AddDown(190, 1000); }
	for (auto& B : Fixed) B.C = Ship::Moved(B.C); for (auto& L : TrunkLine) for (FVector& Q : L) Q.X += Ship::Long;
	for (int32 k = 0; k < BinSets.Num(); ++k) { for (int32 i = 0; i < 220; ++i) BinSets[k]->UpdateInstanceTransform(i, GNo, false, false, true); BinShown[k] = 0; } Flights.Reset(); FeedKey = -1; HeapIn = 0; WayFrom = FVector2D(1e9, 0);
	for (int32 i = 0; i < Things.Num(); ++i) Move(i, Ship::Moved(Things[i].P), Things[i].Yaw); ++Version; Orders.PlaceBox(); if (bHadCrane) Crane.Build(); Mobs->Splice(); if (OnSplice) OnSplice();
}

void AWCCity::ShowPlots()
{
	// A plot is a mark on the deck. It makes way for belts and anything else that is not a shop.
	const int32 Key = Version * 1000 + Line.Version; if (Key == PlotKey) return; PlotKey = Key;
	for (auto& Q : Plots) if (Q.Part) { const FCityBlock B{Q.P, FVector2D(205, 205), 0}; bool b = true; for (auto& T : Things) if (!T.Is(ECityThing::Pad) && !StandsOn(T, Q.P) && CityOverlap(B, Foot(T))) b = false; for (int32 y = -2; y <= 2 && b; ++y) for (int32 x = -2; x <= 2; ++x) if (const int32 i = FCityLine::At(Q.P + FVector2D(x, y) * 100); Line.Is(i) && CityOverlap(B, {FCityLine::Mid(i), FVector2D(47, 47), 0})) b = false; Q.Part->SetVisibility(b); }
}

// ---------------------------------------------------------------- the autopilot's second opinion
bool AWCCity::Swept(const FVector2D& A, float Yaw0, const FVector2D& B) const
{
	// Turn on the spot towards B, then drive there, with a little room to spare.
	const FVector2D D = B - A; const float To = float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))), E = FRotator::NormalizeAxis(To - Yaw0); const double L = D.Size(); auto Hit = [&](const FVector2D& P, float Y) { if (!CityLand::Open(P, 5000)) return true; const FCityBlock H = HullBlock({P, Y}, 45); for (auto& X : Blocks) if (X.High > Crushable && CityOverlap(H, X)) return true; return false; };
	for (float a = 0; a < FMath::Abs(E); a += 9) if (Hit(A, Yaw0 + FMath::Sign(E) * a)) return false; for (double s = 0; s <= L; s += 160) if (Hit(A + D / FMath::Max(1., L) * s, To)) return false; return !Hit(B, To);
}
bool AWCCity::Plan(const FVector2D& A, float Yaw0, const FVector2D& B, TArray<FVector2D>& Out) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_Plan);
	// Whole city lengths of road on a coarse grid. A square is one of two states: heading along the map, or across it.
	Out.Reset(); constexpr int32 W = 120, H = 120, N = W * H; constexpr double C = 400; const FVector2D Org((FMath::RoundToDouble((A.X + B.X) / 2 / C) - W / 2 + .5) * C, (FMath::RoundToDouble((A.Y + B.Y) / 2 / C) - H / 2 + .5) * C); auto Pos = [&](int32 i) { return FVector2D(Org.X + C * (i % W), Org.Y + C * (i / W)); }; if (FMath::Abs(A.X - B.X) > W * C - 6000 || FMath::Abs(A.Y - B.Y) > H * C - 6000) return false;
	static thread_local TArray<uint8> Shut; Shut.Init(0, N * 2); for (auto& X : Blocks) if (X.High > Crushable) { const int32 x0 = FMath::Max(0, FMath::CeilToInt32((X.C.X - 4500 - Org.X) / C)), x1 = FMath::Min(W - 1, FMath::FloorToInt32((X.C.X + 4500 - Org.X) / C)), y0 = FMath::Max(0, FMath::CeilToInt32((X.C.Y - 4500 - Org.Y) / C)), y1 = FMath::Min(H - 1, FMath::FloorToInt32((X.C.Y + 4500 - Org.Y) / C)); for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) for (int32 k = 0; k < 2; ++k) if (uint8& Z = Shut[(y * W + x) * 2 + k]; !Z && CityOverlap(HullBlock({Pos(y * W + x), k * 90.f}, 45), X)) Z = 1; }
	auto Near = [&](const FVector2D& P) { int32 Best = -1; double Bd = 1e18; for (int32 i = 0; i < N; ++i) if (!Shut[i * 2] || !Shut[i * 2 + 1]) if (const double d = FVector2D::DistSquared(P, Pos(i)); d < Bd) { Bd = d; Best = i; } return Best; };
	const int32 S = Near(A), G = Near(B); if (S < 0 || G < 0) return false; TArray<float> Cost; Cost.Init(1e9f, N * 2); TArray<int32> From; From.Init(-1, N * 2); struct FQ { float F; int32 S; bool operator<(const FQ& o) const { return F < o.F; } }; TArray<FQ> Q; auto Guess = [&](int32 i) { const FVector2D D = Pos(i) - Pos(G); return float(FMath::Abs(D.X) + FMath::Abs(D.Y)); };
	for (int32 k = 0; k < 2; ++k) if (!Shut[S * 2 + k]) { Cost[S * 2 + k] = 0; Q.HeapPush({Guess(S), S * 2 + k}); } int32 End = -1;
	while (Q.Num())
	{
		FQ T; Q.HeapPop(T, EAllowShrinking::No); const int32 i = T.S / 2, k = T.S % 2; if (i == G) { End = T.S; break; } if (T.F > Cost[T.S] + Guess(i) + .5f) continue; auto Try = [&](int32 n, float c) { if (Shut[n]) return; if (const float v = Cost[T.S] + c; v < Cost[n]) { Cost[n] = v; From[n] = T.S; Q.HeapPush({v + Guess(n / 2), n}); } };
		bool bTurn = true; for (float a : {25.f, 45.f, 65.f}) for (auto& X : Blocks) if (bTurn && X.High > Crushable && FMath::Abs(X.C.X - Pos(i).X) < 4500 && FMath::Abs(X.C.Y - Pos(i).Y) < 4500 && CityOverlap(HullBlock({Pos(i), a}, 45), X)) bTurn = false; if (bTurn) Try(i * 2 + 1 - k, 900);
		if (k == 0) { if (i % W > 0) Try((i - 1) * 2, C); if (i % W < W - 1) Try((i + 1) * 2, C); } else { if (i / W > 0) Try((i - W) * 2 + 1, C); if (i / W < H - 1) Try((i + W) * 2 + 1, C); }
	}
	if (End < 0) return false; TArray<FVector2D> P; for (int32 s = End; s >= 0; s = From[s]) if (!P.Num() || P.Last() != Pos(s / 2)) P.Add(Pos(s / 2)); Algo::Reverse(P); P.Add(B);
	// Cut the corners that can be cut.
	FVector2D At = A; float Yaw = Yaw0; for (int32 i = 0; i < P.Num();) { int32 j = P.Num() - 1; for (; j > i && !Swept(At, Yaw, P[j]); --j) {} const FVector2D D = P[j] - At; if (D.Size() > 200 || j == P.Num() - 1) { Out.Add(P[j]); if (D.Size() > 1) Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); At = P[j]; } i = j + 1; if (Out.Num() > 24) return false; }
	return Out.Num() > 0;
}
TArray<FCityStake> AWCCity::WayTo(const FCityStake& S) const
{
	TArray<FCityStake> R; const bool bOn = Route.Num() > Drive.Leg; const FVector2D A = bOn ? Route.Last().P : Drive.F.P; const float Yaw0 = bOn ? Route.Last().Yaw : Drive.F.Yaw; if (!bDetour || Swept(A, Yaw0, S.P)) { R.Add(S); return R; }
	// Asked every frame while a beacon is being held over the map, so remember the answer.
	const FVector2D Goal(FMath::GridSnap(S.P.X, 200.), FMath::GridSnap(S.P.Y, 200.)); if (FVector2D::Distance(A, WayFrom) > 60 || Goal != WayGoal) { WayFrom = A; WayGoal = Goal; if (!Plan(A, Yaw0, S.P, WayLast)) WayLast.Reset(); }
	for (int32 i = 0; i + 1 < WayLast.Num(); ++i) { const FVector2D D = WayLast[i + 1] - WayLast[i]; R.Add({WayLast[i], float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))), true}); } R.Add(S); return R;
}

// ---------------------------------------------------------------- guns
void AWCCity::Fire(FCityThing& T, const FVector& To, bool bFoe)
{
	float Mk = 1, Ny = 1; int32 Pc = 0; const int32 K0 = T.Kills; if (T.Make.On()) MakeShot(T, Mk, Pc, Ny);
	const GunDef& D = DefOf(T); const bool bBig = CityBig(T.Kind); if (bBig) { ++T.Shot; T.Rig.MuzzleY = T.Is(ECityThing::Twin) ? (T.Shot & 1 ? 27 : -27) : (T.Shot & 1 ? 24 : -24); T.Rig.MuzzleZ = T.Is(ECityThing::Twin) ? 0 : (T.Shot & 2 ? 19 : -19); } const FVector From = T.Rig.Muzzle(), Dir = (To - From + FMath::VRand() * 9).GetSafeNormal(); const bool bLine = T.Trigger == ECityTrigger::LineUp; const float Dm = float(D.damage) * (Rare(9) ? 1.25f : 1.f) * (1 + .4f * Level[2]) * (bLine ? 1.6f : 1) * kCityBarrels[T.Barrel].Damage * Mk;
	const int32 V = T.Pref && T.Fine >= 1 ? T.Pref : 0; if (V) --T.Fine; else --T.Mag; ++ShotsFired; T.Rig.Kick(); Noise(Ny * kRoundDefs[int(T.R)].noise * (bBig ? .035f : .10f) * (V == FCitySalvage::Signal && T.R == Round::R9mm ? .25f : 1));
	if (bFoe) { Fx->Tracer(From, To, WCA::RoundColor(T.R) * .4f + FLinearColor(1, .6f, .3f) * .6f, bBig ? 4.f : 2.4f); if (T.R == Round::R40mm) Fx->Explosion(To, bBig ? 200 : 130); else Fx->Casing(T.R, T.Rig.Pitch->GetComponentLocation(), FVector(Dir.Y, -Dir.X, .4) * 150, Body().DeckZ + (T.Spot >= 0 ? FCityUpstairs::Walk : 0)); Rigs->Shot(AWCRigs::Pirate, Dm * (bBig ? .6f : .8f) * FineOnRig(T.R, V), To); }
	else if (V)
	{
		FVector End; T.Kills += FireFine(T, V, From, To, Dir, Dm, D.range, End); Fx->Tracer(From, End, FCitySalvage::Tint(V) * 1.6f + FLinearColor(.25f, .2f, .15f), bBig ? 4.f : 3.f); if (T.R != Round::R40mm) Fx->Casing(T.R, T.Rig.Pitch->GetComponentLocation(), FVector(Dir.Y, -Dir.X, .4) * 150, Body().DeckZ + (T.Spot >= 0 ? FCityUpstairs::Walk : 0));
	}
	else if (T.R == Round::R40mm) { Fx->Explosion(To, bBig ? 380 : 260); T.Kills += Mobs->HitArea(To, bBig ? 470 : 330, Dm, bBig ? D.maxHits : 9); if (bBig) Fx->Tracer(From, To, FLinearColor(1, .45f, .2f), 5); }
	else
	{
		TArray<FCityHit> H; Mobs->HitRay(From, Dir, D.maxHits + (bLine ? 1 : 0) + Pc, Dm, H, 8); for (auto& h : H) { Fx->Blood(h.Point, Dir); T.Kills += h.bKilled; } if (H.Num()) Fx->Play(TEXT("Impact_Flesh"), 5, H[0].Point, .4f, .06f, 4000);
		if (T.Oddity == ECityOddity::Arc && H.Num()) { FVector P = H[0].Point; TArray<int32> Hit{H[0].I}; for (int32 k = 0; k < 3; ++k) { const int32 n = Mobs->Nearest(P, 420, Hit); if (n < 0) break; const FVector Q = Mobs->Chest(n); Fx->Beam(P, Q, FLinearColor(.35f, .75f, 1.f), 5, .16f); T.Kills += Mobs->Damage(n, Dm * .55f, P); P = Q; Hit.Add(n); } }
		Fx->Tracer(From, H.Num() ? H.Last().Point : From + Dir * FMath::Min(D.range, float(FVector::Dist(From, To)) + 300), WCA::RoundColor(T.R) * .4f + FLinearColor(1, .6f, .3f) * .6f, 2.4f);
		Fx->Casing(T.R, T.Rig.Pitch->GetComponentLocation(), FVector(Dir.Y, -Dir.X, .4) * 150, Body().DeckZ + (T.Spot >= 0 ? FCityUpstairs::Walk : 0));
	}
	static const TCHAR* S[] = {TEXT("Rifle_556"), TEXT("SMG_9mm"), TEXT("Shotgun"), TEXT("MachineGun_762"), TEXT("Heavy_50"), TEXT("Heavy_50")}; Fx->Flash(From, Dir, bBig ? 1.3f : T.R == Round::Slug ? .7f : .45f, true); Fx->Play(S[int(T.R)], T.R == Round::R9mm ? 3 : 4, From, .5f, .035f, 9000); T.Make.Hits += T.Kills - K0;
}

void AWCCity::Under(float Dt)
{
	// Four guns under the rim. They see what the ones on deck cannot: whoever is at the tracks or on the wall.
	for (FDown& D : Downs)
	{
		D.Cool -= Dt; D.Think -= Dt; const FVector Pin = Frame().Out(FVector(D.P.X, D.P.Y + FMath::Sign(D.P.Y) * 102, 295)); double& Bin = Bins[int(Round::R762)]; if (D.Mag < 1 && Bin >= 1) { const int32 n = FMath::Min(40, int32(Bin)); Bin -= n; D.Mag = n; D.Cool = .8f; }
		auto Fits = [&](int32 i) { if (!Mobs->Live(i)) return false; const FVector L = Frame().In(Mobs->Chest(i)); return L.Z < 470 && FMath::Abs(L.X - D.P.X) < 800 && L.Y * FMath::Sign(D.P.Y) > Ship::HalfW + 15; };
		if (D.Think <= 0 || !Fits(D.Target)) { D.Think = .2f; D.Target = -1; TArray<int32> No; for (int32 k = 0; k < 6; ++k) { const int32 i = Mobs->Nearest(Pin - FVector(0, 0, 120), 780, No); if (i < 0) break; if (Fits(i)) { D.Target = i; break; } No.Add(i); } }
		float WantA = 0, WantT = 0; FVector At = Pin; if (D.Target >= 0) { At = Mobs->Chest(D.Target); const FVector V = Frame().DirIn(At - Pin); WantA = Norm(float(FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X))) - D.Yaw); WantT = FMath::Min(100.f, float(FMath::RadiansToDegrees(FMath::Atan2(FVector2D(V).Size(), -V.Z)))); }
		D.Aim = Norm(D.Aim + FMath::Clamp(Norm(WantA - D.Aim), -300 * Dt, 300 * Dt)); D.Tilt = FMath::FInterpTo(D.Tilt, WantT, Dt, 9); if (D.Yoke) D.Yoke->SetRelativeRotation(FRotator(0, D.Aim, 0)); if (D.Gun) D.Gun->SetRelativeRotation(FRotator(D.Tilt, 0, 0));
		if (D.Target < 0 || D.Mag < 1 || D.Cool > 0 || FMath::Abs(Norm(WantA - D.Aim)) > 7 || FMath::Abs(WantT - D.Tilt) > 7) continue;
		D.Cool = .125f; --D.Mag; ++ShotsFired; Noise(.1f); const FVector Dir = (At - Pin).GetSafeNormal(), Mz = Pin + Dir * 128; Fx->Tracer(Mz, At, WCA::RoundColor(Round::R762) * .4f + FLinearColor(1, .6f, .3f) * .6f, 2.6f); Fx->Flash(Mz, Dir, .5f, true); Fx->Blood(At, Dir); Fx->Play(TEXT("MachineGun_762"), 4, Mz, .4f, .04f, 9000); D.Kills += Mobs->Damage(D.Target, 34 * (1 + .4f * Level[2]), Pin);
	}
}
FVector2D AWCCity::Source() { return CityLand::Source(); }
void AWCCity::ReadMark()
{
	if (Marks < 1) return; --Marks; const FVector2D V = Source() - Frame().P; const float Yw = float(FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X))); static const TCHAR* Lots[] = {TEXT("Stamped 5.56. It is not 5.56. It is warm, and it is not from the sun."), TEXT("The stamp says TRAINING ONLY. Somebody has crossed out ONLY."), TEXT("Same lot as the last one. The box said 9mm. The box was sure."), TEXT("Quality control initialled it twice. Different hands.")};
	const bool bSame = Bearings.ContainsByPredicate([&](const FBearing& B) { return FVector2D::Distance(B.From, Frame().P) < 5000; }); if (bSame) { ++Marks; if (Toast) Toast(TEXT("Same place, same bearing. Read it again fifty metres from here.")); return; }
	Bearings.Add({Frame().P, Yw}); Sound(TEXT("Unlock_Chime")); const int32 Deg = (FMath::RoundToInt32(Yw) + 360) % 360; if (Announce) Announce(FString::Printf(TEXT("LOT 7-118, BEARING %03d"), Deg), Lots[(Bearings.Num() - 1) % 4]);
	if (Bearings.Num() == 2) { bCrossed = true; if (Announce) Announce(TEXT("THE LINES CROSS"), TEXT("They are very nearly the same line. Seven kilometres, then. It will need to be a bigger ship.")); }
}
void AWCCity::Guns(float Dt)
{
	Under(Dt); TArray<FVector2D> Smith; for (auto& S : Things) if (S.Is(ECityThing::Gunsmith)) Smith.Add(S.P); const float Far = 1 + .2f * Perk(ECityThing::Signal) + (Tower.bOn ? .1f : 0);
	for (int32 i = 0; i < Things.Num(); ++i) { if (CityOddOf(Things[i].Kind) >= 0) Tend18(Things[i], i, Dt, Far); else Tend(Things[i], i, Dt, Far, Smith); } Shells(Dt); Hearts(Dt); for (auto& T : Upper) Tend(T, -1, Dt, Far * 1.1f, Smith);
}
void AWCCity::Tend(FCityThing& T, int32 i, float Dt, float Far, const TArray<FVector2D>& Smith)
{
	{
		T.Rig.Advance(Dt); const bool bBig = CityBig(T.Kind), bHigh = T.Spot >= 0; if (!T.Is(ECityThing::Gun) && !bBig) return; const GunDef& D = DefOf(T); T.Cool -= Dt; const float Range = D.range * (T.Oddity == ECityOddity::Glass ? 1.7f : 1.f) * Far * kCityBarrels[T.Barrel].Range * T.Sum.Range; const bool bM = T.Make.On(), bReady = !bM || MakeReady(T, Dt), bSwaps = bM && !T.Sum.bLive; const FCityWork& W = T.Sum; const int32 Cap = bM ? W.Mag : D.magazine; const float Tq = (bBig ? 75 : bM ? W.Turn : 260) * Dt;
		if (T.Reload > 0 && (T.Reload -= Dt) <= 0) { if (bM && T.N >= 1 && T.Mag < Cap) { const int32 n = FMath::Min(Cap - T.Mag, FMath::FloorToInt32(T.N)); T.Mag += n; T.N -= n; } if (const int32 h = HopperFor(i); h >= 0 && T.Mag < Cap) { const int32 n = FMath::Min(Cap - T.Mag, FMath::FloorToInt32(Things[h].N)); T.Mag += n; Things[h].N -= n; } }
		if (T.Mag < Cap && T.Reload <= 0 && T.N >= 1 && !bSwaps) { const int32 n = FMath::Min(Cap - T.Mag, FMath::FloorToInt32(T.N)); T.Mag += n; T.N -= n; }
		// A stick or a drum comes off empty and goes back on full. Not for the sake of three rounds, though.
		if (bSwaps) { if (const int32 h = HopperFor(i); T.Mag <= 0 && T.Reload <= 0 && (T.N >= 15 || (T.Idle > 2 && T.N >= 1) || (h >= 0 && Things[h].N >= 1))) T.Reload = W.Swap; }
		else if (T.Mag <= Cap / 8 && T.Reload <= 0) if (const int32 h = HopperFor(i); h >= 0 && Things[h].N >= 1) T.Reload = T.Mag > 0 ? .3f : 1.1f;
		const bool bFine = T.Pref && T.Fine >= 1; T.bDry = !bFine && (T.bOnly || (T.Mag <= 0 && T.Reload <= 0)); const FVector Eye = Frame().Out(FVector(T.P, Body().DeckZ + (bBig ? BigEye : bHigh ? FCityUpstairs::Seat + 185 : 185)));
		// From upstairs you cannot shoot down through your own floor: over the outer rail steeply, back over the ship hardly at all.
		auto Floor = [&](const FVector& P) { if (!bHigh) return false; const FVector V = P - Eye; const double Out = Frame().DirIn(V).Y * FMath::Sign(T.P.Y); return V.Rotation().Pitch < (Out > .4 * V.Size2D() ? -50 : -22); };
		if ((T.Think -= Dt) <= 0 || !Mobs->Live(T.Target)) { T.Think = .22f + Rng.FRand() * .12f; auto Clear = [&](const FVector& P) { if (bBig) if (const double a = (P - Eye).Rotation().Pitch; a < BigLow || a > BigHigh) return false; return !Floor(P) && ClearShot(Eye, P, i); }; const int32 Old = T.Target; int32 Own = -1; if (bM && !T.bDry && !T.bHush) Own = MakePick(T, Eye, Range, Clear); T.Target = T.bDry || T.bHush ? -1 : Own >= 0 ? Own : Mobs->Find(Eye, Range, T.Seed, Clear); if (bM && T.Target != Old && T.Target >= 0) { T.Settle = W.Settle * (W.bSweep ? .5f : 1) + (T.Idle > 1.2f ? W.Wind : 0); T.HeldT = 0; if (W.Wind > 0) T.Rig.SpinRate = 1; } }
		FVector Fp = Eye; if ((T.FoeIn -= Dt) <= 0) { T.FoeIn = .4f + Rng.FRand() * .2f; T.bFoe = Rigs && !T.bDry && !T.bHush && Rigs->Foe(T.Seed, Fp) && FVector::Dist(Eye, Fp) < Range && (!bBig || (Fp - Eye).Rotation().Pitch > BigLow) && !Floor(Fp) && ClearShot(Eye, Fp, i, Rigs->FoeWall()); }
		// The visitors come first, except for the guns that were built for something bigger.
		const bool bFoe = T.bFoe && (bBig || !Mobs->Live(T.Target)) && Rigs->Foe(T.Seed, Fp); const bool bT = bFoe || Mobs->Live(T.Target); float WantY = T.Aim, WantP = 0; FVector At = Eye; if (bT) { At = bFoe ? Fp : Mobs->Chest(T.Target); const FRotator R = (At - Eye).Rotation(); WantY = Norm(float(R.Yaw) - Frame().Yaw - T.Yaw); WantP = float(R.Pitch); }
		T.Aim = Norm(T.Aim + FMath::Clamp(Norm(WantY - T.Aim), -Tq, Tq)); T.Pitch = FMath::FInterpTo(T.Pitch, bBig ? FMath::Clamp(WantP, BigLow, BigHigh) : WantP, Dt, bBig ? 5 : 9); T.Rig.Aim(T.Aim, T.Pitch);
		if (bM && bT && FMath::Abs(Norm(WantY - T.Aim)) <= 4) { T.Settle -= Dt; T.HeldT += Dt; }
		if (!bT || (!bFine && (T.bOnly || T.Mag <= 0)) || T.Cool > 0 || FMath::Abs(Norm(WantY - T.Aim)) > 4 || !bReady || (bM && (T.Settle > 0 || (bSwaps && T.Reload > 0)))) return;
		if (!bFoe && T.Trigger == ECityTrigger::LineUp && FVector::Dist(At, Eye) > 1100 && Mobs->CountRay(Eye, (At - Eye).GetSafeNormal(), 24, Range) < 2) return;
		double Rate = D.shotsPerSec * (1 + .12 * Level[2]) * (T.Oddity == ECityOddity::Arc ? .6 : T.Oddity == ECityOddity::Glass ? .8 : 1) * kCityBarrels[T.Barrel].Rate * W.Rate * (bM && T.HeldT > 1 ? W.Held : 1); for (auto& S : Smith) if (FVector2D::Distance(S, T.P) < SmithR) { Rate *= 1 + .25 * (Bolted(S) ? 1.5 : 1); break; }
		if (T.Trigger == ECityTrigger::TwoBeat) { T.Burst = T.Burst > 0 ? 0 : 1; T.Cool = float((T.Burst > 0 ? .25 : 1.35) / Rate); } else T.Cool = float(1 / Rate); if (bM && W.Burst > 1) { if (T.Left <= 0) T.Left = W.Burst; --T.Left; T.Cool = float((T.Left > 0 ? .6 : W.Burst - .6 * (W.Burst - 1)) / Rate); }
		Fire(T, At, bFoe); if (bM && W.Burst > 1 && T.Left <= 0 && W.bSweep) { T.Seed = Rng.FRand() * 10; T.Target = -1; T.Think = 0; }
	}
}

// ---------------------------------------------------------------- what it looks like
void AWCCity::Toss(Round R, const FVector& A, const FVector& B, float Sec, float Arc) { if (Flights.Num() < 260) Flights.Add({R, A, B, 0, Sec, Arc}); }
static bool Along(const TArray<FVector>& L, double s, FVector& P, FVector& D)
{
	for (int32 i = 1; i < L.Num(); ++i) { const double n = FVector::Dist(L[i], L[i - 1]); D = (L[i] - L[i - 1]).GetSafeNormal(); if (s <= n) { P = L[i - 1] + D * s; return true; } s -= n; }
	return false;
}
void AWCCity::Draw(float Dt)
{
	SetActorLocationAndRotation(FVector(Drive.F.P, 0), FRotator(0, Drive.F.Yaw, 0)); const bool bWork = Drive.V > 2 && !bShoesUp; Tracks(); ShoeUp = FMath::FInterpTo(ShoeUp, bWork ? 0.f : 1.f, Dt, 1.6f);
	for (auto& S : Shoes) S->SetRelativeRotation(FRotator(ShoeUp * 24 + (bWork ? FMath::Sin(float(Time) * 9 + float(S->GetRelativeLocation().Y)) * .5f : 0), 0, 0));
	for (auto& P : RoundPool) P.Begin(); BeltT += Dt * 140; const float DZ = Body().DeckZ; const FTransform W(FRotator(0, Drive.F.Yaw, 0), FVector(Drive.F.P, 0)); static const float Sz[] = {2.1f, 2.4f, 1.9f, 1.9f, 1.4f, 1.6f, 1.5f, 2.f}; FVector P, D;
	// Intake belts carry whatever the road is made of; feed belts carry one thing only.
	for (int32 s = 0; s < 3; ++s)
	{
		if (!TrunkLine[s].Num()) continue; const TArray<FVector>& L = TrunkLine[s]; const float Half = s == 2 ? 13.f : 31.f; const float Full = FMath::Clamp(Intake / 60, 0.f, 1.f); auto& Sl = TrunkRide[s]; if (!Sl.Num()) { Sl.Init(-1, 180); TrunkR[s].Init(-1, 180); }
		if (Full < .03f) { for (int32& k : Sl) k = -1; continue; } double Len = 0; for (int32 i = 1; i < L.Num(); ++i) Len += FVector::Dist(L[i], L[i - 1]);
		for (int32 i = 0; i < 180; ++i)
		{
			const uint32 h = uint32(i + 1) * 2654435761u + s * 7919u; if ((h >> 8 & 255) > Full * 255 || !Along(L, FMath::Fmod(i * Len / 180 + BeltT * 1.6, Len), P, D)) { Sl[i] = -1; continue; }
			float u = (h & 255) / 255.f; int32 r = 0; for (; r < 7 && (u -= AWCField::Mix(bInBank ? 1 : 0, AWCField::Rich(Frame().P))[r]) > 0; ++r) {} if (TrunkR[s][i] != r) { TrunkR[s][i] = r; Sl[i] = -1; } RoundPool[r].Add(Sl[i], FTransform(FRotator(0, h % 360, 0), P + FVector(-D.Y, D.X, 0) * ((float(h >> 16 & 63) / 31.5f - 1) * Half), FVector(Sz[r] * 1.2f)) * W);
		}
	}
	Crane.Heap(RoundPool, W); Line.Draw(RoundPool, W, Dt); Attic.Draw(RoundPool, W);
	for (int32 i = Flights.Num() - 1; i >= 0; --i) { FFlight& f = Flights[i]; f.T += Dt; const float a = f.T / f.Dur; if (a >= 1) { Flights.RemoveAtSwap(i, EAllowShrinking::No); continue; } RoundPool[int(f.R)].Add(f.Slot, FTransform(FRotator(a * 700, a * 300, 0), FMath::Lerp(f.A, f.B, a) + FVector(0, 0, FMath::Sin(a * PI) * f.Arc), FVector(Sz[int(f.R)])) * W); }
	for (auto& Q : RoundPool) Q.End();
	if ((HeapIn -= Dt) <= 0) { HeapIn = .3f; Heaps(); }
}
void AWCCity::Tracks()
{
	// Each side turns by the ground it has covered, so the links on the floor stand still while the ship rolls over them.
	if (!LinkSet) return; const FCityFrame& F = Drive.F; const bool bFirst = !bTread; if (!bTread) { TreadF = F; bTread = true; } const FVector D = F.In(FVector(TreadF.P, 0)); const float Turned = FMath::DegreesToRadians(Norm(F.Yaw - TreadF.Yaw)); TreadF = F;
	const double Fwd = FMath::Clamp(-D.X, -200., 200.); for (int32 s = 0; s < 2; ++s) Tread[s] = FMath::Fmod(Tread[s] + Fwd + (s ? -1 : 1) * Turned * Ship::BogieY, Ship::LinkLoop * 1000.); if (!bFirst && FMath::Abs(Fwd) < .01 && FMath::Abs(Turned) < 1e-5) return;
	const bool bCube = !WCA::Mesh(TEXT("BW_Link")); using namespace Ship; int32 n = 0, w = 0, m = 0;
	TArray<float, TInlineAllocator<3>> Units = {-BogieX, BogieX}; if (bBig) Units.Add(0);
	for (float X : Units) for (int32 s = 0; s < 2; ++s)
	{
		const float Y = s ? BogieY : -BogieY; const double T = Tread[s];
		for (int32 k = 0; k < Links; ++k)
		{
			// Along the floor backwards, up round the rear wheel, forward over the top, down round the front.
			double a = FMath::Fmod(k * double(LinkLoop) / Links + T, double(LinkLoop)); if (a < 0) a += LinkLoop; FVector P; float Tilt; constexpr double Str = 2 * LinkHalf, Arc = PI * LinkR;
			if (a < Str) { P = FVector(LinkHalf - a, 0, 150 - LinkR); Tilt = 180; } else if ((a -= Str) < Arc) { const double q = a / LinkR; P = FVector(-LinkHalf - FMath::Sin(q) * LinkR, 0, 150 - FMath::Cos(q) * LinkR); Tilt = 180 - FMath::RadiansToDegrees(q); } else if ((a -= Arc) < Str) { P = FVector(-LinkHalf + a, 0, 150 + LinkR); Tilt = 0; } else { a -= Str; const double q = a / LinkR; P = FVector(LinkHalf + FMath::Sin(q) * LinkR, 0, 150 + FMath::Cos(q) * LinkR); Tilt = -FMath::RadiansToDegrees(q); }
			LinkT[n++] = FTransform(FRotator(Tilt, 0, 0), P + FVector(X, Y, 0), bCube ? FVector(.47f, 1.5f, .12f) : FVector::OneVector);
		}
		const float Spin = float(FMath::Fmod(FMath::RadiansToDegrees(T / LinkR), 360.)), Small = float(FMath::Fmod(FMath::RadiansToDegrees(T / SmallR), 360.));
		for (float x : {-LinkHalf, LinkHalf}) BigT[w++] = FTransform(FRotator(-Spin, 0, 0), FVector(X + x, Y, 150), bCube ? FVector(1.7f, .9f, 1.7f) : FVector::OneVector);
		for (float z : SmallZ) SmallT[m++] = FTransform(FRotator(-Small, 0, 0), FVector(X, Y, z), bCube ? FVector(.6f, .9f, .6f) : FVector::OneVector);
	}
	if (Tier > 1) for (int32 s = 0; s < 2; ++s)
	{
		// The long ones. They are further out, so in a turn they cover more ground.
		const float Y = s ? CrawlY : -CrawlY; double& T = CrawlT[s]; T = FMath::Fmod(T + Fwd + (s ? -1 : 1) * Turned * CrawlY, CrawlLoop * 1000.); constexpr double Str = 2 * CrawlA, Arc = PI * LinkR; constexpr float Zc = 150.3f;
		for (int32 k = 0; k < CrawlLinks; ++k)
		{
			double a = FMath::Fmod(k * CrawlLoop / CrawlLinks + T, CrawlLoop); if (a < 0) a += CrawlLoop; FVector P; float Tilt;
			if (a < Str) { P = FVector(CrawlA - a, 0, Zc - LinkR); Tilt = 180; } else if ((a -= Str) < Arc) { const double q = a / LinkR; P = FVector(-CrawlA - FMath::Sin(q) * LinkR, 0, Zc - FMath::Cos(q) * LinkR); Tilt = 180 - FMath::RadiansToDegrees(q); } else if ((a -= Arc) < Str) { P = FVector(-CrawlA + a, 0, Zc + LinkR); Tilt = 0; } else { a -= Str; const double q = a / LinkR; P = FVector(CrawlA + FMath::Sin(q) * LinkR, 0, Zc + FMath::Cos(q) * LinkR); Tilt = -FMath::RadiansToDegrees(q); }
			LinkT[n++] = FTransform(FRotator(Tilt, 0, 0), P + FVector(0, Y, 0));
		}
		const float Spin = float(FMath::Fmod(FMath::RadiansToDegrees(T / LinkR), 360.)), Small = float(FMath::Fmod(FMath::RadiansToDegrees(T / SmallR), 360.)); for (double x : {-CrawlA, CrawlA}) BigT[w++] = FTransform(FRotator(-Spin, 0, 0), FVector(x, Y, Zc));
		for (int32 i = 0; i < 28; ++i) SmallT[m++] = FTransform(FRotator(-Small, 0, 0), FVector((i - 13.5) * 106.4, Y, 72.3)); for (int32 i = 0; i < 11; ++i) SmallT[m++] = FTransform(FRotator(Small, 0, 0), FVector((i - 5) * 266., Y, 228.3));
	}
	LinkSet->BatchUpdateInstancesTransforms(0, LinkT, false, true, false); BigSet->BatchUpdateInstancesTransforms(0, BigT, false, true, false); SmallSet->BatchUpdateInstancesTransforms(0, SmallT, false, true, false);
}
void AWCCity::Heaps()
{
	const float DZ = Body().DeckZ; static const float Sz[] = {1.9f, 2.3f, 1.7f, 1.7f, 1.2f};
	for (int32 k = 0; k < 5; ++k)
	{
		const double n = Bins[int(BinRound(k))]; const int32 Want = n < 1 ? 0 : FMath::Clamp(int32(20 + 200 * FMath::Sqrt(n / 4000)), 1, 220); if (Want == BinShown[k]) continue; FRandomStream R(k * 91 + 5);
		for (int32 i = 0; i < 220; ++i)
		{
			const float X = R.FRandRange(-35.f, 35.f), Y = R.FRandRange(-35.f, 35.f), Pi = R.FRandRange(-25.f, 25.f), Ya = R.FRandRange(0.f, 360.f), a = i / 220.f; if ((i < Want) == (i < BinShown[k])) continue;
			BinSets[k]->UpdateInstanceTransform(i, i < Want ? FTransform(FRotator(Pi, Ya, 0), FVector(BinAt(k).X + X, BinAt(k).Y + Y, DZ + 37 + a * 62 + (1 - (X * X + Y * Y) / 2450) * 14 * a), FVector(Sz[k] * 1.25f)) : GNo, false, false, true);
		}
		BinShown[k] = Want; BinSets[k]->MarkRenderStateDirty();
	}
	const float f = FMath::Clamp(float(InTray() / TrayMax()), 0.f, 1.f); FRandomStream Tr(3); for (int32 i = 0; i < 26; ++i) { const int32 Row = i / 10; const float In = Row * 12.f, X = Tr.FRandRange(-33.f + In, 33.f - In), Y = (i % 10 - 4.5f) * (23 - Row * 5), Ya = Tr.FRandRange(0.f, 360.f), Z = Tr.FRandRange(-3.f, 3.f); TrayMix->UpdateInstanceTransform(i, f > .004f ? FTransform(FRotator(0, Ya, 0), FVector(Ship::DepotX + 160 + X, Y, DZ + 58 + FMath::Min(1.f, f * 1.6f) * 34 + Row * f * 17 + Z), FVector(.52f)) : GNo, false, i == 25, true); }
	for (auto& T : Things) if (T.Is(ECityThing::Hopper) && T.R != Round::Count && T.Parts.Num())
	{
		if (!T.Heap) { T.Heap = WCA::AddInstanced(this, T.Parts[0], WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(T.R)), false, false); T.Heap->SetHasPerInstancePrevTransforms(false); TArray<FTransform> H; H.Init(GNo, 160); T.Heap->AddInstances(H, false, false, false); T.HeapN = 0; }
		const int32 Want = T.N < 1 ? 0 : FMath::Clamp(int32(T.N * .4), 6, 160); if (Want == T.HeapN) continue; FRandomStream R(9);
		for (int32 i = 0; i < 160; ++i) { const float X = R.FRandRange(-55.f, 55.f), Y = R.FRandRange(-55.f, 55.f), Pi = R.FRandRange(-20.f, 20.f), Ya = R.FRandRange(0.f, 360.f); if ((i < Want) != (i < T.HeapN)) T.Heap->UpdateInstanceTransform(i, i < Want ? FTransform(FRotator(Pi, Ya, 0), FVector(X, Y, 74 + i / 160.f * 34), FVector(2.2f)) : GNo, false, false, true); }
		T.HeapN = Want; T.Heap->MarkRenderStateDirty();
	}
}

void AWCCity::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_Advance);
	Time += Dt; if (Lock > 0) Lock -= Dt; Heat = FMath::Max(0.f, Heat - Dt * (1.1f + Heat * .022f)); const float Mend = 1 + 3 * Perk(ECityThing::Welder); if (Lock <= 0) HouseHP = FMath::Min(HouseMax(), HouseHP + Dt * 2.5f); for (auto& T : Things) if (T.Is(ECityThing::Panel)) T.HP = FMath::Min(PanelMax(), T.HP + Dt * 1.5f * Mend);
	Works(Dt); Tower.Advance(Dt); Attic.Advance(Dt); Crane.Advance(Dt); Drone.Advance(Dt); ShowPlots(); Roll(Dt); Scoop(Dt); Sort(Dt); Feed(Dt); Guns(Dt); FlySkiff(Dt); Orders.Advance(Dt); if (Sorted >= NextMark) { NextMark += 9000; ++Marks; Sound(TEXT("Unlock_Chime")); if (Toast) Toast(TEXT("One round in the tray is warm, and belongs in no bin. It has been put on the bench.")); } Ladder(Dt); for (auto& L : BackLamps) L->SetVisibility(Drive.V < -5); Draw(Dt); Train.Advance(Dt); if (Drive.V > 5) Fx->Play(TEXT("Wall_Hit"), 3, Frame().Out(FVector(900 + Ship::Sx, 0, 100)), .10f, .55f, 5000);
}

// ---------------------------------------------------------------- requisitions
void AWCCity::BuildShop()
{
	Repaint(); Shop.Reset(); auto Yes = [] { return true; };
	{
		FCityShopItem I; I.Column = 4; I.Shown = Yes; I.Name = [] { return FString(TEXT("Mix your own")); }; I.Note = [] { return FString(TEXT("Any color, three coats, no charge. There are more liveries in there too")); }; I.Price = [this] { return Paint.Which() < 0 ? FString(TEXT("On now")) : FString(TEXT("Free")); }; I.Can = Yes; I.Buy = [this] { bPaintAsk = true; }; Shop.Add(I);
		for (int32 i : {0, 1, 2, 3, 5, 7, 9, 11, 13}) { I.Name = [i] { return FString(FCityPaint::LiveryName(i)); }; I.Note = [i] { return FString(FCityPaint::LiveryNote(i)); }; I.Price = [this, i] { return Paint.Which() == i ? FString(TEXT("On now")) : FString(TEXT("Free")); }; I.Can = [this, i] { return Paint.Which() != i; }; I.Buy = [this, i] { Paint = FCityPaint::Livery(i); Repaint(); }; Shop.Add(I); }
	}
	{
		FCityShopItem I; I.Column = 2; I.Shown = Yes; I.Can = Yes; I.Name = [] { return FString(TEXT("The truck")); }; I.Note = [] { return FString(TEXT("Frame, cab, motor, bed, wheels, and whatever you can hang off it")); }; I.Price = [] { return FString(TEXT("[T] in the cab")); }; I.Buy = [this] { PanelAsk = 1; }; Shop.Add(I);
		I.Name = [] { return FString(TEXT("Wardrobe")); }; I.Note = [] { return FString(TEXT("What you have found and are willing to wear")); }; I.Price = [] { return FString(TEXT("[K]")); }; I.Buy = [this] { PanelAsk = 2; }; Shop.Add(I);
	}
	auto Lvl = [&](int32 Col, int32 k, int32 Max, double Cost, double Grow, int32 Xp0, const TCHAR* N, const TCHAR* Note)
	{
		auto C = [=, this] { return Cost * FMath::Pow(Grow, double(Level[k])); }; auto X = [=, this] { return double(Xp0) * Level[k] * (Level[k] + 1) / 2; }; FCityShopItem I; I.Column = Col; I.Shown = Yes;
		I.Name = [=, this] { return FString::Printf(TEXT("%s  %d/%d"), N, Level[k], Max); }; I.Note = [=] { return FString(Note); }; I.Price = [=, this] { return Level[k] >= Max ? FString(TEXT("Fitted")) : Xp < X() ? FText::AsNumber(int64(X())).ToString() + TEXT(" XP") : Cash(C()); }; I.Can = [=, this] { return Level[k] < Max && Xp >= X() && Money >= C(); };
		I.Buy = [=, this] { Money -= C(); ++Level[k]; if (k == 3) HouseHP = HouseMax(); if (k == 5) FuelMax = FMath::Max(FuelMax, TankAt(Level[5]) + (Rare(3) ? 200000 : 0)); if (k == 2) { for (auto& T : Things) if (T.Is(ECityThing::Gun)) { DropParts(T); MakeParts(T, RootComponent, false); } for (auto& T : Upper) { DropParts(T); MakeParts(T, RootComponent, false); } } }; Shop.Add(I);
	};
	auto Item = [&](int32 Col, const FString& N, const TCHAR* Note, double Cost, int32 NeedXp, TFunction<bool()> Show, TFunction<void()> Do)
	{
		FCityShopItem I; I.Column = Col; I.Shown = Show; I.Name = [=] { return N; }; I.Note = [=] { return FString(Note); }; I.Price = [=, this] { return Xp < NeedXp ? FText::AsNumber(NeedXp).ToString() + TEXT(" XP") : Cash(Cost); }; I.Can = [=, this] { return Money >= Cost && Xp >= NeedXp; }; I.Buy = [=, this] { Money -= Cost; Do(); }; Shop.Add(I);
	};
	Lvl(0, 0, 6, 220, 1.7, 900, TEXT("Sorting machine"), TEXT("Sorts half as fast again")); Lvl(0, 1, 4, 320, 1.8, 1500, TEXT("Scoop motors"), TEXT("Bigger bites, faster city")); Lvl(0, 3, 4, 260, 1.8, 1200, TEXT("Armour"), TEXT("Tougher panels and control house")); Lvl(0, 5, 5, 300, 1.6, 1000, TEXT("Fuel tank"), TEXT("Further between drums. Six kilometres when it is all fitted"));
	{
		FCityShopItem I; I.Column = 0; I.Shown = [this] { return !bCore; }; I.Name = [] { return FString(TEXT("Fuel drum, delivered")); }; I.Note = [] { return FString(TEXT("One leg. The courier charges for carriage")); }; I.Price = [this] { return Fuel > FuelMax - 100 ? FString(TEXT("Tank full")) : Fuel <= 0 && Money < 260 ? FString(TEXT("On account")) : Cash(260); };
		I.Can = [this] { return Fuel <= FuelMax - 100 && (Money >= 260 || Fuel <= 0); }; I.Buy = [this] { Money = FMath::Max(0., Money - 260); GiveFuel(FuelLeg); }; Shop.Add(I);
	}
	for (int32 k = 0; k < 15; ++k)
	{
		// Nobody sells these. They are only on the list once they are on the ship.
		FCityShopItem I; I.Column = 0; I.Shown = [this, k] { return Rare(k); }; I.Name = [k] { return FString(FCityTruck::Find(128 + k).Name); }; I.Note = [k] { return FString(FCityTruck::Find(128 + k).Does); }; I.Price = [k] { return FString(k < 12 ? TEXT("Found, fitted") : TEXT("Found, yours to place")); }; I.Can = [] { return false; }; I.Buy = [] {}; Shop.Add(I);
	}
	static const double GC[] = {240, 200, 280, 700, 1900}; static const int32 GXp[] = {0, 0, 0, 1500, 9000}; static const TCHAR* GN[] = {TEXT("Long, steady, one at a time"), TEXT("Quick and quiet, short reach"), TEXT("Goes through three of them"), TEXT("A machine gun with nobody behind it"), TEXT("Through people and their plans")};
	for (int32 r = 0; r < 5; ++r) Item(1, WCA::RoundName(Round(r)).ToString() + TEXT(" turret"), GN[r], GC[r], GXp[r], [this, r] { return Known[r]; }, [this, r] { ++SpareGun[r]; });
	{
		FCityShopItem I; I.Column = 1; I.Shown = [this] { return Known[int(Round::R762)]; }; I.Name = [] { return FString(TEXT("Open frame, 7.62")); }; I.Note = [] { return FString(TEXT("A gun you put together yourself, and never have to finish. Stand it up, look at it, press E")); };
		I.Price = [this] { return !Frames ? FString(TEXT("Issued free")) : FString(TEXT("$150, 17 steel")); }; I.Can = [this] { return !Frames || (Money >= 150 && Salv.Steel >= 17); }; I.Buy = [this] { if (Frames) { Money -= 150; Salv.Steel -= 17; } IssueFrame(); }; Shop.Add(I);
	}
	Item(1, TEXT("Four-barrel station"), TEXT("Quad .50. Stands on a plot, reaches a hundred metres"), 3200, 14000, [this] { return Orders.Done[int(ECityOrder::Quad)]; }, [this] { ++Spare[int(ECityThing::Quad)]; }); Item(1, TEXT("Twin forty station"), TEXT("Twin 40 mm. Stands on a plot, empties a street corner"), 4200, 20000, [this] { return Orders.Done[int(ECityOrder::Twin)]; }, [this] { ++Spare[int(ECityThing::Twin)]; });
	for (int32 k = 0; k < 15; ++k)
	{
		// The last three are not for sale. Nobody who had one would part with it.
		const FCityOddDef& D = kCityOdds[k]; const ECityThing K = ECityThing(int32(ECityThing::Sidestep) + k); Item(1, kCityThings[int(K)].Name, D.Note, D.Cost, D.Xp, [this, k] { const FCityOddDef& Q = kCityOdds[k]; return (Q.R == Round::Count || Q.R == Round::Junk || Known[int(Q.R)]) && (!Q.bPlot || Plots.Num() > 0); }, [this, K] { ++Spare[int(K)]; });
	}
	Item(1, TEXT("Press hall"), TEXT("Two plots. Presses surplus and junk into what you are short of"), 6000, 0, [this] { return Orders.Done[int(ECityOrder::Works)]; }, [this] { ++Spare[int(ECityThing::Press)]; }); Item(1, TEXT("Assembly shop"), TEXT("One plot. Builds a turret with the barrel, trigger and muzzle you ask for"), 4500, 0, [this] { return Orders.Done[int(ECityOrder::Works)]; }, [this] { ++Spare[int(ECityThing::Assembly)]; });
	Lvl(0, 7, 3, 520, 1.8, 2600, TEXT("Crane bucket"), TEXT("Wider jaws, then a quicker winch, then a heaped load")); Shop.Last().Shown = [this] { return Crane.bOn; };
	Lvl(1, 2, 4, 380, 1.8, 2000, TEXT("Turret works"), TEXT("Every turret hits harder and fires faster"));
	Item(2, TEXT("Armour panel"), TEXT("Three metres. Put it at any angle"), 60, 0, Yes, [this] { ++Spare[int(ECityThing::Panel)]; }); Item(2, TEXT("Ammo hopper"), TEXT("Feeds matching guns within six and a half metres"), 110, 0, Yes, [this] { ++Spare[int(ECityThing::Hopper)]; }); Item(2, TEXT("Belt, ten metres"), TEXT("Drag it where the rounds should go"), 45, 0, Yes, [this] { Spare[int(ECityThing::Belt)] += 10; }); Item(2, TEXT("Silo"), TEXT("Twelve thousand of one caliber, out of the courier's reach"), 900, 0, [this] { return bBulk; }, [this] { ++Spare[int(ECityThing::Silo)]; }); Item(2, TEXT("Edge belt, ten metres"), TEXT("Guns within three metres feed themselves from it"), 90, 0, [this] { return Line.EdgeKind > 0; }, [this] { Spare[int(ECityThing::Edge)] += 10; });
	Item(2, TEXT("Hand press"), TEXT("Turns plain rounds into File, Pin, Chalk and their relatives"), 220, 0, Yes, [this] { ++Spare[int(ECityThing::Jig)]; }); Item(2, TEXT("Return bin"), TEXT("Where salvage goes. Opens crates, cuts up spare armour"), 60, 0, Yes, [this] { ++Spare[int(ECityThing::Returns)]; });
	Item(2, TEXT("Caliber picker"), TEXT("Stands over a belt and takes one kind out of the mix"), 150, 0, Yes, [this] { ++Spare[int(ECityThing::Picker)]; }); Item(2, TEXT("Sale skip"), TEXT("Where a belt can end. What lands in it is counted and sold"), 90, 0, Yes, [this] { ++Spare[int(ECityThing::Skip)]; });
	Lvl(0, 6, 3, 420, 1.9, 2200, TEXT("Picker heads"), TEXT("Twice the hands on every picker")); Lvl(2, 4, 3, 300, 2.2, 1600, TEXT("Your own gun"), TEXT("The next one up in your caliber"));
	auto Has = [this](int32 k) { return [this, k] { return (Found >> k & 1) != 0; }; };
	Item(3, TEXT("Line-up trigger"), TEXT("Waits for two in a row, then hits harder"), 420, 0, Has(0), [this] { ++Triggers[1]; }); Item(3, TEXT("Two-beat trigger"), TEXT("Two quick shots, then a pause"), 320, 0, Has(1), [this] { ++Triggers[2]; });
	Item(3, TEXT("Arc coil"), TEXT("Hits jump to the next three. Slower"), 900, 0, Has(2), [this] { ++Oddities[1]; }); Item(3, TEXT("Long glass"), TEXT("Sees much further. A little slower"), 500, 0, Has(3), [this] { ++Oddities[2]; });
}
bool AWCCity::Buy(int32 i) { const bool b = Shop.IsValidIndex(i) && Shop[i].Shown() && Shop[i].Can(); if (b) Shop[i].Buy(); Fx->PlayUI(b ? TEXT("Purchase_Clunk") : TEXT("Error_Buzz"), b ? .5f : .2f); return b; }
