#include "City/CityScene.h"
#include "City/CityPlaces.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "Game/WCAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"

AWCScene::AWCScene() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }

int32 AWCScene::Kind(const TCHAR* N, float Far, bool bShadow)
{
	if (const int32* K = Named.Find(N)) return *K; auto* M = WCA::Mesh(N); if (!M) { Named.Add(N, -1); return -1; } auto* C = WCA::AddInstanced(this, RootComponent, M, false, bShadow); C->SetHasPerInstancePrevTransforms(false); C->bDisableCollision = true; C->SetCullDistances(int32(Far * .9f), int32(Far));
	Sets.Add(C); Kinds.Add(M); Xf.AddDefaulted(); return Named.Add(N, Sets.Num() - 1);
}
// A building or a wreck: something with sides. Refuses to stand on a road or in somebody else's front room.
bool AWCScene::Stand(const TCHAR* N, const FVector2D& P, float Yaw, float Size, float Clear, bool bRoad)
{
	const int32 K = Kind(N, 260000, true); if (K < 0 || !CityLand::Open(P, 9000)) return false; const FBox Bx = Kinds[K]->GetBoundingBox(); const FVector H = Bx.GetExtent() * Size, C = Bx.GetCenter() * Size; const FVector2D Mid = P + CityTurn(FVector2D(C.X, C.Y), Yaw); const FCityBlock B{Mid, FVector2D(H.X * .94, H.Y * .94), Yaw, float(Bx.Max.Z * Size)};
	if (FMath::Abs(P.X - 14000) < 24000 && FMath::Abs(P.Y) < 14000) return false;        // the first street has its own
	if (!bRoad) for (double a : {-1., -.5, 0., .5, 1.}) for (double b : {-1., -.5, 0., .5, 1.}) { bool bMain = false; const double d = CityLand::ToRoad(Mid + CityTurn(FVector2D(H.X * a, H.Y * b), Yaw), &bMain); if (d < (bMain ? 2350 : 1500)) return false; }
	const FCityBlock Q{B.C, B.Half + FVector2D(Clear, Clear), B.Yaw, B.High}; const FIntPoint S = Sq(Mid); for (int32 y = -1; y <= 1; ++y) for (int32 x = -1; x <= 1; ++x) if (auto* L = Grid.Find(S + FIntPoint(x, y))) for (int32 i : *L) if (CityOverlap(Q, Solid[i].B)) return false;
	const int32 i = Solid.Num(); FSolid& T = Solid.AddDefaulted_GetRef(); T.B = B; T.Set = K; T.Size = Size; Grid.FindOrAdd(S).Add(i); if (bBlank || CityPlaces::Taken(Mid, H.Size2D() + 200)) { T.At = -1; T.bFlat = true; return true; }        // keeps its number and gives up its place: a drawn town goes here
	T.At = Xf[K].Add(FTransform(FRotator(0, Yaw, 0), FVector(P, B.High < 400 ? FMath::Max(0.f, CityLand::Height(P.X, P.Y) - 45) : 0.f), FVector(Size))); return true;
}
void AWCScene::Bit(const TCHAR* N, const FVector2D& P, const FRotator& R, float Size, float Sink) { const int32 K = Kind(N, 90000, false); if (K < 0 || !CityLand::Open(P, 4000)) return; if (CityPlaces::Taken(P, 200)) { ++Small; return; } Xf[K].Add(FTransform(R, FVector(P, CityLand::Height(P.X, P.Y) - Sink * Size), FVector(Size))); ++Small; }

void AWCScene::Town(const FLandPlace& Q)
{
	if (Q.Kind == EPlace::Street) return; FRandomStream R(Q.Seed); const bool bBig = Q.Kind != EPlace::Village && Q.Kind != EPlace::Works && Q.Kind != EPlace::Outpost;
	if (Q.Kind == EPlace::Outpost)
	{
		// Somebody drew a square round a light and called it safe. Where there is room for the real thing, this only keeps its numbers.
		const int32 Me = int32(&Q - CityLand::Places().GetData()); bBlank = CityPlaces::Plots().ContainsByPredicate([&](const CityPlaces::FPlot& T) { return T.bPut && T.Place == Me; });
		const FVector2D C = Q.P + CityTurn(FVector2D(0, 4600), Q.Yaw); for (int32 i = 0; i < 14; ++i) { const float a = i * 360.f / 14; if (i % 7 == 0) continue; Stand(TEXT("Container"), C + CityTurn(FVector2D(1900, 0), a + Q.Yaw), a + Q.Yaw + (R.FRand() < .2f ? 74 : 90), 1, 5, false); }
		Stand(TEXT("LightMast"), C, Q.Yaw, 1, 50, false); Stand(TEXT("Shed"), C + CityTurn(FVector2D(700, 500), Q.Yaw), Q.Yaw + 180, 1, 80, false); Stand(TEXT("Water_Tower"), C + CityTurn(FVector2D(-700, 600), Q.Yaw), R.FRandRange(0.f, 360.f), 1, 80, false); bBlank = false; return;
	}
	// Along every road that runs through it, both sides, fronts to the road.
	static const TCHAR* Vill[] = {TEXT("Ruin_A"), TEXT("Ruin_B"), TEXT("Ruin_C"), TEXT("Ruin_B"), TEXT("R2_Store")}; static const TCHAR* Work[] = {TEXT("Ruin_B"), TEXT("Baths"), TEXT("Container"), TEXT("Container"), TEXT("Ruin_C"), TEXT("Water_Tower")}; static const TCHAR* City[] = {TEXT("R2_Hotel"), TEXT("R2_Store"), TEXT("Ruin_A"), TEXT("R2_Bank"), TEXT("Ruin_C"), TEXT("R2_Cinema"), TEXT("Ruin_B"), TEXT("Baths")};
	int32 n = 0; const int32 Most = bBig ? 70 : Q.Kind == EPlace::Works ? 16 : 22;
	for (auto& W : CityLand::Roads()) for (int32 i = 1; i < W.P.Num() && n < Most; ++i)
	{
		const FVector2D a = W.P[i - 1], D = W.P[i] - a; const double L = D.Size(); if (L < 1) continue; if (FMath::PointDistToSegment(FVector(Q.P, 0), FVector(a, 0), FVector(W.P[i], 0)) > Q.R) continue; const FVector2D T = D / L, S(-T.Y, T.X); const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(T.Y, T.X)));
		for (double s = R.FRandRange(300.f, 1500.f); s < L && n < Most; s += R.FRandRange(2300.f, bBig ? 3300.f : 4600.f)) for (int32 Side = -1; Side <= 1; Side += 2) for (int32 Row = 0; Row < (bBig ? 3 : 1); ++Row)
		{
			const TCHAR* N = bBig ? City[R.RandRange(0, 7)] : Q.Kind == EPlace::Works ? Work[R.RandRange(0, 5)] : Vill[R.RandRange(0, 4)]; const float u = R.FRand(), J = R.FRandRange(-5.f, 5.f), O = R.FRandRange(0.f, 500.f); if (u < .16f) continue; const FVector2D P0 = a + T * s; if (FVector2D::Distance(P0, Q.P) > Q.R) continue;
			const bool bR2 = N[0] == 'R' && N[1] == '2'; const int32 K = Kind(N, 260000, true); if (K < 0) continue; const FVector H = Kinds[K]->GetBounds().BoxExtent; const double Deep = bR2 ? H.X : H.Y, Off = (W.bMain ? 2500 : 1650) + Deep + O + Row * 3900; n += Stand(N, P0 + S * (Side * Off), Yaw + (bR2 ? (Side > 0 ? -90 : 90) : Side > 0 ? 0 : 180) + J, 1, 160, false);
		}
	}
	if (n > 3) for (int32 k = 0; k < (bBig ? 3 : 1); ++k) Stand(TEXT("Water_Tower"), Q.P + CityTurn(FVector2D(Q.R * R.FRandRange(.3f, .8f), 0), R.FRandRange(0.f, 360.f)), R.FRandRange(0.f, 360.f), 1, 200, false);
}
void AWCScene::Roadside(const FLandRoad& W, FRandomStream& R)
{
	// Pylons beside the long road, so that nobody can say they were not told the way. Lamps near nothing. Wrecks where the traffic stopped.
	double Pole = 0, Wreck = R.FRandRange(4000.f, 16000.f), Rock = 0; for (int32 i = 1; i < W.P.Num(); ++i)
	{
		const FVector2D a = W.P[i - 1], D = W.P[i] - a; const double L = D.Size(); if (L < 1) continue; const FVector2D T = D / L, S(-T.Y, T.X); const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(T.Y, T.X)));
		if (W.bMain) for (; Pole < L; Pole += 7000) { const FVector2D P = a + T * Pole + S * 4300; Stand(TEXT("Pylon"), P, Yaw, 1, 100, false); } Pole -= L;
		for (; Wreck < L; Wreck += R.FRandRange(5000.f, W.bMain ? 14000.f : 26000.f)) { const float u = R.FRand(), y = R.FRandRange(-1500.f, 1500.f), w = R.FRandRange(0.f, 360.f); Stand(u < .16f ? TEXT("Bus_Wreck") : u < .26f ? TEXT("Container") : TEXT("CarWreck"), a + T * Wreck + S * y, w, 1, 60, true); } Wreck -= L;
		for (; Rock < L; Rock += R.FRandRange(900.f, 2600.f)) { const float u = R.FRand(), y = (R.FRand() < .5f ? -1 : 1) * R.FRandRange(2600.f, 12000.f), w = R.FRandRange(0.f, 360.f), z = R.FRandRange(.8f, 1.9f), t = R.FRandRange(-5.f, 5.f); const FVector2D P = a + T * Rock + S * y; Bit(u < .3f ? TEXT("DeadTree_A") : u < .52f ? TEXT("DeadTree_B") : u < .7f ? TEXT("Rock_A") : u < .86f ? TEXT("Rock_B") : TEXT("Debris_A"), P, FRotator(t, w, t), z, 25); } Rock -= L;
	}
}
void AWCScene::Build(AWCField*)
{
	if (Sets.Num()) return; CityLand::Make(); FRandomStream R(CityLand::Seed() + 5); for (auto& Q : CityLand::Places()) Town(Q); for (auto& W : CityLand::Roads()) Roadside(W, R);
	// And open country, where things simply are.
	for (int32 i = 0; i < 9000; ++i) { const double x = CityLand::X0 + R.FRand() * CityLand::Side, y = CityLand::Y0 + R.FRand() * CityLand::Side; const float u = R.FRand(), w = R.FRandRange(0.f, 360.f), z = R.FRandRange(1.f, 2.6f); const FVector2D P(x, y); if (CityLand::ToRoad(P) < 3000 || (FMath::Abs(x - 14000) < 24000 && FMath::Abs(y) < 14000)) continue; Bit(u < .3f ? TEXT("Rock_A") : u < .6f ? TEXT("Rock_B") : u < .8f ? TEXT("DeadTree_A") : TEXT("DeadTree_B"), P, FRotator(0, w, 0), z, 30); }
	// The drawn towns go last, so that everything else keeps the number it had. Outlines for ships, boxes for people.
	auto& Pc = CityPlaces::Pieces(); for (int32 p = 0; p < Pc.Num(); ++p)
	{
		auto& Q = Pc[p]; const int32 i = Solid.Num(); FSolid& T = Solid.AddDefaulted_GetRef(); Drawn.Add(i); T.B = {FVector2D(-1e6, -1e6), FVector2D(1, 1), 0, 0}; T.bFlat = true; T.At = -1; const int32 K = CityPlaces::Plots()[Q.Plot].bPut ? Kind(*Q.Mesh, 260000, true) : -1; if (K < 0) continue; const FBox Bx = Kinds[K]->GetBoundingBox(); CityPlaces::Solid(p, Bx); const FVector C = Bx.GetCenter(), H = Bx.GetExtent();
		const FVector2D Mid = FVector2D(Q.P) + CityTurn(FVector2D(C.X, C.Y), Q.Yaw); T.B = {Mid, FVector2D(H.X * .94, H.Y * .94), Q.Yaw, float(Q.P.Z + Bx.Max.Z), true}; T.Set = K; T.bFlat = Q.bOff || T.B.High < 100 || Q.P.Z > 200; T.At = Xf[K].Add(FTransform(FRotator(0, Q.Yaw, 0), Q.P, FVector(Q.bOff ? .001 : 1.))); Grid.FindOrAdd(Sq(Mid)).Add(i);
	}
	for (int32 k = 0; k < Sets.Num(); ++k) Sets[k]->AddInstances(Xf[k], false, true, false);
}
int32 AWCScene::In(const FLandPlace& P) const { int32 n = 0; for (auto& S : Solid) n += S.B.High > 400 && FVector2D::Distance(S.B.C, P.P) < P.R * 1.2; return n; }

void AWCScene::Forget() { for (int32 i : Up) Solid[i].Wall = -1; Up.Reset(); Spare.Reset(); }
void AWCScene::Advance(const TArray<FVector2D>& Eyes, AWCCity* City, AWCMobs* Mobs)
{
	// Walls for whatever is within 500 metres of somebody. The numbers of walls that are given back are used again.
	const double Now = FPlatformTime::Seconds(); if (Now - Since < .4) return; Since = Now; bool bAny = false; constexpr double On = 50000, Off = 60000;
	for (auto It = Up.CreateIterator(); It; ++It) { FSolid& S = Solid[*It]; bool bStay = false; for (auto& E : Eyes) bStay |= FMath::Abs(E.X - S.B.C.X) < Off && FMath::Abs(E.Y - S.B.C.Y) < Off; if (bStay) continue; City->Wall(S.Wall, {FVector2D(-1e6, -1e6), FVector2D(1, 1), 0, 0}); Spare.Add(S.Wall); S.Wall = -1; It.RemoveCurrent(); bAny = true; }
	for (auto& E : Eyes) { const FIntPoint A = Sq(E - FVector2D(On, On)), B = Sq(E + FVector2D(On, On)); for (int32 y = A.Y; y <= B.Y; ++y) for (int32 x = A.X; x <= B.X; ++x) if (auto* L = Grid.Find(FIntPoint(x, y))) for (int32 i : *L) { FSolid& S = Solid[i]; if (S.Wall >= 0 || S.bFlat || FMath::Abs(E.X - S.B.C.X) > On || FMath::Abs(E.Y - S.B.C.Y) > On) continue; S.Wall = City->Wall(Spare.Num() ? Spare.Pop() : -1, S.B); Up.Add(i); bAny = true; } }
	if (bAny && Mobs) Mobs->Rewall(FVector2D::ZeroVector);
}
void AWCScene::Show(int32 p, bool bOn) { CityPlaces::Pieces()[p].bOff = !bOn; if (!Drawn.IsValidIndex(p)) return; FSolid& S = Solid[Drawn[p]]; if (S.At < 0) return; S.bFlat = !bOn; FTransform T = Xf[S.Set][S.At]; T.SetScale3D(FVector(bOn ? 1. : .001)); Xf[S.Set][S.At] = T; Sets[S.Set]->UpdateInstanceTransform(S.At, T, true, true, true); }
void AWCScene::Squash(FSolid& S) { S.bFlat = true; if (S.At < 0) return; for (int32 p = 0; p < Drawn.Num(); ++p) if (&Solid[Drawn[p]] == &S) CityPlaces::Pieces()[p].bOff = true; FTransform T = Xf[S.Set][S.At]; T.SetScale3D(FVector(1.06f, 1.12f, .14f) * S.Size); Xf[S.Set][S.At] = T; Sets[S.Set]->UpdateInstanceTransform(S.At, T, true, true, true); }
bool AWCScene::Crushed(int32 Wall) { for (auto It = Up.CreateIterator(); It; ++It) if (FSolid& S = Solid[*It]; S.Wall == Wall) { Squash(S); Spare.Add(Wall); S.Wall = -1; It.RemoveCurrent(); return true; } return false; }
void AWCScene::Glow(const FVector& Eye)
{
	const FVector At(CityLand::Source(), 1500); if (!Light) { auto* M = WCA::Mat(TEXT("M_SourceGlow")); if (!M) return; Light = NewObject<UStaticMeshComponent>(this); Light->SetMobility(EComponentMobility::Movable); Light->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))); Light->SetupAttachment(RootComponent); Light->RegisterComponent(); Light->SetCollisionEnabled(ECollisionEnabled::NoCollision); Light->SetCastShadow(false); LightMat = UMaterialInstanceDynamic::Create(M, this); Light->SetMaterial(0, LightMat); }
	// It breathes, slowly, and now and then it stops for a moment, as if it had heard something.
	const double T = GetWorld()->GetTimeSeconds(), D = FVector::Dist2D(Eye, At); const float Skip = float(FMath::SmoothStep(.965, .985, FMath::Sin(T * .11) * .5 + .5 + .02 * FMath::Sin(T * 7))); const float Pow = (.82f + .18f * float(FMath::Sin(T * .55))) * (1 - .85f * Skip) * float(FMath::GetMappedRangeValueClamped(FVector2d(120000, 900000), FVector2d(.5, 1.), D)); LightMat->SetScalarParameterValue(TEXT("Power"), Pow);
	const FVector To = (Eye - At).GetSafeNormal2D(); Light->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX(To, FVector::CrossProduct(FVector::UpVector, To)).ToQuat(), At, FVector(2600, 2600, 1)));
}
void AWCScene::Keep(FArchive& A)
{
	int32 Of = CityLand::Seed(); TArray<int32> F; if (!A.IsLoading()) for (int32 i = 0; i < Solid.Num(); ++i) if (Solid[i].bFlat) F.Add(i); A << Of; A << F; if (A.IsLoading() && Of == CityLand::Seed()) for (int32 i : F) if (Solid.IsValidIndex(i) && !Solid[i].bFlat && Solid[i].B.High < 400) Squash(Solid[i]);
}
