#include "City/CityRigs.h"
#include "City/CityLand.h"
#include "City/CityMobs.h"
#include "Game/WCFx.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
using namespace wc;

// Shared with the art: Docs/GUNS12-KIT.md.
namespace RigKit { constexpr double LinkA = 568.212404, LinkR = 110, LinkZ = 126, Pitch = 39, Loop = 76 * Pitch; constexpr int32 PerSide = 76; const FVector Mounts[2] = {FVector(470, 0, 628), FVector(-558, 0, 336)}; constexpr float Lane = 30; constexpr double Bx = CityLand::Bx; const FVector2D Stall(Bx + 8900, 2950); }
static float RigNorm(float A) { return FRotator::NormalizeAxis(A); }
static float RigBearing(const FVector2D& D) { return float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); }
struct FRigOffer { Round Give; double N; const TCHAR* Get; };
static const FRigOffer GOffers[AWCRigs::Offers] = {{Round::R762, 2500, TEXT("a crate of parts")}, {Round::R50, 900, TEXT("a full tank")}, {Round::R40mm, 250, TEXT("a bearing on the source")}, {Round::R9mm, 4000, TEXT("$260, cash")}, {Round::Slug, 1500, TEXT("a letter of safe passage")}};
static FString Num(double V) { return FText::AsNumber(int64(V)).ToString(); }

AWCRigs::AWCRigs() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Rng.Initialize(19); R.SetNum(2); }
void AWCRigs::Setup(AWCCity* C, AWCField* F, AWCMobs* M, AWCFx* X) { City = C; Field = F; Mobs = M; Fx = X; }
void AWCRigs::Say(const TCHAR* A, const TCHAR* B) { if (City->Announce) City->Announce(A, B); }

void AWCRigs::Build(int32 i)
{
	FCityRig& Q = R[i]; if (Q.Root) return; Q.Root = NewObject<USceneComponent>(this); Q.Root->SetupAttachment(RootComponent); Q.Root->RegisterComponent(); AddInstanceComponent(Q.Root); const FString Coat = i ? TEXT("RR_Pirate") : TEXT("RR_Guild");
	for (const FString& N : {FString(TEXT("RR_Hull")), Coat, Coat + TEXT("_Lens")}) if (WCA::Mesh(N)) WCA::AddMesh(this, Q.Root, N, FTransform::Identity); if (!WCA::Mesh(TEXT("RR_Hull"))) WCA::AddBox(this, Q.Root, FVector(0, 0, 300), FRotator::ZeroRotator, FVector(1500, 800, 500), i ? TEXT("M_Hazard") : TEXT("M_Metal"), true, false);
	for (int32 k = 0; k < 2; ++k)
	{
		auto* T = NewObject<USceneComponent>(this); T->SetupAttachment(Q.Root); T->SetRelativeLocation(RigKit::Mounts[k]); T->RegisterComponent(); AddInstanceComponent(T); if (WCA::Mesh(TEXT("RR_Turret"))) WCA::AddMesh(this, T, TEXT("RR_Turret"), FTransform::Identity); Q.Turrets.Add(T);
		auto* G = NewObject<USceneComponent>(this); G->SetupAttachment(T); G->SetRelativeLocation(FVector(0, 0, 82)); G->RegisterComponent(); AddInstanceComponent(G); if (WCA::Mesh(TEXT("RR_Turret_Gun"))) WCA::AddMesh(this, G, TEXT("RR_Turret_Gun"), FTransform::Identity); Q.Barrels.Add(G);
	}
	auto Set = [&](const TCHAR* N, int32 n) { auto* I = WCA::AddInstanced(this, Q.Root, WCA::Mesh(N), false, true); I->SetHasPerInstancePrevTransforms(false); TArray<FTransform> No; No.Init(FTransform::Identity, n); I->AddInstances(No, false, false, false); return I; };
	if (WCA::Mesh(TEXT("RR_Link"))) Q.Links = Set(TEXT("RR_Link"), RigKit::PerSide * 2); if (WCA::Mesh(TEXT("RR_Wheel"))) Q.Wheels = Set(TEXT("RR_Wheel"), 12);
	if (i && WCA::Mesh(TEXT("RR_Wreck"))) { Q.Hulk = WCA::AddMesh(this, RootComponent, TEXT("RR_Wreck"), FTransform::Identity); Q.Hulk->SetVisibility(false); }
}

// A new district has two neighbours in it. Early: the pirates do not wait behind the second barricade.
void AWCRigs::Arrive(bool bEarly)
{
	for (int32 i = 0; i < 2; ++i)
	{
		Build(i); FCityRig& Q = R[i]; Q.Mood = ERigMood::Parked; Q.HP = i ? MaxHP : 1; Q.V = 0; Q.T = 0; Q.Root->SetVisibility(true, true); if (Q.Hulk) { Q.Hulk->SetVisibility(false); Q.Hulk->SetWorldScale3D(FVector::OneVector); } Q.Aim[0] = 0; Q.Aim[1] = 180;
		Q.P = i == Guild ? FVector2D(RigKit::Bx + 10900, 2950) : bEarly ? FVector2D(RigKit::Bx + 10800, -3250) : FVector2D(RigKit::Bx + 31700, -2300); Q.Home = Q.P; Q.Goal = i == Guild ? RigKit::Stall : Q.P; Q.Yaw = 180; Q.Wall = City->AddWall(Q.Box()); Chew(Q, -800, 800); Sink(Q, -1); Wallop(Q); Draw(Q);
	}
	bRoam[0] = bRoam[1] = false; Berth = RigKit::Stall; Zone = bEarly ? FBox2D(FVector2D(RigKit::Bx + 3300, -3200), FVector2D(RigKit::Bx + 10900, 3200)) : FBox2D(FVector2D(RigKit::Bx + 23700, -3200), FVector2D(RigKit::Bx + 32300, 3200)); bZone = bEarly; Offer = 0; Deals = 0; bPaper = bMet = false; const int32 N[Offers] = {3, 2, 1, 3, 1}; for (int32 k = 0; k < Offers; ++k) { Left[k] = N[k]; Paid[k] = 0; } Shells.Reset();
}
bool AWCRigs::Roam(int32 i)
{
	// Only if the one we know is not busy with somebody, and only where it can get to you in a straight line. Rare, and it should stay that way.
	const FVector2D C = City->Frame().P; Build(i); FCityRig& Q = R[i]; if (Q.Here() && FVector2D::Distance(Q.P, C) < 70000) return false; if (Q.Wall < 0) Q.Wall = City->AddWall({FVector2D(-1e6, -1e6), FVector2D(1, 1), 0, 0}); const FCityRig Was = Q; const bool bWas = bRoam[i]; bRoam[i] = true;
	for (int32 k = 0; k < 60; ++k)
	{
		const FVector2D P = C + CityTurn(FVector2D(Rng.FRandRange(26000.f, 36000.f), 0), Rng.FRandRange(0.f, 360.f)); if (!CityLand::Open(P, 6000) || CityLand::ToRoad(P) > 1200 || Field->HeightAt(P.X, P.Y) > 200) continue; Q.P = P; Q.Yaw = RigBearing(C - P);
		FVector2D To = P; for (int32 j = 0; j < 24 && To == P; ++j) { const FVector2D T = FVector2D(City->Frame().Out(FVector(Rng.FRandRange(-900.f, i ? 3500.f : 900.f), (Rng.FRand() < .5f ? -1 : 1) * (Ship::HalfW + Rng.FRandRange(i ? 1900.f : 750.f, i ? 3800.f : 1700.f)), 0))); if (Clear(Q, T)) To = T; } if (To == P) continue;
		bRoam[i] = true; Q.Mood = ERigMood::Coming; Q.HP = i ? MaxHP : 1; Q.V = 0; Q.T = 0; Q.Goal = To; Q.GoalIn = 14; Q.Home = P; Q.Root->SetVisibility(true, true); if (Q.Hulk) { Q.Hulk->SetVisibility(false); Q.Hulk->SetWorldScale3D(FVector::OneVector); } Q.Aim[0] = 0; Q.Aim[1] = 180; Chew(Q, -800, 800); Sink(Q, -1); Wallop(Q); Draw(Q);
		if (i == Guild) { Berth = To; Offer = 0; const int32 N[Offers] = {2, 1, 1, 2, 1}; for (int32 o = 0; o < Offers; ++o) { Left[o] = N[o]; Paid[o] = 0; } bMet = false; } else Shells.Reset();
		Fx->PlayUI(i ? TEXT("Error_Buzz") : TEXT("Unlock_Chime"), .35f); Say(i ? TEXT("A RIG ON THE ROAD") : TEXT("SOMEBODY ON THE ROAD"), i ? TEXT("It says FREE DELIVERY. It is painted over somebody else's name.") : TEXT("Green lamps, straight course, no hurry. That will be the guild.")); return true;
	}
	Q = Was; bRoam[i] = bWas; return false;
}
void AWCRigs::Summon()
{
	FCityRig& Q = R[Pirate]; if (Q.Mood == ERigMood::Wreck) return; Q.HP = MaxHP; Q.Mood = ERigMood::Coming; Q.T = 0; Q.Goal = Q.P; Q.GoalIn = 0; Fx->PlayUI(TEXT("Error_Buzz"), .35f); Say(TEXT("A RIG ON THE ROAD"), TEXT("It says FREE DELIVERY. It is painted over somebody else's name."));
}

float AWCRigs::Gap(int32 i) const { const FVector L = City->Frame().In(FVector(R[i].P, 0)); const double x = FMath::Max(0., FMath::Abs(L.X) - Ship::HalfL), y = FMath::Max(0., FMath::Abs(L.Y) - Ship::HalfW); return float(FMath::Max(0., FMath::Sqrt(x * x + y * y) - 420)); }
int32 AWCRigs::Look(const FVector& A, const FVector& D, float Range, double* Far) const
{
	int32 B = -1; double Bt = Range; for (int32 i = 0; i < R.Num(); ++i)
	{
		if (!R[i].Lives()) continue; const FCityRig& Q = R[i]; const FVector2D p = CityTurn(FVector2D(A) - Q.P, -Q.Yaw), d = CityTurn(FVector2D(D), -Q.Yaw); double t0 = 0, t1 = Bt; const double P3[3] = {p.X, p.Y, A.Z - Q.Z - 380}, D3[3] = {d.X, d.Y, D.Z}, H[3] = {750, 400, 360}; bool b = true;
		for (int32 k = 0; k < 3 && b; ++k) { if (FMath::Abs(D3[k]) < 1e-7) { b = FMath::Abs(P3[k]) <= H[k]; continue; } double u = (-H[k] - P3[k]) / D3[k], v = (H[k] - P3[k]) / D3[k]; if (u > v) Swap(u, v); t0 = FMath::Max(t0, u); t1 = FMath::Min(t1, v); b = t0 < t1; }
		if (b) { Bt = t0; B = i; }
	}
	if (Far) *Far = Bt; return B;
}

// ---------------------------------------------------------------- business
FString AWCRigs::OfferText() const { const FRigOffer& O = GOffers[Offer]; return Paid[Offer] > 0 ? FString::Printf(TEXT("%s more %s for %s"), *Num(O.N - Paid[Offer]), *WCA::RoundName(O.Give).ToString(), O.Get) : FString::Printf(TEXT("%s %s for %s"), *Num(O.N), *WCA::RoundName(O.Give).ToString(), O.Get); }
void AWCRigs::NextOffer() { for (int32 k = 0; k < Offers; ++k) { Offer = (Offer + 1) % Offers; if (Left[Offer] > 0) return; } }
bool AWCRigs::CanDeal(FString* Why) const
{
	auto No = [&](const FString& S) { if (Why) *Why = S; return false; }; if (R[Guild].Mood != ERigMood::Trading) return No(TEXT("They are still parking")); if (Gap(Guild) > Near) return No(TEXT("Too far to shout. Bring the ship within fifteen metres.")); if (City->Moving()) return No(TEXT("Stop the ship first. They do not do drive-through."));
	if (Left[Offer] <= 0) return No(TEXT("Sold out. Of everything.")); const FRigOffer& O = GOffers[Offer]; if (City->Stocked(O.Give) < FMath::Min(50., O.N - Paid[Offer])) return No(TEXT("You have none")); return true;
}
bool AWCRigs::Deal()
{
	FString Why; if (!CanDeal(&Why)) { if (City->Toast) City->Toast(Why); Fx->PlayUI(TEXT("Error_Buzz"), .25f); return false; } const FRigOffer& O = GOffers[Offer]; const int32 k = Offer; const double Got = City->Spend(O.Give, FMath::FloorToDouble(FMath::Min(City->Stocked(O.Give), O.N - Paid[k]))); Paid[k] += Got; Fx->PlayUI(TEXT("Purchase_Clunk"), .6f);
	const FVector To = City->Frame().In(FVector(R[Guild].P, R[Guild].Z + 420)); for (int32 i = 0; i < 26; ++i) City->Toss(O.Give, FVector(City->BinAt(2), City->Body().DeckZ + 120) + FVector(Rng.FRandRange(-40.f, 40.f), Rng.FRandRange(-120.f, 120.f), 0), To + FVector(Rng.FRandRange(-150.f, 150.f), Rng.FRandRange(-90.f, 90.f), 0), 1.f + i * .05f, 420);
	// They take it as it comes. Anything short goes on the slate.
	if (Paid[k] < O.N - .5) { if (City->Toast) City->Toast(FString::Printf(TEXT("%s on the slate. %s to go."), *Num(Paid[k]), *Num(O.N - Paid[k] + .5))); return true; } Paid[k] = 0; --Left[k]; ++Deals;
	if (k == 0) { ++City->Orders.Parts; Say(TEXT("ONE CRATE OF PARTS"), TEXT("Weighed honestly, mostly. It is in the store by the dock.")); }
	if (k == 1) { City->Fuel = City->FuelMax; Say(TEXT("TANK FULL"), TEXT("They would rather not say whose it was")); }
	if (k == 2) City->GiveBearing();
	if (k == 3) { City->Money += 260; City->MoneyFlash = City->Time; if (City->Toast) City->Toast(TEXT("$260. They counted it twice, so you need not.")); }
	if (k == 4) { bPaper = true; Say(TEXT("SAFE PASSAGE"), TEXT("The letter says you are nobody worth robbing. It is signed by several people who would know.")); }
	if (Left[k] <= 0) NextOffer(); return true;
}
Round AWCRigs::TollIn() const { int32 B = 0; for (int32 r = 0; r < 7; ++r) if (City->Stocked(Round(r)) > City->Stocked(Round(B))) B = r; return Round(B); }
double AWCRigs::TollSize() const { const double N = City->Stocked(TollIn()); return FMath::Min(N, FMath::Max(800., FMath::RoundToDouble(N * .25 / 50) * 50)); }
bool AWCRigs::Pay()
{
	FCityRig& Q = R[Pirate]; if (Q.Mood != ERigMood::Toll) return false; const Round K = TollIn(); City->Spend(K, TollSize()); const FVector To = City->Frame().In(FVector(Q.P, Q.Z + 420)); for (int32 i = 0; i < 26; ++i) City->Toss(K, FVector(City->BinAt(2), City->Body().DeckZ + 120), To, 1.3f + i * .05f, 700);
	Q.Mood = ERigMood::Leaving; Q.Goal = Q.Home; Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); Say(TEXT("TOLL PAID"), TEXT("They gave you a receipt. It is a drawing of a receipt.")); return true;
}
void AWCRigs::Refuse()
{
	FCityRig& Q = R[Pirate]; if (!Q.Lives() || Q.Mood == ERigMood::Fight || Q.Mood == ERigMood::Gone) return; Q.Mood = ERigMood::Fight; Q.T = 0; Q.Cool[0] = 1.2f; Q.Cool[1] = 2.4f; Q.GoalIn = 0; Q.Goal = Q.P; bPaper = false; Fx->PlayUI(TEXT("Error_Buzz"), .4f);
	Say(TEXT("NEGOTIATIONS HAVE ENDED"), TEXT("Your guns know what to do. Armour panels stop their shells."));
}
bool AWCRigs::Foe(float Seed, FVector& At) const { const FCityRig& Q = R[Pirate]; if (Q.Mood != ERigMood::Fight) return false; const float a = FMath::Frac(Seed * 3.7f), b = FMath::Frac(Seed * 9.1f); const FVector2D o = CityTurn(FVector2D(FMath::Lerp(-420.f, 560.f, a), FMath::Lerp(-120.f, 120.f, b)), Q.Yaw); At = FVector(Q.P + o, Q.Z + FMath::Lerp(300.f, 480.f, b)); return true; }
void AWCRigs::Shot(int32 i, float D, const FVector& At)
{
	if (!R.IsValidIndex(i)) return; FCityRig& Q = R[i]; if (Rng.FRand() < .35f) Fx->Dust(At, 26); Fx->Play(TEXT("Wall_Hit"), 3, At, .25f, .12f, 6000); if (i == Guild) { if (Grumble <= 0 && City->Toast) { Grumble = 8; City->Toast(TEXT("The guild has decided not to notice that")); } return; }
	if (Q.Mood == ERigMood::Wreck || Q.Mood == ERigMood::Gone || Q.Mood == ERigMood::Off) return; if (Q.Mood != ERigMood::Fight) Refuse(); if ((Q.HP -= D) <= 0) Die(Q);
}
void AWCRigs::Die(FCityRig& Q)
{
	Q.HP = 0; Q.Mood = ERigMood::Wreck; Q.V = 0; Q.Root->SetVisibility(false, true); if (Q.Hulk) { Q.Hulk->SetWorldLocationAndRotation(FVector(Q.P, FMath::Max(0.f, Q.Z - 12)), FRotator(0, Q.Yaw, 0)); Q.Hulk->SetVisibility(true); } Wallop(Q); Shells.Reset();
	for (int32 k = 0; k < 6; ++k) { const FVector2D o = CityTurn(FVector2D(-560 + k * 220, Rng.FRandRange(-260.f, 260.f)), Q.Yaw); Fx->Explosion(FVector(Q.P + o, Q.Z + 180 + 60 * (k & 1)), 420); } Fx->Play(TEXT("Wall_Breach"), 1, FVector(Q.P, 300), 1.f, .1f, 20000);
	// What it had collected goes back on the road.
	for (int32 k = 0; k < 90; ++k) { const FVector2D o = CityTurn(FVector2D(Rng.FRandRange(860.f, 1350.f), 0), Rng.FRandRange(0.f, 360.f)); Field->Pour(AWCField::IX(Q.P.X + o.X), AWCField::IY(Q.P.Y + o.Y), 45); }
	City->Money += 1800; City->MoneyFlash = City->Time; City->Xp += 900; City->XpFlash = City->Time; Say(TEXT("RETURNED TO SENDER"), TEXT("$1,800, and their spare parts are all over the road. Take the truck.")); if (OnWreck) OnWreck(Q.P, Q.Yaw);
}

void AWCRigs::Crushed(int32 W)
{
	FCityRig& Q = R[Pirate]; if (W != Q.Wall || Q.Mood != ERigMood::Wreck || !Q.Hulk) return; Q.Hulk->SetWorldScale3D(FVector(1.05f, 1.1f, .16f)); if (City->Toast) City->Toast(TEXT("Delivered."));
}

// ---------------------------------------------------------------- getting about
void AWCRigs::Wallop(FCityRig& Q) { Q.WallAt = Q.P; Q.WallYaw = Q.Yaw; City->SetWall(Q.Wall, Q.Box()); }
void AWCRigs::Chew(FCityRig& Q, float X0, float X1)
{
	// It eats too. What it drives over is gone, down to a thin bed.
	for (float x = X0; x <= X1; x += 90) for (float y = -430; y <= 430; y += 86) { const FVector2D P = Q.P + CityTurn(FVector2D(x, y), Q.Yaw); const int32 a = AWCField::IX(P.X), b = AWCField::IY(P.Y); if (!Field->In(a, b)) continue; if (const float h = Field->Raw(a, b); h > RigKit::Lane) Field->Take(a, b, h - RigKit::Lane, nullptr); }
}
void AWCRigs::Sink(FCityRig& Q, float Dt)
{
	float C[4]; int32 n = 0; for (float x : {-560.f, 560.f}) for (float y : {-320.f, 320.f}) { const FVector2D P = Q.P + CityTurn(FVector2D(x, y), Q.Yaw); C[n++] = Field->DriveAt(P.X, P.Y); } const float Z = (C[0] + C[1] + C[2] + C[3]) / 4, Pi = float(FMath::RadiansToDegrees(FMath::Atan2((C[2] + C[3] - C[0] - C[1]) / 2, 1120.f))), Ro = float(FMath::RadiansToDegrees(FMath::Atan2((C[0] + C[2] - C[1] - C[3]) / 2, 640.f)));
	if (Dt < 0) { Q.Z = Z; Q.Pitch = Pi; Q.Roll = Ro; } else { Q.Z = FMath::FInterpTo(Q.Z, Z, Dt, 4); Q.Pitch = FMath::FInterpTo(Q.Pitch, Pi, Dt, 3); Q.Roll = FMath::FInterpTo(Q.Roll, Ro, Dt, 3); }
}
bool AWCRigs::Clear(const FCityRig& Q, const FVector2D& To) const
{
	const FVector2D D = To - Q.P; const double L = D.Size(); const float Y = RigBearing(D); const FCityBlock Hull = City->HullBlock(City->Frame(), FMath::Clamp(Gap(Pirate) - 80, 0.f, 550.f)); const auto& W = City->Walls();
	for (double s = 0; s <= L + 1; s += 260) { const FCityBlock B{Q.P + D / FMath::Max(1., L) * FMath::Min(s, L), FVector2D(850, 480), Y, 640}; if (s > 0 && CityOverlap(B, Hull)) return false; if (Field->HeightAt(B.C.X, B.C.Y) > (bRoam[Guild] || bRoam[Pirate] ? 330 : 230)) return false; for (int32 i = 0; i < W.Num(); ++i) if (i != Q.Wall && W[i].High > 0 && CityOverlap(B, W[i])) return false; } return true;
}
void AWCRigs::Choose(FCityRig& Q)
{
	if (bRoam[Pirate]) { const FVector2D C = City->Frame().P; Zone = FBox2D(C - FVector2D(6500, 6500), C + FVector2D(6500, 6500)); } Q.GoalIn = Rng.FRandRange(6.f, 10.f); for (int32 k = 0; k < 90; ++k)
	{
		const FVector2D P(Rng.FRandRange(float(Zone.Min.X), float(Zone.Max.X)), Rng.FRandRange(float(Zone.Min.Y), float(Zone.Max.Y))); if (FVector2D::Distance(P, Q.P) < 900) continue; const FVector L = City->Frame().In(FVector(P, 0)); const double x = FMath::Max(0., FMath::Abs(L.X) - Ship::HalfL), y = FMath::Max(0., FMath::Abs(L.Y) - Ship::HalfW), g = FMath::Sqrt(x * x + y * y) - 420;
		if (g < 1300 || g > (k < 40 ? 3000 : 4600) || (k < 60 && L.X > 0 && y < 500) || !Clear(Q, P)) continue; Q.Goal = P; return;      // beside the road, not in it, if there is anywhere
	}
	Q.Goal = Q.P; Q.GoalIn = 1.5f; if (Gap(Pirate) > 700) return;
	// Boxed in against the ship: out sideways, whatever is there.
	const FVector L = City->Frame().In(FVector(Q.P, 0)); const double Sd = L.Y >= 0 ? 1 : -1; for (double s : {Sd, -Sd}) { const FVector T = City->Frame().Out(FVector(L.X + 300, s * (Ship::HalfW + 1150), 0)); if (bRoam[Pirate] || FMath::Abs(T.Y) < 3600) { Q.Goal = FVector2D(T); Q.GoalIn = 5; return; } }
}
void AWCRigs::Roll(FCityRig& Q, float Dt, float Speed)
{
	const FVector2D D = Q.Goal - Q.P; const double L = D.Size(); if (L < 120) { Q.V = 0; return; } const float Off = RigNorm(RigBearing(D) - Q.Yaw); const float Want = FMath::Abs(Off) > 25 ? 0.f : FMath::Min(Speed, float(L) * .7f + 40); Q.V = Q.V < Want ? FMath::Min(Want, Q.V + 90 * Dt) : FMath::Max(Want, Q.V - 170 * Dt);
	const float Turn = FMath::Clamp(Off, -26 * Dt, 26 * Dt), Y = Q.Yaw + Turn; const FVector2D To = Q.P + CityTurn(FVector2D(1, 0), Y) * Q.V * Dt; const FCityBlock Hull = City->HullBlock(City->Frame(), 120);
	if (CityOverlap({To, FVector2D(750, 400), Y, 640}, Hull) && !CityOverlap(Q.Box(), Hull)) { Q.V = 0; Q.Goal = Q.P; Q.GoalIn = 0; return; }
	const double Go = Q.V * Dt, Tn = FMath::DegreesToRadians(double(Turn)) * 320; Q.Tread[0] = FMath::Fmod(Q.Tread[0] + Go + Tn, RigKit::Loop * 1000); Q.Tread[1] = FMath::Fmod(Q.Tread[1] + Go - Tn, RigKit::Loop * 1000); Q.P = To; Q.Yaw = RigNorm(Y); Q.bDrawn = false; Chew(Q, 560, 900); if (FMath::Abs(Turn) > 0 && Q.V < 60) Chew(Q, -800, 800); Sink(Q, Dt);
	if (Q.V > 30) { if (Rng.FRand() < Dt * 5) Fx->Dust(FVector(Q.P + CityTurn(FVector2D(-700, Rng.FRandRange(-350.f, 350.f)), Q.Yaw), Q.Z + 30), 80); Fx->Play(TEXT("Wall_Hit"), 3, FVector(Q.P, 100), .08f, .6f, 5000); }
	if (FVector2D::Distance(Q.P, Q.WallAt) > 60 || FMath::Abs(RigNorm(Q.Yaw - Q.WallYaw)) > 5) Wallop(Q);
}

FVector AWCRigs::Mount(const FCityRig& Q, int32 k) const { return Q.Barrels.IsValidIndex(k) ? Q.Barrels[k]->GetComponentLocation() : FVector(Q.P, 600); }
void AWCRigs::Guns(int32 i, float Dt)
{
	FCityRig& Q = R[i]; const bool bFight = R[Pirate].Mood == ERigMood::Fight; for (int32 k = 0; k < 2; ++k)
	{
		Q.Cool[k] -= Dt; const FVector Eye = Mount(Q, k); FVector To = Eye; bool bShip = false, bMob = false, bRig = false;
		if (i == Pirate) { if (Q.Mood == ERigMood::Fight || Q.Mood == ERigMood::Toll) { To = City->Frame().Out(FVector(Ship::HouseX, 0, City->Body().DeckZ + 150)); bShip = true; } }
		else if (bFight && FVector2D::Distance(Q.P, R[Pirate].P) < 6500) { Foe(k * .4f + .1f, To); bRig = true; }
		else { if (Q.Cool[k] <= 0) { if (!Mobs->Live(Q.Prey[k])) { Q.Prey[k] = Mobs->Find(Eye, 3600, k * .5f, [&](const FVector& P) { return FMath::Abs((P - Eye).Rotation().Pitch) < 40; }); if (Q.Prey[k] < 0) Q.Cool[k] = .4f; } } if (Mobs->Live(Q.Prey[k])) { To = Mobs->Chest(Q.Prey[k]); bMob = true; } }
		float Yw = k ? 180.f : 0.f, Pt = 0; if (bShip || bMob || bRig) { const FRotator A = (To - Eye).Rotation(); Yw = RigNorm(float(A.Yaw) - Q.Yaw); Pt = float(A.Pitch); } const float Off = RigNorm(Yw - Q.Aim[k]); Q.Aim[k] = RigNorm(Q.Aim[k] + FMath::Clamp(Off, -70 * Dt, 70 * Dt)); Q.Tilt[k] = FMath::FInterpTo(Q.Tilt[k], FMath::Clamp(Pt, -20.f, 40.f), Dt, 4);
		if (Q.Turrets.IsValidIndex(k)) { Q.Turrets[k]->SetRelativeRotation(FRotator(0, Q.Aim[k], 0)); Q.Barrels[k]->SetRelativeRotation(FRotator(Q.Tilt[k], 0, 0)); }
		if (Q.Cool[k] > 0 || FMath::Abs(Off) > 5) continue; const FVector Mz = Eye + (To - Eye).GetSafeNormal() * 156;
		if (bShip && Q.Mood == ERigMood::Fight && City->Lock <= 0)
		{
			// At the control house, mostly. Sometimes at a turret, which stops it for a while.
			Q.Cool[k] = Rng.FRandRange(2.2f, 3.2f); TArray<int32> G; for (int32 g = 0; g < City->Things.Num(); ++g) if (City->Things[g].Is(ECityThing::Gun) || CityBig(City->Things[g].Kind)) G.Add(g); if (G.Num() && Rng.FRand() < .4f) To = City->Frame().Out(FVector(City->Things[G[Rng.RandRange(0, G.Num() - 1)]].P, City->Body().DeckZ + 110)); To += Rng.VRand() * 40;
			Shells.Add({float(FVector::Dist(Mz, To)) / 9000, Mz, To}); Fx->Tracer(Mz, To, FLinearColor(1, .3f, .12f), 7, 9000); Fx->Flash(Mz, (To - Mz).GetSafeNormal(), 1.5f, true); Fx->Play(TEXT("Heavy_50"), 4, Mz, .8f, .05f, 14000);
		}
		else if (bRig) { Q.Cool[k] = 1.1f; Fx->Tracer(Mz, To, FLinearColor(.6f, 1, .5f), 4); Fx->Flash(Mz, (To - Mz).GetSafeNormal(), .9f); Fx->Play(TEXT("Heavy_50"), 4, Mz, .4f, .05f, 9000); R[Pirate].HP = FMath::Max(1.f, R[Pirate].HP - 70); }
		else if (bMob) { Q.Cool[k] = .55f; Fx->Tracer(Mz, To, FLinearColor(.6f, 1, .5f), 2.6f); Fx->Flash(Mz, (To - Mz).GetSafeNormal(), .6f); Fx->Play(TEXT("MachineGun_762"), 4, Mz, .3f, .05f, 7000); Mobs->Damage(Q.Prey[k], 60, Mz); Fx->Blood(To, (To - Mz).GetSafeNormal()); }
	}
}

void AWCRigs::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCRigs_Advance); if (!R[Guild].Here() && !R[Pirate].Here()) return; Grumble -= Dt; const double X = City->Frame().P.X - RigKit::Bx;
	{
		FCityRig& Q = R[Guild]; if (Q.Mood == ERigMood::Parked && !bRoam[Guild] && X > -2200) Q.Mood = ERigMood::Coming;
		if (Q.Mood == ERigMood::Coming)
		{
			// Somebody parked in its way: wait, and try again.
			Roll(Q, Dt, bRoam[Guild] && FVector2D::Distance(Q.P, Berth) > 4000 ? 380 : 170); if (Q.Goal != Berth && (Q.GoalIn -= Dt) < -3) { Q.GoalIn = 0; Q.Goal = Berth; }
			if (FVector2D::Distance(Q.P, Berth) < 125) { Q.Mood = ERigMood::Trading; Q.V = 0; Wallop(Q); if (X < 9500 || bRoam[Guild]) Say(TEXT("HONEST WEIGHT"), bRoam[Guild] ? TEXT("A guild rig has pulled up beside the road. They trade. Park alongside.") : TEXT("A guild rig has pulled up on the right. They trade. Park alongside.")); }
		}
		// The courier leaves alone what the guild has asked for, for as long as you are parked beside it.
		const bool bNear = Q.Mood == ERigMood::Trading && Gap(Guild) < Near; for (double& k : City->Keep) k = 0; if (bNear) for (int32 k = 0; k < Offers; ++k) if (Left[k] > 0) City->Keep[int(GOffers[k].Give)] = GOffers[k].N - Paid[k];
		if (Q.Mood == ERigMood::Trading && !bMet && Gap(Guild) < Near) bMet = true;
	}
	FCityRig& Q = R[Pirate]; Q.T += Dt; if (Q.Mood == ERigMood::Parked && !bRoam[Pirate] && (bZone ? X > 1800 || Deals > 0 : X > 21800 && !City->bInBank) && City->Lock <= 0) Summon();
	if (Q.Mood == ERigMood::Coming || Q.Mood == ERigMood::Fight)
	{
		Q.GoalIn -= Dt; if (Gap(Pirate) < 600) Q.GoalIn = FMath::Min(Q.GoalIn, 0.f); if (Q.GoalIn <= 0 && (FVector2D::Distance(Q.P, Q.Goal) < 130 || Q.GoalIn < (bRoam[Pirate] && Gap(Pirate) > 6000 ? -90 : -14))) Choose(Q); Roll(Q, Dt, bRoam[Pirate] && Q.Mood == ERigMood::Coming && Gap(Pirate) > 6000 ? 450 : 330);
		if (Q.Mood == ERigMood::Coming && Q.T > 3 && Q.V < 40 && (Gap(Pirate) < 3000 || Q.T > 25))
		{
			if (bPaper) { bPaper = false; Q.Mood = ERigMood::Leaving; Q.Goal = Q.Home; Say(TEXT("THEY READ THE LETTER"), TEXT("Slowly, and with help. You may pass.")); }
			else { Q.Mood = ERigMood::Toll; Q.T = 0; Q.V = 0; Say(TEXT("THERE IS A TOLL"), TEXT("There was not one yesterday. Look at their rig to answer.")); }
		}
		// The breaker goes, they help themselves, and that is the end of it.
		if (Q.Mood == ERigMood::Fight && City->Lock > 0) { double N = 0; for (int32 r = 0; r < 7; ++r) { const double n = City->Bins[r] * .2; City->Bins[r] -= n; N += n; } Q.Mood = ERigMood::Leaving; Q.Goal = Q.Home; Q.T = 0; if (City->Toast) City->Toast(FString::Printf(TEXT("They took %s rounds and went. They may be back."), *Num(N))); }
	}
	else if (Q.Mood == ERigMood::Toll)
	{
		// They ask from where they stand, unless you are about to drive over it.
		if (Gap(Pirate) < 900 && City->Hold != ECityHold::LastBite && (Q.GoalIn -= Dt) < 0 && FVector2D::Distance(Q.P, Q.Goal) < 130) Choose(Q); Roll(Q, Dt, 330); if (Q.T > 45) Refuse();
	}
	else if (Q.Mood == ERigMood::Leaving)
	{
		if (Q.Goal != Q.Home && (Q.GoalIn -= Dt) < -3) { Q.GoalIn = 0; Q.Goal = Q.Home; } Roll(Q, Dt, 330); if (FVector2D::Distance(Q.P, Q.Home) < 130) { const bool bBack = Q.HP < MaxHP; Q.Mood = ERigMood::Gone; Q.T = bBack ? 0 : -1e9f; }
	}
	else if (Q.Mood == ERigMood::Gone && Q.T > 240) { Q.T = 0; if (FVector2D::Distance(Q.P, City->Frame().P) < 9000) Summon(); }
	// The ones that were only passing are not there any more once you are a long way off.
	for (int32 i = 0; i < 2; ++i) if (bRoam[i] && R[i].Here() && R[i].Mood != ERigMood::Coming && FVector2D::Distance(R[i].P, City->Frame().P) > 60000) { R[i].Mood = ERigMood::Off; R[i].Root->SetVisibility(false, true); if (R[i].Hulk) R[i].Hulk->SetVisibility(false); City->SetWall(R[i].Wall, {FVector2D(-1e6, -1e6), FVector2D(1, 1), 0, 0}); }
	for (int32 i = 0; i < 2; ++i) if (R[i].Lives()) { if (!R[i].bDrawn) Draw(R[i]); if (FVector2D::Distance(R[i].P, City->Frame().P) < 12000) Guns(i, Dt); }
	for (int32 i = Shells.Num() - 1; i >= 0; --i) if ((Shells[i].T -= Dt) <= 0) { const FShell S = Shells[i]; Shells.RemoveAtSwap(i); City->Struck(S.From, S.To, 40); }
}

void AWCRigs::Draw(FCityRig& Q)
{
	using namespace RigKit; Q.bDrawn = true; Q.Root->SetWorldLocationAndRotation(FVector(Q.P, Q.Z), FRotator(Q.Pitch, Q.Yaw, Q.Roll)); if (!Q.Links || !Q.Wheels) return; TArray<FTransform> L, W; L.Reserve(PerSide * 2); W.Reserve(12);
	for (int32 s = 0; s < 2; ++s)
	{
		const double Y = s ? 320 : -320, T = Q.Tread[s]; constexpr double Str = 2 * LinkA, Arc = PI * LinkR; for (int32 k = 0; k < PerSide; ++k)
		{
			double a = FMath::Fmod(k * RigKit::Pitch + T, Loop); if (a < 0) a += Loop; FVector P; double Tilt;
			if (a < Str) { P = FVector(LinkA - a, Y, LinkZ - LinkR); Tilt = 180; } else if ((a -= Str) < Arc) { const double q = a / LinkR; P = FVector(-LinkA - FMath::Sin(q) * LinkR, Y, LinkZ - FMath::Cos(q) * LinkR); Tilt = 180 - FMath::RadiansToDegrees(q); } else if ((a -= Arc) < Str) { P = FVector(-LinkA + a, Y, LinkZ + LinkR); Tilt = 0; } else { a -= Str; const double q = a / LinkR; P = FVector(LinkA + FMath::Sin(q) * LinkR, Y, LinkZ + FMath::Cos(q) * LinkR); Tilt = -FMath::RadiansToDegrees(q); }
			L.Add(FTransform(FRotator(Tilt, 0, 0), P));
		}
		const double Spin = FMath::Fmod(FMath::RadiansToDegrees(T / 100), 360.); for (int32 i = 0; i < 6; ++i) W.Add(FTransform(FRotator(-Spin, 0, 0), FVector(LinkA * (2 * i / 5. - 1), Y, LinkZ)));
	}
	Q.Links->BatchUpdateInstancesTransforms(0, L, false, true, false); Q.Wheels->BatchUpdateInstancesTransforms(0, W, false, true, false);
}
