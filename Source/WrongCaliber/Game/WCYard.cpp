#include "Game/WCYard.h"
#include "Game/WCFx.h"
#include "Game/WCHorde.h"
#include "Game/WCPile.h"
#include "WrongCaliber.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SplineMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

using namespace wc;
static FORCEINLINE float RF(FRandomStream& R, float A, float B) { return float(R.FRandRange(A, B)); }
namespace
{
	constexpr float BeltTop = 45.5f, HopperFloor = 97; constexpr int32 HeapMax = 420, BinMax = 110;
	constexpr float Crane = .75f, CraneMin = 200, CraneMax = 640;
	const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
}

AWCYard::AWCYard() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
UStaticMeshComponent* AWCYard::Part(const FString& Name, const FVector& At, float Yaw, bool bCollide) { return WCA::AddMesh(this, RootComponent, Name, FTransform(FRotator(0, Yaw, 0), At), bCollide); }

UTextRenderComponent* AWCYard::Sign(USceneComponent* Parent, const FString& Text, const FVector& At, float Yaw, float Size, FColor Color)
{
	UTextRenderComponent* T = NewObject<UTextRenderComponent>(this); T->SetMobility(EComponentMobility::Movable); T->SetupAttachment(Parent); T->SetText(FText::FromString(Text)); T->SetWorldSize(Size); T->SetTextRenderColor(Color);
	T->SetHorizontalAlignment(EHTA_Center); T->SetVerticalAlignment(EVRTA_TextCenter); T->SetRelativeLocationAndRotation(At, FRotator(0, Yaw, 0)); T->SetCastShadow(false); T->RegisterComponent(); AddInstanceComponent(T); return T;
}

void AWCYard::Hose(const TArray<FVector>& P)
{
	UStaticMesh* Tube = WCA::Mesh(TEXT("HoseTube")); UMaterialInterface* Mat = WCA::Mat(TEXT("M_Hose")); if (!Tube) return;
	for (int32 i = 0; i + 1 < P.Num(); ++i)
	{
		auto Tan = [&](int32 k) { const FVector A = P[FMath::Max(0, k - 1)], B = P[FMath::Min(P.Num() - 1, k + 1)]; return (B - A) * .5; };
		USplineMeshComponent* S = NewObject<USplineMeshComponent>(this); S->SetMobility(EComponentMobility::Movable); S->SetStaticMesh(Tube); if (Mat) S->SetMaterial(0, Mat);
		S->SetForwardAxis(ESplineMeshAxis::Z, false); S->SetStartScale(FVector2D(.075, .075), false); S->SetEndScale(FVector2D(.075, .075), false); S->SetStartAndEnd(P[i], Tan(i), P[i + 1], Tan(i + 1), true);
		S->SetCollisionEnabled(ECollisionEnabled::NoCollision); S->bAffectDistanceFieldLighting = false; S->bAffectDynamicIndirectLighting = false; S->SetupAttachment(RootComponent); S->RegisterComponent(); AddInstanceComponent(S); Hoses.Add(S);
	}
}

FVector AWCYard::Where(Kind K, int32 X, int32 Y, int32 Dir)
{
	if (IsTurret(K)) return FVector(16, MountY(X), ParapetZ);
	if (K == Kind::Wall) return FVector(0, SectionY(X), 0);
	int W, H; Rules::Dims(K, Dir, W, H); return FVector(kX0 + (X + W * .5) * kCell, kY0 + (Y + H * .5) * kCell, 0);
}
FVector AWCYard::Where(const Thing& T) const { return Where(T.kind, T.x, T.y, T.dir); }

void AWCYard::Setup(wc::Rules* InRules, AWCHorde* InHorde, AWCPile* InPile, AWCFx* InFx)
{
	Rules = InRules; Horde = InHorde; Pile = InPile; Fx = InFx; Rng.Initialize(31);
	// Heap shapes: rounds dropped in a cone. Lowest first, so a small count is a small pile.
	for (int32 i = 0; i < HeapMax; ++i)
	{
		const float a = RF(Rng, 0.f, 2 * PI), r = FMath::Sqrt(Rng.FRand()), h = (1 - r) * Rng.FRand();
		HeapSpots.Add(FTransform(FRotator(RF(Rng, -35.f, 35.f), RF(Rng, 0.f, 360.f), 0), FVector(FMath::Cos(a) * r * 62 - 4, FMath::Sin(a) * r * 88, 24 + h * 105), FVector(2.4f)));
	}
	for (int32 i = 0; i < BinMax; ++i) BinSpots.Add(FTransform(FRotator(RF(Rng, -20.f, 20.f), RF(Rng, 0.f, 360.f), 0), FVector(RF(Rng, -58.f, 58.f), RF(Rng, -58.f, 58.f), HopperFloor + 26.f * i / BinMax), FVector(2.2f)));
	auto ByZ = [](const FTransform& A, const FTransform& B) { return A.GetLocation().Z < B.GetLocation().Z; }; HeapSpots.Sort(ByZ); BinSpots.Sort(ByZ);
	for (int32 r = 0; r < kRounds; ++r)
	{
		const FString A = FString(TEXT("Rounds_")) + WCA::RoundId(Round(r)), B = FString(TEXT("Ammo_")) + WCA::RoundId(Round(r));
		RoundComps.Add(WCA::AddInstanced(this, RootComponent, WCA::Mesh(WCA::Best({*A, *B})))); RoundPools[r].Comp = RoundComps[r]; RoundComps[r]->SetCullDistances(5000, 6000);
	}
	Cart = NewObject<USceneComponent>(this); Cart->SetMobility(EComponentMobility::Movable); Cart->SetupAttachment(RootComponent); Cart->RegisterComponent();
}

void AWCYard::Drop(FWCView& V)
{
	for (Round R : V.InGrab) Rules->UnDig(R, 1);
	if (V.Load) V.Load->DestroyComponent();
	if (V.Heap) V.Heap->DestroyComponent();
	if (V.Label) V.Label->DestroyComponent();
	if (V.Plate) V.Plate->DestroyComponent();
	V.Plate = nullptr;
	V.Rig.Destroy(); for (int32 i = V.Parts.Num() - 1; i >= 0; --i) if (V.Parts[i]) V.Parts[i]->DestroyComponent();
	V = FWCView(); V.Seed = Rng.FRand() * 10;
}
void AWCYard::Forget()
{
	for (auto& V : Views) { V.InGrab.Reset(); Drop(V); }
	Views.Reset(); Flights.Reset(); Shells.Reset(); SeenVersion = 0; WallShown = -1; HoseKey = 0; HeavyStage = -1; Heavy.Destroy();
	for (auto& P : CartParts) if (P) P->DestroyComponent();
	CartParts.Reset(); for (auto& L : LaneComps) if (L.Value) L.Value->ClearInstances();
}

// ---------------------------------------------------------------- what things look like
void AWCYard::MakeParts(TArray<TObjectPtr<USceneComponent>>& Out, USceneComponent* Root, const Thing& T, bool bCollide, int32 Tier, FWCView* View)
{
	// Laid out around the centre of the footprint, with 0 facing the wall.
	auto Add = [&](const FString& N, const FVector& At, float Yaw = 0, float S = 1, bool bHit = true) { UStaticMeshComponent* C = WCA::AddMesh(this, Root, N, FTransform(FRotator(0, Yaw, 0), At, FVector(S)), bCollide && bHit); Out.Add(C); return C; };
	switch (T.kind)
	{
	case Kind::Belt: Add(TEXT("BeltTile"), FVector::ZeroVector); Add(TEXT("BeltTile_Surface"), FVector::ZeroVector); break;
	case Kind::Gate: Add(TEXT("BeltGate"), FVector::ZeroVector); Add(TEXT("BeltTile_Surface"), FVector::ZeroVector); break;
	case Kind::Splitter: Add(TEXT("BeltSplit"), FVector::ZeroVector); Add(TEXT("BeltSplit_Plate"), FVector(0, 0, 45)); break;
	case Kind::Hopper: Add(WCA::Best({TEXT("AmmoHopper"), TEXT("ReadyRack")}), FVector::ZeroVector); break;
	case Kind::Bay: Add(TEXT("Bay"), FVector::ZeroVector); break;
	case Kind::Scrap: if (WCA::Mesh(TEXT("ScrapBin"))) Add(TEXT("ScrapBin"), FVector::ZeroVector); else for (int32 i = 0; i < 4; ++i) Add(TEXT("Barrel"), FVector(i & 1 ? 45 : -45, i & 2 ? 45 : -45, 0), i * 50); break;
	case Kind::Digger:
	{
		const FVector HopperAt(100, 0, 0), BaseAt(-150, 0, 0);
		Add(TEXT("Hopper"), HopperAt); Add(TEXT("Hopper_Gate"), HopperAt + FVector(-28, 0, 0), 0, 1, false); auto* Motor = Add(TEXT("Hopper_MotorWeight"), HopperAt + FVector(23.5, 109, 175.4), 0, 1, false);
		if (WCA::Mesh(TEXT("Digger_Spout"))) Add(TEXT("Digger_Spout"), FVector(250, 0, 0), 0, 1, false);
		Add(TEXT("Crane_Base"), BaseAt, 90, Crane); auto* Jib = Add(TEXT("Crane_Jib"), BaseAt + FVector(0, 0, 420 * Crane), 180, Crane, false);
		auto Hang = [&](const TCHAR* N, USceneComponent* P, const FVector& At) { UStaticMeshComponent* C = WCA::AddMesh(this, P, N, FTransform(At)); Out.Add(C); return C; };
		auto* Trolley = Hang(TEXT("Crane_Trolley"), Jib, FVector(500, 0, 330)); auto* Grab = Hang(TEXT("Crane_GrabTop"), Trolley, FVector(0, 0, -100));
		TArray<TObjectPtr<USceneComponent>> Cab; for (float S : {-18.f, 18.f}) Cab.Add(Hang(TEXT("Crane_Cable"), Trolley, FVector(0, S, -50)));
		auto* L = Hang(TEXT("Crane_ClawL"), Grab, FVector(0, 0, -68)); auto* R = Hang(TEXT("Crane_ClawR"), Grab, FVector(0, 0, -68));
		if (View)
		{
			View->Jib = Jib; View->Trolley = Trolley; View->Grab = Grab; View->Cables = Cab; View->ClawL = L; View->ClawR = R; View->Motor = Motor;
			View->Load = WCA::AddMesh(this, Grab, TEXT("Pile_L0"), FTransform(FRotator::ZeroRotator, FVector(0, 0, -122), FVector(.85f, .85f, 1.3f))); View->Load->SetVisibility(false);
		}
		break;
	}
	default: break;
	}
}

void AWCYard::SyncThings()
{
	const State& S = Rules->Get();
	while (Views.Num() > S.nThings) { Drop(Views.Last()); Views.Pop(); }
	while (Views.Num() < S.nThings) { Views.AddDefaulted(); Views.Last().Seed = Rng.FRand() * 10; }
	for (int32 i = 0; i < S.nThings; ++i)
	{
		const Thing& T = S.things[i]; FWCView& V = Views[i]; const int32 Tier = IsTurret(T.kind) ? S.tier[TurretIndex(T.kind)] + 10 * S.wallTier : 0;
		if (V.Was.kind == T.kind && V.Was.x == T.x && V.Was.y == T.y && V.Was.dir == T.dir && V.Tier == Tier) { V.Was = T; continue; }
		Drop(V); V.Was = T; V.Tier = Tier; const FVector At = Where(T);
		if (IsLane(T.kind)) continue;                                         // drawn as sets, see SyncLanes
		if (IsTurret(T.kind)) { V.Rig.BuildTurret(this, RootComponent, FTransform(At), T.kind, Tier % 10);
			// The clamp that holds it to this kind of wall, with a stripe in the caliber's colour.
			if (const FString C = FString::Printf(TEXT("Turret_Clamp_T%d"), S.wallTier + 1); WCA::Mesh(C)) { V.Parts.Add(Part(C, At, 0, false)); auto* St = Part(TEXT("Turret_Clamp_Stripe"), At, 0, false); V.Parts.Add(St); if (St && St->GetNumMaterials()) if (auto* D = St->CreateDynamicMaterialInstance(0)) D->SetVectorParameterValue(TEXT("Tint"), WCA::RoundColor(TurretDef(T.kind).round)); }
			continue; }
		USceneComponent* Node = NewObject<USceneComponent>(this); Node->SetMobility(EComponentMobility::Movable); Node->SetupAttachment(RootComponent); Node->SetRelativeLocationAndRotation(At, FRotator(0, T.dir * 90, 0)); Node->RegisterComponent();
		V.Parts.Add(Node); MakeParts(V.Parts, Node, T, true, Tier, &V);
		if (T.kind == Kind::Bay) { V.Label = Sign(Node, TEXT(""), FVector(-112, 14, 196), 180, 52, FColor::White); V.Plate = Sign(Node, TEXT(""), FVector(-77.2f, 0, 215), 0, 30, FColor(26, 25, 22)); }
		else if (T.kind == Kind::Hopper) V.Label = Sign(Node, TEXT(""), FVector(-83, 0, 100), 180, 22, FColor::White);
		else if (T.kind == Kind::Scrap) V.Label = Sign(Node, TEXT("SCRAP"), FVector(-97, 0, 70), 180, 26, FColor(200, 190, 170));
	}
}

bool AWCYard::IsTurn(const wc::Rules& R, int32 Id, int32& From)
{
	// A belt draws as a corner when its only supply arrives from one side.
	const Thing& T = R.Get().things[Id]; From = T.dir; if (T.kind != Kind::Belt) return false;
	auto Feeds = [&](int32 D)
	{
		const int g = R.At(T.x - DX[D], T.y - DY[D]); if (g < 0) return false; const Thing& U = R.Get().things[g];
		if (U.kind == Kind::Belt) return U.dir == D;
		if (U.kind == Kind::Gate) return U.dir == D || (U.dir + (U.flip ? 3 : 1)) % 4 == D;
		if (U.kind == Kind::Splitter) return U.dir != (D + 2) % 4;
		if (U.kind == Kind::Digger) { int x, y; R.DiggerOut(U, x, y); return U.dir == D && x == T.x && y == T.y; }
		return U.kind == Kind::Bay && T.dir == D;
	};
	if (Feeds(T.dir)) return false;
	const int32 A = (T.dir + 1) % 4, B = (T.dir + 3) % 4; const bool a = Feeds(A), b = Feeds(B); if (a == b) return false;
	From = a ? A : B; return true;
}

void AWCYard::SyncLanes()
{
	const State& S = Rules->Get(); TMap<FString, TArray<FTransform>> Sets;
	for (int32 i = 0; i < S.nThings; ++i)
	{
		const Thing& T = S.things[i]; if (!IsLane(T.kind)) continue; const FVector At = Where(T); const FTransform X(FRotator(0, T.dir * 90, 0), At); int32 From;
		if (T.kind == Kind::Gate)
		{
			const float Side = T.flip ? 1.f : -1.f; Sets.FindOrAdd(TEXT("BeltGate")).Add(X); Sets.FindOrAdd(TEXT("BeltTile_Surface")).Add(X);
			Sets.FindOrAdd(TEXT("BeltGate_Arm")).Add(FTransform(FRotator(0, T.flip ? -32 : 32, 0), FVector(-30, 38 * Side, 48)) * X); Sets.FindOrAdd(FString::Printf(TEXT("BeltGate_Lens#%d"), int32(T.round))).Add(X);
		}
		else if (T.kind == Kind::Splitter) { Sets.FindOrAdd(TEXT("BeltSplit")).Add(X); Sets.FindOrAdd(TEXT("BeltSplit_Plate")).Add(FTransform(FVector(0, 0, 45)) * X); }
		else if (IsTurn(*Rules, i, From))
		{
			const FTransform C(FRotator(0, From * 90, 0), At, FVector(1, (From + 1) % 4 == T.dir ? 1 : -1, 1));       // the mesh turns from +X toward +Y; mirrored for the other hand
			Sets.FindOrAdd(TEXT("BeltTurn")).Add(C); Sets.FindOrAdd(TEXT("BeltTurn_Surface")).Add(C);
		}
		else { Sets.FindOrAdd(TEXT("BeltTile")).Add(X); Sets.FindOrAdd(TEXT("BeltTile_Surface")).Add(X); }
	}
	for (auto& C : LaneComps) if (!Sets.Contains(C.Key) && C.Value) C.Value->ClearInstances();
	for (auto& K : Sets)
	{
		auto& C = LaneComps.FindOrAdd(K.Key);
		if (!C)
		{
			FString Name = K.Key, Tint; K.Key.Split(TEXT("#"), &Name, &Tint);
			const FString Use = WCA::Mesh(Name) ? Name : Name == TEXT("BeltTurn") || Name == TEXT("BeltGate") || Name == TEXT("BeltSplit") ? TEXT("BeltTile") : Name == TEXT("BeltTurn_Surface") ? TEXT("BeltTile_Surface") : Name;
			UStaticMesh* M = WCA::Mesh(Use); if (!M) continue;
			C = WCA::AddInstanced(this, RootComponent, M, !Name.EndsWith(TEXT("_Surface")) && Tint.IsEmpty(), true); C->SetHasPerInstancePrevTransforms(false);
			if (!Tint.IsEmpty()) if (auto* D = C->CreateDynamicMaterialInstance(0))
			{
				const FLinearColor L = WCA::RoundColor(Round(FMath::Clamp(FCString::Atoi(*Tint), 0, 7))); D->SetVectorParameterValue(TEXT("Glow"), L); D->SetVectorParameterValue(TEXT("Tint"), L); D->SetScalarParameterValue(TEXT("Strength"), 5);
			}
		}
		C->ClearInstances(); C->AddInstances(K.Value, false, true, false);
	}
}

void AWCYard::SyncWall()
{
	const State& S = Rules->Get(); const int32 Now = S.wallTier * 1000 + S.wallA * 20 + S.wallN; if (Now == WallShown) return; WallShown = Now;
	for (auto& P : WallParts) if (P) P->DestroyComponent();
	WallParts.Reset(); const FString Name = FString::Printf(TEXT("Wall_T%d"), S.wallTier + 1);
	auto Solid = [&](const FVector& At, const FVector& Size) { WallParts.Add(WCA::AddBox(this, RootComponent, At, FRotator::ZeroRotator, Size, TEXT("M_Metal"), false, true)); };
	for (int32 k = 0; k < kSections; ++k)
	{
		const float Y = float(SectionY(k));
		if (!Rules->HasWall(k)) { WallParts.Add(Part(TEXT("FencePanel"), FVector(6, Y, 0), 0, false)); continue; }
		WallParts.Add(Part(Name, FVector(0, Y, 0))); WallParts.Add(Part(Rules::RampAt(k) ? TEXT("Wall_WalkOpen") : TEXT("Wall_Walkway"), FVector(0, Y, 0), 0, false));
		if (S.emplacement >= 0 && WCA::Mesh(TEXT("Emp_Rail"))) WallParts.Add(Part(TEXT("Emp_Rail"), FVector(EmplacementX, Y, DeckZ), 0, false));
		if (S.wallTier >= 1) for (float d : {-100.f, 100.f}) WallParts.Add(Part(TEXT("Wall_Wire"), FVector(190, Y + d, 0), d * .02f, false));
		if (!Rules::RampAt(k)) continue;
		const float Len = FMath::Sqrt(380.f * 380 + 160 * 160), Deg = FMath::RadiansToDegrees(FMath::Atan2(160.f, 380.f));
		WallParts.Add(WCA::AddBox(this, RootComponent, FVector(-350, Y, 76), FRotator(Deg, 0, 0), FVector(Len, 110, 8), TEXT("M_Metal"), true, true));
		for (float s : {-1.f, 1.f}) WallParts.Add(WCA::AddBox(this, RootComponent, FVector(-350, Y + s * 56, 82), FRotator(Deg, 0, 0), FVector(Len, 5, 16), TEXT("M_Hazard"), true, true));
	}
	Solid(FVector(20, 0, 250), FVector(70, 5200, 500));                       // nobody goes over
	if (S.wallN <= 0) return;
	const float A = float(SectionY(S.wallA)) - 200, B = float(SectionY(S.wallA + S.wallN - 1)) + 200; Solid(FVector(-96, (A + B) / 2, 153), FVector(128, B - A, 12));
	// The rail along the back of the deck, broken where a ramp arrives.
	float Y = A; for (int32 k = S.wallA; k < S.wallA + S.wallN; ++k) if (Rules::RampAt(k)) { const float R = float(SectionY(k)); Solid(FVector(-154, (Y + R - 66) / 2, 210), FVector(8, R - 66 - Y, 110)); Y = R + 66; }
	Solid(FVector(-154, (Y + B) / 2, 210), FVector(8, B - Y, 110)); for (float E : {A, B}) Solid(FVector(-96, E, 210), FVector(120, 8, 110));
	if (Horde) { Horde->WallMinY = A + 45; Horde->WallMaxY = B - 45; }
}

void AWCYard::SyncHoses()
{
	// Each hopper shows which turrets it can reach: a hose apiece.
	const State& S = Rules->Get(); uint32 K = Rules->Version(); TArray<TPair<int32, int32>> Links;
	for (int32 i = 0; i < S.nThings; ++i) if (IsTurret(S.things[i].kind)) { const int h = Rules->HopperFor(TurretDef(S.things[i].kind).round, MountY(S.things[i].x)); if (h >= 0) { Links.Add({h, i}); K = HashCombine(K, h * 1000 + i); } }
	if (K == HoseKey) return;
	HoseKey = K; for (auto& H : Hoses) if (H) H->DestroyComponent();
	Hoses.Reset(); TMap<int32, int32> Used;
	for (auto& L : Links)
	{
		const FVector H = Where(S.things[L.Key]), T = Where(S.things[L.Value]); const int32 n = Used.FindOrAdd(L.Key)++; const FVector From = H + FVector(94, -60 + 40 * (n % 4), 60);
		const float Z = 14 + 9.f * (n % 4), Along = FMath::Max(float(From.X) + 40, -188 - 9.f * (n % 5));
		Hose({From, From + FVector(26, 0, -14), FVector(Along, FMath::Lerp(From.Y, T.Y, .4), Z), FVector(-172, T.Y + 14, Z + 18), FVector(-168, T.Y + 12, 150), FVector(-140, T.Y + 10, 262), FVector(-30, T.Y + 6, 288), T + FVector(-14, 4, 12)});
	}
}

void AWCYard::SyncHeaps()
{
	const State& S = Rules->Get();
	for (int32 i = 0; i < S.nThings; ++i)
	{
		const Thing& T = S.things[i]; FWCView& V = Views[i]; if (T.kind != Kind::Bay && T.kind != Kind::Hopper) continue;
		const bool bBay = T.kind == Kind::Bay, bSet = T.round != Round::Count; const auto& Spots = bBay ? HeapSpots : BinSpots;
		if (V.HeapRound != T.round || (!bSet && V.HeapShown == -1))
		{
			V.HeapRound = T.round; if (V.Heap) V.Heap->DestroyComponent();
			V.Heap = nullptr; V.HeapShown = -2; if (V.Mound) V.Mound->DestroyComponent(); V.Mound = nullptr;
			if (V.Label)
			{
				if (V.Plate) V.Plate->SetText(FText::FromString(bSet ? WCA::RoundName(T.round).ToString().ToUpper() : FString(TEXT("VACANT")))), V.Plate->SetWorldSize(T.round == Round::Slug || T.round == Round::Rail ? 21 : 30);
				V.Label->SetText(FText::FromString(bSet ? WCA::RoundName(T.round).ToString().ToUpper() : FString(bBay ? TEXT("VACANT") : TEXT("EMPTY"))));
				V.Label->SetTextRenderColor(!bBay ? FColor(26, 25, 22) : bSet ? WCA::RoundColor(T.round).ToFColor(true) : FColor(120, 116, 104)); V.Label->SetWorldSize(!bBay ? 20 : T.round == Round::Slug || T.round == Round::Rail ? 34 : 52);
			}
			if (bSet)
			{
				if (bBay) if (const FString M = FString(TEXT("Heap_")) + WCA::RoundId(T.round); WCA::Mesh(M)) { V.Mound = WCA::AddMesh(this, V.Parts[0], M, FTransform(FRotator(-7.05f, 0, 0), FVector(-3, 0, 103.1f))); V.Mound->SetVisibility(false); }
				V.Heap = WCA::AddInstanced(this, V.Parts[0], RoundComps[int(T.round)]->GetStaticMesh()); V.Heap->SetHasPerInstancePrevTransforms(false); V.Heap->SetCullDistances(6000, 7000);
				TArray<FTransform> H; H.Init(Hidden, Spots.Num()); V.Heap->AddInstances(H, false, false, false); V.HeapShown = 0;
			}
		}
		if (!V.Heap) continue;
		// A full bay is one mound of its own caliber; loose rounds only until there are enough to make one.
		if (V.Mound) { const bool bMound = T.n > 40; if (bMound) V.Mound->SetRelativeScale3D(FVector(1, 1, FMath::Clamp(FMath::Sqrt(T.n / 1600.f), .16f, 1.f))); if (V.Mound->IsVisible() != bMound) V.Mound->SetVisibility(bMound); }
		const double n = V.Mound && T.n > 40 ? 0 : T.n; const int32 Max = Spots.Num(), Want = FMath::Min(Max, bBay ? (n <= 40 ? int32(n) : int32(40 + (Max - 40) * FMath::Min(1., FMath::Sqrt((n - 40) / 2600)))) : (n <= 20 ? int32(n) : int32(20 + (Max - 20) * n / kHopperCap)));
		if (Want == V.HeapShown) continue;
		for (int32 k = FMath::Min(Want, V.HeapShown); k < FMath::Max(Want, V.HeapShown); ++k) V.Heap->UpdateInstanceTransform(k, k < Want ? Spots[k] : Hidden, false, false, true);
		V.Heap->MarkRenderStateDirty(); V.HeapShown = Want;
	}
}

// ---------------------------------------------------------------- moving rounds
void AWCYard::Toss(Round R, const FVector& From, const FVector& To, float Sec, float Arc, bool bShow) { if (bShow && Flights.Num() < 700) Flights.Add({R, From, To, 0, FMath::Max(.05f, Sec), Arc, RF(Rng, -900.f, 900.f)}); }
void AWCYard::Sorted(Round R, int32 N, int32 Id) { if (Id >= 0 && Id < Rules->Get().nThings) Fx->Play(TEXT("Round_Bin"), 8, Where(Rules->Get().things[Id]), .32f, .05f, 1800); }
void AWCYard::InGrabs(std::array<int, kRounds>& Out) const { for (auto& V : Views) for (Round R : V.InGrab) ++Out[int(R)]; }
int32 AWCYard::IdleTurrets(Round* Which) const { int32 n = 0; for (auto& V : Views) if (IsTurret(V.Was.kind) && V.bDry) { ++n; if (Which) *Which = TurretDef(V.Was.kind).round; } return n; }

void AWCYard::RunCrane(FWCView& V, int32 Id, float Dt)
{
	if (!V.Jib) return;
	const Thing& T = Rules->Get().things[Id]; auto& Queue = Rules->queues[Id];
	const FTransform Me(FRotator(0, T.dir * 90, 0), Where(T)); const FVector Base = Me.TransformPosition(FVector(-150, 0, 0)), Mouth = Me.TransformPosition(FVector(100, 0, 0));
	const float Rate = float(Rules->DiggerRate()), Cycle = 7.f / (1 + .10f * Rules->Get().perks[int(Perk::Digger)]);
	if (!Queue.empty() && V.Motor) { V.Turn = FMath::Fmod(V.Turn + Dt * 700, 360.f); V.Motor->SetRelativeRotation(FRotator(0, 0, V.Turn)); }
	if (V.CraneT < 0) { V.CraneT = FMath::Min(0.f, V.CraneT + Dt); return; }
	if (V.CraneT == 0)
	{
		if (Queue.size() > size_t(Rate * Cycle * 1.3f + 12) || Rules->Get().phase != Phase::Work || Rules->PileLeft() <= 0) { V.bNothing = false; return; }
		V.GrabAt = Pile->FindDigSpot(*Rules, Rng, Rules->DeepestLayer(), Base, CraneMin, CraneMax); V.bNothing = V.GrabAt.IsZero(); if (V.bNothing) { V.CraneT = -1.5f; return; }
		V.bBitten = false;
	}
	V.CraneT += Dt / Cycle; const float t = V.CraneT; auto Ease = [](float a) { a = FMath::Clamp(a, 0.f, 1.f); return a * a * (3 - 2 * a); };
	const FVector ToPile = V.GrabAt - Base, ToMouth = Mouth - Base; const float YP = float(ToPile.Rotation().Yaw), YH = float(ToMouth.Rotation().Yaw), Swing = FRotator::NormalizeAxis(YP - YH);
	const float XP = FMath::Clamp(float(ToPile.Size2D()), CraneMin, CraneMax) / Crane, XH = float(ToMouth.Size2D()) / Crane, Low = FMath::Clamp((750 * Crane - float(V.GrabAt.Z)) / Crane / 100 - 2.0f, .5f, 5.6f);
	const float Out = Ease(t / .28f), Back = Ease((t - .56f) / .28f), At = Out - Back, Yaw = YH + Swing * At, X = FMath::Lerp(XH, XP, At);
	const float Hang = FMath::Lerp(.5f, Low, Ease((t - .28f) / .12f) - Ease((t - .46f) / .10f)), Open = FMath::Clamp(Ease((t - .24f) / .06f) - Ease((t - .40f) / .05f) + Ease((t - .87f) / .04f) - Ease((t - .97f) / .03f), 0.f, 1.f);
	if (!V.bBitten && t > .43f)
	{
		V.bBitten = true; const int32 Want = FMath::Clamp(FMath::CeilToInt32(Rate * Cycle * 1.15f), 6, 900); int32 Got = 0, Here = 0; FVector Spot = V.GrabAt;
		for (int32 k = 0; k < Want; ++k)
		{
			// It rakes: when one spot runs thin it takes the rest from beside it.
			if (Here >= 8 || !Pile->CanDig(Spot, *Rules)) { if (Here) Pile->Dig(Spot, Here, *Rules); Here = 0; if (!Pile->CanDig(Spot, *Rules)) Spot = Pile->FindDigSpot(*Rules, Rng, Rules->DeepestLayer(), Base, CraneMin, CraneMax); if (Spot.IsZero()) break; }
			Round R; Result Res = Rules->Dig(FMath::Min(Pile->LayerAt(Spot), Rules->DeepestLayer()), Rng.FRand(), R);
			for (int32 L = 0; L < kLayers && Res != Result::Ok; ++L) Res = Rules->Dig(L, Rng.FRand(), R);
			if (Res != Result::Ok) break;
			V.InGrab.Add(R); ++Got; ++Here;
		}
		if (Here && !Spot.IsZero()) Pile->Dig(Spot, Here, *Rules);
		if (V.Load) { V.Load->SetStaticMesh(WCA::Mesh(FString::Printf(TEXT("Pile_L%d"), Pile->LayerAt(V.GrabAt)))); V.Load->SetVisibility(Got > 0); }
		Fx->Dust(V.GrabAt + FVector(0, 0, 20), 60); Fx->Play(TEXT("Brass_Cascade"), 1, V.GrabAt, .4f, .5f, 3000);
	}
	if (t > .88f && V.InGrab.Num())
	{
		if (V.Load) V.Load->SetVisibility(false);
		int32 n = 0; const FVector From = Mouth + FVector(0, 0, 400);
		for (Round R : V.InGrab) { Queue.push_back(R); if (++n < 50) Toss(R, From + FVector(RF(Rng, -45.f, 45.f), RF(Rng, -45.f, 45.f), RF(Rng, 0.f, 80.f)), Mouth + FVector(RF(Rng, -70.f, 70.f), RF(Rng, -70.f, 70.f), 235), RF(Rng, .35f, .8f), 0); }
		V.InGrab.Reset(); Fx->Play(TEXT("Brass_Cascade"), 1, Mouth, .5f, .3f, 3200);
	}
	V.Jib->SetRelativeRotation(FRotator(0, Yaw - T.dir * 90, 0)); V.Trolley->SetRelativeLocation(FVector(X, 0, 330)); V.Grab->SetRelativeLocation(FVector(0, 0, -50 - Hang * 100));
	for (auto& C : V.Cables) C->SetRelativeScale3D(FVector(1, 1, Hang));
	V.ClawL->SetRelativeRotation(FRotator(-34 * Open, 0, 0)); V.ClawR->SetRelativeRotation(FRotator(34 * Open, 0, 0)); if (V.CraneT >= 1) V.CraneT = 0;
}

void AWCYard::MoveRounds(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCYard_MoveRounds); const State& S = Rules->Get();
	for (int32 i = Flights.Num() - 1; i >= 0; --i)
	{
		FFlight& F = Flights[i]; F.T += Dt; const float a = F.T / F.Dur; if (a >= 1) { Flights.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		RoundPools[int(F.R)].Add(F.Slot, FTransform(FRotator(F.Spin * a, F.Spin * .6f * a, 0), FMath::Lerp(F.From, F.To, a) + FVector(0, 0, 4 * F.Arc * a * (1 - a)), FVector(2)));
	}
	for (int32 i = 0; i < S.nThings; ++i)
	{
		Lane& L = Rules->lanes[i]; if (!L.n) continue; const FVector C = Where(S.things[i]) + FVector(0, 0, BeltTop);
		for (int32 k = 0; k < L.n; ++k)
		{
			Item& It = L.it[k]; const FVector In(DX[It.in], DY[It.in], 0), Out(DX[It.out], DY[It.out], 0); FVector P, D = Out; const float p = FMath::Min(It.p, 1.f);
			if (It.in == It.out) P = C + In * (p - .5f) * 100;
			else { const float a = p * HALF_PI; P = C + (Out - In) * 50 - Out * 50 * FMath::Cos(a) + In * 50 * FMath::Sin(a); D = Out * FMath::Sin(a) + In * FMath::Cos(a); }
			// A batch shows a little larger than a single round. The slot gives each item its own lean and offset.
			const FVector Side(-D.Y, D.X, 0); const int32 Look = FMath::Max(0, int32(It.slot));
			RoundPools[int(It.round)].Add(It.slot, FTransform(FRotator(0, D.Rotation().Yaw + 70 + Look % 5 * 9, 0), P + Side * (Look % 7 - 3) * 6.f, FVector(2.0f + .22f * (FMath::Min<int32>(It.n, 4) - 1))));
		}
	}
}

// ---------------------------------------------------------------- turrets
void AWCYard::Fire(FWCView& V, const Thing& T)
{
	const GunDef& D = TurretDef(T.kind); const float Dmg = float(Rules->TurretDamage(T.kind)); const FVector Chest = Horde->Chest(V.Target), Muzzle = V.Rig.Muzzle();
	const FVector Dir = (Chest - Muzzle).GetSafeNormal(); const float Dist = float(FVector::Dist(Chest, Muzzle)); TArray<FWCHit> Hits; const FLinearColor Glow = WCA::RoundColor(D.round) * .4f + FLinearColor(1, .6f, .3f) * .6f;
	V.Rig.Kick(); Rules->Noise(MountY(T.x), D.round); ++ShotsFired;
	switch (T.kind)
	{
	case Kind::T556: case Kind::T9: case Kind::TMG:
	{
		const bool bHit = Rng.FRand() < FMath::Lerp(.95f, .6f, Dist / D.range); FVector End = Chest + FVector(RF(Rng, -12.f, 12.f), RF(Rng, -16.f, 16.f), RF(Rng, -30.f, 35.f));
		if (bHit) { Horde->Damage(V.Target, Dmg, Muzzle); Fx->Blood(End, Dir); Fx->Play(TEXT("Impact_Flesh"), 5, End, .4f, .08f, 2500); }
		else { End += Dir * 300 + FVector(0, RF(Rng, -90.f, 90.f), -110); Fx->Dust(FVector(End.X, End.Y, WCHillZ(End.X, End.Y) + 5), 26); }
		Fx->Tracer(Muzzle, End, Glow, T.kind == Kind::TMG ? 3.f : 1.8f);
		if (T.kind == Kind::T556) Fx->Play(TEXT("Rifle_556"), 4, Muzzle, .42f, .05f, 7000); else if (T.kind == Kind::T9) Fx->Play(TEXT("SMG_9mm"), 3, Muzzle, .32f, .06f, 5000); else Fx->Play(TEXT("MachineGun_762"), 4, Muzzle, .42f, .06f, 9000);
		break;
	}
	case Kind::TSlug: Horde->HitRay(Muzzle, Dir, D.maxHits, Dmg, Hits, 14); Fx->Tracer(Muzzle, Muzzle + Dir * (Dist + 250), Glow, 3.2f); Fx->Play(TEXT("Shotgun"), 4, Muzzle, .45f, .06f, 6000); break;
	case Kind::THeavy: Horde->HitRay(Muzzle, Dir, D.maxHits, Dmg, Hits, 12); Fx->Tracer(Muzzle, Muzzle + Dir * (Dist + 900), Glow, 5); Fx->Play(TEXT("Heavy_50"), 4, Muzzle, .55f, .07f, 12000); break;
	case Kind::TGL: Shells.Add({Muzzle, FVector(Chest.X - 60, Chest.Y, WCHillZ(Chest.X, Chest.Y) + 10), 0, FMath::Max(.25f, Dist / 4200), Dmg}); Fx->Play(TEXT("Launcher_40mm"), 4, Muzzle, .6f, .08f, 6000); break;
	default: break;
	}
	for (const FWCHit& H : Hits) Fx->Blood(H.Point, Dir);
	const bool bBig = T.kind >= Kind::TMG; Fx->Flash(Muzzle, Dir, bBig ? .7f : .35f, bBig);
	if (T.kind != Kind::TGL) Fx->Casing(D.round, Muzzle - Dir * 40, FVector(-90, RF(Rng, -40.f, 40.f), RF(Rng, 90.f, 170.f)));
}

void AWCYard::RunTurrets(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCYard_Turrets); const State& S = Rules->Get();
	for (int32 i = 0; i < S.nThings; ++i)
	{
		const Thing& T = S.things[i]; if (!IsTurret(T.kind)) continue;
		FWCView& V = Views[i]; const GunDef& D = TurretDef(T.kind); V.Cool -= Dt; V.Rig.Advance(Dt); if (S.phase != Phase::Work) continue;
		auto Turn = [&](float Y, float P, float Speed) { V.Yaw = FMath::FInterpTo(V.Yaw, Y, Dt, Speed); V.Pitch = FMath::FInterpTo(V.Pitch, P, Dt, Speed); V.Rig.Aim(V.Yaw, V.Pitch); };
		if (V.Reload > 0) { V.Reload -= Dt; Turn(V.Yaw, -10, 4); continue; }
		int& Mag = Rules->Magazine(i);
		if (Mag <= 0)
		{
			Mag = 3 * Rules->DrawAt(D.round, MountY(T.x), FMath::Max(1, D.magazine / 3)); V.bDry = Mag <= 0;
			if (V.bDry) Turn(V.Yaw, -26, 1.5f); else V.Reload = 1.1f;             // empty: it hangs its head
			continue;
		}
		V.bDry = false; const FVector Pos = Where(T);
		if (!Horde->IsTarget(V.Target) || (V.Rethink -= Dt) <= 0) { V.Rethink = 1.2f + V.Seed * .08f; V.Target = Horde->FindTarget(FVector2D(Pos.X, Pos.Y), D.range, 900, V.Seed); }
		if (V.Target < 0) { Turn(FMath::Sin(GetWorld()->GetTimeSeconds() * .35f + V.Seed * 3) * 34, -2, 1.4f); continue; }
		const FVector To = Horde->Chest(V.Target) - (Pos + FVector(0, 0, 30)); const float WY = float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))), WP = float(FMath::RadiansToDegrees(FMath::Atan2(To.Z, To.Size2D())));
		Turn(WY, WP, 7); if (V.Cool > 0 || FMath::Abs(V.Yaw - WY) > 6) continue;
		V.Cool = FMath::Max(V.Cool, -Dt) + float(1 / Rules->TurretRate(T.kind)) * RF(Rng, .9f, 1.1f); --Mag; Fire(V, T);
	}
	for (int32 i = Shells.Num() - 1; i >= 0; --i)
	{
		FShell& P = Shells[i]; P.T += Dt; const float a = P.T / P.Dur; const FVector At = FMath::Lerp(P.From, P.To, FMath::Min(a, 1.f)) + FVector(0, 0, 600 * a * (1 - a));
		if (a >= 1) { Horde->HitArea(P.To, 420, P.Damage, 9); Fx->Explosion(P.To, 200); Fx->Play(TEXT("Explosion_40mm"), 4, P.To, .7f, .08f, 12000); Shells.RemoveAtSwap(i); }
		else { RoundPools[int(Round::R40mm)].Add(P.Slot, FTransform(FRotator(40 - 80 * a, 0, 0), At, FVector(1.6))); if (Rng.FRand() < .5f) Fx->Puff(At, FVector::ZeroVector, 9, .5f, FLinearColor(.3f, .3f, .3f, .35f)); }
	}
}

void AWCYard::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCYard_Advance); if (!Rules) return; const State& S = Rules->Get();
	if (SeenVersion != Rules->Version() || Views.Num() != S.nThings) { SeenVersion = Rules->Version(); SyncThings(); SyncLanes(); SyncTimer = 0; }
	if (S.emplacement != HeavyStage)
	{
		HeavyStage = S.emplacement; Heavy.Destroy(); for (auto& P : CartParts) if (P) P->DestroyComponent();
		CartParts.Reset(); WallShown = -1;                                    // the rail appears with the gun
		if (HeavyStage >= 0)
		{
			if (WCA::Mesh(TEXT("Emp_Cart"))) CartParts.Add(WCA::AddMesh(this, Cart, TEXT("Emp_Cart"), FTransform::Identity));
			CartParts.Add(WCA::AddBox(this, Cart, FVector(5, 0, 34), FRotator::ZeroRotator, FVector(68, 88, 28), TEXT("M_Metal"), true, false)); Heavy.BuildEmplacement(this, Cart, FTransform(FVector(0, 0, 48)), HeavyStage);
		}
	}
	if ((SyncTimer -= Dt) <= 0) { SyncTimer = .2f; SyncWall(); SyncHeaps(); SyncHoses(); }
	if (HeavyStage >= 0) { Cart->SetRelativeLocation(EmplacementAt()); Heavy.Advance(Dt); }
	for (auto& P : RoundPools) P.Begin();
	for (int32 i = 0; i < S.nThings; ++i) if (S.things[i].kind == Kind::Digger) RunCrane(Views[i], i, Dt);
	MoveRounds(Dt); RunTurrets(Dt);
	for (auto& P : RoundPools) P.End();
}

FString AWCYard::DebugLine() const
{
	int32 T = 0, L = 0; FString D; for (int32 i = 0; i < Views.Num(); ++i) { auto& V = Views[i]; T += IsTurret(V.Was.kind); L += IsLane(V.Was.kind); if (V.Was.kind == Kind::Digger && i < int32(Rules->queues.size())) D += FString::Printf(TEXT(" digger q %d idle %d rate %.0f"), int32(Rules->queues[i].size()), V.bNothing, Rules->DiggerRate()); if (V.Was.kind == Kind::Bay) D += FString::Printf(TEXT(" b%d:%d"), int32(V.Was.round), V.Was.n); }
	return FString::Printf(TEXT("things %d, turrets %d (dry %d), belts %d, flights %d, on belts %lld, loose %lld,%s"), Views.Num(), T, IdleTurrets(), L, Flights.Num(), (long long)Rules->OnBelts(), (long long)LooseN, *D);
}
