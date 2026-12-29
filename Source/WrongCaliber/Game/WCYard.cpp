#include "Game/WCYard.h"
#include "Game/WCFx.h"
#include "Game/WCHorde.h"
#include "Game/WCPile.h"
#include "WrongCaliber.h"
#include "Animation/AnimSequence.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SplineMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

using namespace wc;
static FORCEINLINE float RF(FRandomStream& R, float A, float B) { return float(R.FRandRange(A, B)); }

// ---------------------------------------------------------------- gun rigs
float FWCGunRig::PivotZ(Gun G) { return G == Gun::HeavyGun ? 116 : G == Gun::Launcher ? 70 : G == Gun::Railgun ? 125 : 62; }
float FWCGunRig::MuzzleX(Gun G) { return G == Gun::HeavyGun ? 140 : G == Gun::Launcher ? 46 : G == Gun::Railgun ? 232 : 79; }

void FWCGunRig::Destroy()
{
	for (auto& P : Parts) if (P) P->DestroyComponent();
	for (auto* C : {Drum.Get(), Barrel.Get(), Pitch.Get(), Yaw.Get(), Root.Get()}) if (C) C->DestroyComponent();
	*this = FWCGunRig();
}
void FWCGunRig::Build(AActor* Owner, USceneComponent* Parent, const FTransform& At, Gun G, int32 InTier)
{
	Destroy(); Type = G; Tier = InTier;
	auto Node = [&](USceneComponent* P, const FVector& L) { USceneComponent* C = NewObject<USceneComponent>(Owner); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocation(L); C->RegisterComponent(); return C; };
	auto Mesh = [&](const TCHAR* Name, USceneComponent* P, const FVector& Off) { Parts.Add(WCA::AddMesh(Owner, P, Name, FTransform(Off))); };
	const FVector Piv(0, 0, PivotZ(G));
	Root = Node(Parent, FVector::ZeroVector); Root->SetRelativeTransform(At);
	Yaw = Node(Root, FVector::ZeroVector); Pitch = Node(Yaw, Piv); Barrel = Node(Pitch, FVector::ZeroVector); Drum = Node(Pitch, FVector(0, 0, G == Gun::Launcher ? -2 : 0));
	const TCHAR* Pre = G == Gun::HeavyGun ? TEXT("HeavyGun") : G == Gun::Launcher ? TEXT("GL40") : G == Gun::Railgun ? TEXT("Rail") : TEXT("MG762");
	auto Nm = [&](const TCHAR* S) { return FString(Pre) + S; };
	auto M = [&](const TCHAR* S, USceneComponent* P, const FVector& Off) { Mesh(*Nm(S), P, Off); };
	if (G == Gun::HeavyGun) { M(TEXT("_Base"), Root, FVector::ZeroVector); M(TEXT("_Yoke"), Yaw, FVector::ZeroVector); M(TEXT("_Body"), Pitch, -Piv); M(TEXT("_Barrel"), Barrel, -Piv); M(TEXT("_Belt"), Pitch, -Piv); }
	else if (G == Gun::Launcher) { M(TEXT("_Mount"), Root, FVector::ZeroVector); M(TEXT("_Yoke"), Yaw, FVector::ZeroVector); M(TEXT("_Gun"), Pitch, -Piv); M(TEXT("_Barrel"), Barrel, -Piv); M(TEXT("_Drum"), Drum, FVector(0, 0, -68)); }
	else if (G == Gun::Railgun) { M(TEXT("_Mount"), Root, FVector::ZeroVector); M(TEXT("_Yoke"), Yaw, FVector::ZeroVector); M(TEXT("_Gun"), Pitch, -Piv); M(TEXT("_Coils"), Pitch, -Piv); M(TEXT("_Rack"), Pitch, -Piv); }
	else { M(TEXT("_Mount"), Root, FVector::ZeroVector); M(TEXT("_Nest"), Root, FVector::ZeroVector); M(TEXT("_Strut"), Yaw, FVector::ZeroVector); M(TEXT("_Gun"), Barrel, -Piv); M(TEXT("_Belt"), Pitch, -Piv); }
	if (Tier >= 1) M(TEXT("_Kit2"), Pitch, -Piv);
	if (Tier >= 2) M(TEXT("_Kit3"), Pitch, -Piv);
}
void FWCGunRig::Aim(float Y, float P) { if (Yaw) { Yaw->SetRelativeRotation(FRotator(0, Y, 0)); Pitch->SetRelativeRotation(FRotator(P, 0, 0)); } }
void FWCGunRig::Kick() { Recoil = 1; DrumGoal += 60; }
void FWCGunRig::Advance(float Dt)
{
	if (!Barrel) return;
	if (Recoil > 0) { Recoil = FMath::Max(0.f, Recoil - Dt * 12); Barrel->SetRelativeLocation(FVector(-(Type == Gun::Railgun ? 10.f : Type == Gun::MachineGun ? 1.2f : 3.f) * Recoil, 0, 0)); }
	if (DrumAngle < DrumGoal) { DrumAngle = FMath::Min(DrumGoal, DrumAngle + Dt * 360); if (Type == Gun::Launcher) Drum->SetRelativeRotation(FRotator(0, 0, DrumAngle)); }
}
FVector FWCGunRig::Muzzle() const { return Pitch ? Pitch->GetComponentTransform().TransformPosition(FVector(MuzzleX(Type), 0, Type == Gun::HeavyGun ? 5.5 : 0)) : FVector::ZeroVector; }

// ---------------------------------------------------------------- the yard
namespace
{
	constexpr float LineLength = 1200, FeedStart = -1354, FeedLength = 1000, BeltTop = 79, BeltSpeed = 110;
	constexpr int32 HeapMax = 420, RackMax = 90;
	const float GuardY[kGuardSlots] = {-300, 300, -780, 780, -420, 420, -900, 900, -1380, 1380, -1020, 1020, -1500, 1500, -1620, 1620, -1980, 1980, -2100, 2100, -2220, 2220};
	const float MountY[kMountSlots] = {-600, 600, -1200, 1200, -1800, 1800};
	enum EAnim : int8 { Aim, Bored, Shoot, Reloading };
	const TCHAR* GuardName(Gun G) { return G == Gun::SmgGuard ? TEXT("SMG") : G == Gun::ShotgunPost ? TEXT("Shotgun") : TEXT("Rifle"); }
	float RangeOf(Gun G) { static const float R[] = {5200, 3000, 1900, 6200, 7800, 5200, 9400}; return R[int(G)]; }
}

AWCYard::AWCYard() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); for (int32 i = 0; i < 8; ++i) HeapShown[i] = RackShown[i] = -1; }

UStaticMeshComponent* AWCYard::Part(const FString& Name, const FVector& At, float Yaw, bool bCollide) { return WCA::AddMesh(this, RootComponent, Name, FTransform(FRotator(0, Yaw, 0), At), bCollide); }

void AWCYard::Sign(const FString& Text, const FVector& At, float Yaw, float Size, FColor Color)
{
	UTextRenderComponent* T = NewObject<UTextRenderComponent>(this); T->SetupAttachment(RootComponent); T->SetText(FText::FromString(Text)); T->SetWorldSize(Size); T->SetTextRenderColor(Color);
	T->SetHorizontalAlignment(EHTA_Center); T->SetVerticalAlignment(EVRTA_TextCenter); T->SetRelativeLocationAndRotation(At, FRotator(0, Yaw, 0));
	T->SetCastShadow(false); T->RegisterComponent(); AddInstanceComponent(T);
}

void AWCYard::Hose(const TArray<FVector>& P, UMaterialInterface* Mat)
{
	UStaticMesh* Tube = WCA::Mesh(TEXT("HoseTube")); if (!Tube) Tube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	for (int32 i = 0; i + 1 < P.Num(); ++i)
	{
		auto Tan = [&](int32 k) { const FVector A = P[FMath::Max(0, k - 1)], B = P[FMath::Min(P.Num() - 1, k + 1)]; return (B - A) * .5; };
		USplineMeshComponent* S = NewObject<USplineMeshComponent>(this); S->SetMobility(EComponentMobility::Movable); S->SetStaticMesh(Tube);
		if (Mat) S->SetMaterial(0, Mat);
		S->SetForwardAxis(ESplineMeshAxis::Z, false); S->SetStartScale(FVector2D(.16, .16), false); S->SetEndScale(FVector2D(.16, .16), false);
		S->SetStartAndEnd(P[i], Tan(i), P[i + 1], Tan(i + 1), true); S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		S->SetupAttachment(RootComponent); S->RegisterComponent(); AddInstanceComponent(S); LineParts[1].Add(S);
	}
}

void AWCYard::Setup(wc::Rules* InRules, AWCHorde* InHorde, AWCPile* InPile, AWCFx* InFx)
{
	Rules = InRules; Horde = InHorde; Pile = InPile; Fx = InFx; Rng.Initialize(31);

	// Heap shape: rounds dropped in a half cone against the back of the bay. Lowest first, so a small count is a small pile.
	for (int32 i = 0; i < HeapMax * 3; ++i)
	{
		const float a = RF(Rng, 0.f, 2 * PI), r = FMath::Sqrt(Rng.FRand()); const float h = (1 - r) * Rng.FRand();
		HeapSpots.Add(FTransform(FRotator(RF(Rng, -35.f, 35.f), RF(Rng, 0.f, 360.f), 0), FVector(FMath::Cos(a) * r * 62 - 4, FMath::Sin(a) * r * 88, 24 + h * 105), FVector(2.4f)));
	}
	HeapSpots.Sort([](const FTransform& A, const FTransform& B) { return A.GetLocation().Z < B.GetLocation().Z; });
	{ TArray<FTransform> Thin; for (int32 i = 0; i < HeapSpots.Num(); i += 3) Thin.Add(HeapSpots[i]); HeapSpots = Thin; }
	for (int32 i = 0; i < RackMax; ++i)
		RackSpots.Add(FTransform(FRotator(RF(Rng, -12.f, 12.f), RF(Rng, -20.f, 20.f), 0), FVector(RF(Rng, -20.f, 20.f), RF(Rng, -56.f, 56.f), 48 + 22.f * i / RackMax), FVector(1.9f)));

	for (int32 r = 0; r < kRounds; ++r)
	{
		UStaticMesh* M = WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(Round(r))); if (!M) M = WCA::Mesh(FString(TEXT("Ammo_")) + WCA::RoundId(Round(r)));
		RoundComps.Add(WCA::AddInstanced(this, RootComponent, M)); RoundPools[r].Comp = RoundComps[r];
		HeapComps.Add(WCA::AddInstanced(this, RootComponent, M)); RackComps.Add(WCA::AddInstanced(this, RootComponent, M));
		RoundComps[r]->SetCullDistances(5000, 6000); HeapComps[r]->SetCullDistances(6000, 7000); RackComps[r]->SetCullDistances(4000, 5000);
		if (r >= int(Round::Junk)) continue;
		const FVector B = BayPos(Round(r));
		Part(TEXT("Bay"), B); Part(TEXT("ReadyRack"), RackPos(Round(r))); Part(TEXT("Lift"), RackPos(Round(r)) + FVector(70, 0, 0), 0, false);
		const FString Label = FString(UTF8_TO_TCHAR(kRoundDefs[r].name)).ToUpper(); const FColor Ink = WCA::RoundColor(Round(r)).ToFColor(true);
		Sign(Label, B + FVector(-112, 14, 196), 180, 52, Ink); Sign(Label, B + FVector(-76, 0, 215), 0, 27, FColor(30, 27, 22)); Sign(Label, RackPos(Round(r)) + FVector(-52, 0, 96), 180, 18, Ink);
	}
	Part(TEXT("Barrel"), ScrapPos()); Part(TEXT("Barrel"), ScrapPos() + FVector(-20, -72, 0), 50); Part(TEXT("Barrel"), ScrapPos() + FVector(48, -48, 0), 110);
	Sign(TEXT("SCRAP"), ScrapPos() + FVector(-34, 0, 60), 180, 20, FColor(200, 190, 170));
	SyncWall(); SyncMachines(); SyncPosts(); SyncHeaps();
}

// Nothing here changes the rules; it makes the yard look like what the rules say.
void AWCYard::SyncMachines()
{
	const State& S = Rules->Get();
	auto Belt = [&](TArray<TObjectPtr<UStaticMeshComponent>>& To, const FVector& At, float Yaw, const TCHAR* Kind = TEXT("Belt")) { To.Add(Part(Kind, At, Yaw)); To.Add(Part(FString(Kind) + TEXT("_Surface"), At, Yaw, false)); };
	if (S.machines[0] && !Built[0])
	{
		LineParts[0].Add(Part(TEXT("Hopper"), HopperPos())); Gate = Part(TEXT("Hopper_Gate"), HopperPos(), 0, false); MotorWeight = Part(TEXT("Hopper_MotorWeight"), HopperPos() + FVector(23.5, 109, 175.4), 0, false);
		LineParts[0].Add(Part(TEXT("Crane_Base"), CranePos()));
		auto Hang = [&](const TCHAR* Name, USceneComponent* P, const FVector& At) { UStaticMeshComponent* C = WCA::AddMesh(this, P, Name, FTransform(At)); LineParts[0].Add(C); return C; };
		Jib = Hang(TEXT("Crane_Jib"), RootComponent, CranePos() + FVector(0, 0, 420)); Trolley = Hang(TEXT("Crane_Trolley"), Jib, FVector(500, 0, 330)); GrabTop = Hang(TEXT("Crane_GrabTop"), Trolley, FVector(0, 0, -100));
		for (float Side : {-18.f, 18.f}) Cables.Add(Hang(TEXT("Crane_Cable"), Trolley, FVector(0, Side, -50)));
		ClawL = Hang(TEXT("Crane_ClawL"), GrabTop, FVector(0, 0, -68)); ClawR = Hang(TEXT("Crane_ClawR"), GrabTop, FVector(0, 0, -68)); Load = Hang(TEXT("Pile_L0"), GrabTop, FVector(0, 0, -122)); Load->SetRelativeScale3D(FVector(.85f, .85f, 1.3f)); Load->SetVisibility(false);
		Jib->SetRelativeRotation(FRotator(0, (HopperPos() - CranePos()).Rotation().Yaw, 0));
		Fx->Loop(TEXT("Hopper"), HopperPos() + FVector(0, 0, 150), .5f, 2600);
	}
	if (S.machines[1] && !Built[1])
	{
		const FVector At(-2150, 0, 0); LineParts[1].Add(Part(TEXT("Sorter"), At, -90)); LineParts[1].Add(Part(TEXT("Sorter_Beacon"), At, -90, false));
		Fx->Loop(TEXT("Sorter"), At + FVector(0, 0, 120), .5f, 2600);
		for (int32 r = 0; r < 7; ++r)
		{
			const FVector From(-2033, 123 - 46.5 * r, 46), B = BayPos(Round(r));
			Hose({From, From + FVector(46, 0, -22), FVector(-1880, FMath::Lerp(From.Y, B.Y, .35), 12), FVector(-1730, FMath::Lerp(From.Y, B.Y - 78, .86), 12), FVector(-1650, B.Y - 78, 60), FVector(-1628, B.Y - 78, 170), FVector(-1590, B.Y - 70, 252), FVector(-1530, B.Y - 40, 236)}, WCA::Mat(TEXT("M_Hose")));
		}
		for (int32 i = 0; i < 2; ++i) Belt(LineParts[1], FVector(-2150, -226 - 200 * i, 0), -90);
	}
	if (S.machines[2] && !Built[2])
	{
		for (int32 i = 0; i < 3; ++i) Belt(LineParts[2], FVector(-2877 + 200 * i, 727, 0), 0);
		Belt(LineParts[2], FVector(-2277, 727, 0), 0, TEXT("BeltCorner"));
		for (int32 i = 0; i < 2; ++i) Belt(LineParts[2], FVector(-2150, 600 - 200 * i, 0), -90);
		Fx->Loop(TEXT("Conveyor"), FVector(-2500, 727, 80), .4f, 2200);
	}
	for (int32 m = 0; m < 3; ++m) Built[m] = S.machines[m];
	for (int32 r = 0; r < 7; ++r) if (S.feed[r] && !FeedBuilt[r]) { FeedBuilt[r] = true; for (int32 i = 0; i < 5; ++i) Belt(FeedParts[r], FVector(FeedStart + 200 * i, BayPos(Round(r)).Y, 0), 0); }
}

void AWCYard::SyncWall()
{
	const int32 T = Rules->Get().wallTier; if (T == WallShown) return; WallShown = T;
	for (auto& P : WallParts) if (P) P->DestroyComponent();
	WallParts.Reset();
	const FString Name = FString::Printf(TEXT("Wall_T%d"), T + 1);
	for (int32 k = 0; k < 12; ++k)
	{
		const float Y = -2200 + 400 * k; WallParts.Add(Part(Name, FVector(0, Y, 0), 0)); WallParts.Add(Part(k == 2 || k == 6 || k == 9 ? TEXT("Wall_WalkOpen") : TEXT("Wall_Walkway"), FVector(0, Y, 0), 0, false));
		if (T >= 1) { WallParts.Add(Part(TEXT("Wall_Wire"), FVector(190, Y - 100, 0), 0, false)); WallParts.Add(Part(TEXT("Wall_Wire"), FVector(190, Y + 100, 0), 4, false)); }
	}
}

void AWCYard::ArmGuard(FWCPost& P)
{
	for (auto& W : P.Weapon) if (W) W->DestroyComponent();
	P.Weapon.Reset();
	const FString N = GuardName(P.Type); TArray<FString> Bits{N};
	if (P.Type == Gun::Rifleman) Bits.Add(TEXT("Rifle_Mag")); else if (P.Type == Gun::ShotgunPost) Bits.Add(TEXT("Shotgun_Pump")); else { Bits.Add(TEXT("SMG_Bolt")); Bits.Add(P.Tier >= 1 ? TEXT("SMG_Kit2_Mag") : TEXT("SMG_Mag")); }
	if (P.Tier >= 1) Bits.Add(N + TEXT("_Kit2"));
	if (P.Tier >= 2) Bits.Add(N + TEXT("_Kit3"));
	for (const FString& B : Bits) { UStaticMeshComponent* C = WCA::AddMesh(this, P.Guard, B, FTransform::Identity); C->AttachToComponent(P.Guard, FAttachmentTransformRules::SnapToTargetNotIncludingScale, TEXT("weapon_socket_r")); C->SetCullDistance(5000); P.Weapon.Add(C); }
}

void AWCYard::SyncPosts()
{
	const State& S = Rules->Get();
	for (int32 g = 0; g < kGuns; ++g)
	{
		int32 Have = 0; for (const FWCPost& P : Posts) if (int(P.Type) == g) ++Have;
		for (int32 i = Posts.Num() - 1; i >= 0 && Have > S.guns[g]; --i) if (int(Posts[i].Type) == g)
		{
			Rules->Stock(kGunDefs[g].round, Posts[i].Mag / kShotsPerRound[int(kGunDefs[g].round)]); Posts[i].Rig.Destroy(); if (Posts[i].Guard) Posts[i].Guard->DestroyComponent();
			for (auto& W : Posts[i].Weapon) if (W) W->DestroyComponent();
			Posts.RemoveAt(i); --Have;
		}
		for (; Have < S.guns[g]; ++Have)
		{
			const bool bGuard = IsGuard(Gun(g)); int32 Slot = -1;
			for (int32 k = 0; k < (bGuard ? kGuardSlots : kMountSlots) && Slot < 0; ++k) { bool bTaken = false; for (const FWCPost& P : Posts) if (IsGuard(P.Type) == bGuard && P.Slot == k) bTaken = true; if (!bTaken) Slot = k; }
			if (Slot < 0) break;
			FWCPost P; P.Type = Gun(g); P.Slot = Slot; P.Seed = Rng.FRand() * 10; P.Tier = S.gunTier[g]; P.Pos = FVector(bGuard ? -78 : -98, bGuard ? GuardY[Slot] : MountY[Slot], 160);
			if (bGuard)
			{
				P.Guard = NewObject<USkeletalMeshComponent>(this); P.Guard->SetupAttachment(RootComponent); P.Guard->SetSkeletalMesh(WCA::Skel(FString(TEXT("Guard_")) + GuardName(P.Type)));
				P.Guard->SetCollisionEnabled(ECollisionEnabled::NoCollision); P.Guard->SetRelativeLocation(P.Pos); P.Guard->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
				P.Guard->bEnableUpdateRateOptimizations = true; P.Guard->SetAnimationMode(EAnimationMode::AnimationSingleNode); P.Guard->RegisterComponent(); AddInstanceComponent(P.Guard);
				ArmGuard(P); SetAnim(P, Bored);
			}
			else P.Rig.Build(this, RootComponent, FTransform(P.Pos + FVector(0, 0, 122 - FWCGunRig::PivotZ(P.Type))), P.Type, P.Tier);
			Posts.Add(MoveTemp(P));
		}
	}
	for (FWCPost& P : Posts) if (P.Tier != S.gunTier[int(P.Type)])
	{
		P.Tier = S.gunTier[int(P.Type)];
		if (P.Guard) ArmGuard(P); else P.Rig.Build(this, RootComponent, FTransform(P.Pos + FVector(0, 0, 122 - FWCGunRig::PivotZ(P.Type))), P.Type, P.Tier);
	}
}

void AWCYard::SyncHeaps()
{
	const State& S = Rules->Get(); const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
	auto Show = [&](UInstancedStaticMeshComponent* C, const TArray<FTransform>& Spots, int32& Shown, int32 Want, const FVector& At)
	{
		Want = FMath::Min(Want, Spots.Num()); if (Shown == Want || !C) return;
		if (C->GetInstanceCount() == 0) { TArray<FTransform> H; H.Init(Hidden, Spots.Num()); C->AddInstances(H, false, true, false); Shown = 0; }
		for (int32 i = FMath::Min(Shown, Want); i < FMath::Max(Shown, Want); ++i) { FTransform T = Hidden; if (i < Want) { T = Spots[i]; T.AddToTranslation(At); } C->UpdateInstanceTransform(i, T, true, false, true); }
		C->MarkRenderStateDirty(); Shown = Want;
	};
	for (int32 r = 0; r < 7; ++r)
	{
		const double n = double(S.bay[r]); Show(HeapComps[r], HeapSpots, HeapShown[r], n <= 40 ? int32(n) : int32(40 + (HeapMax - 40) * FMath::Min(1., FMath::Sqrt((n - 40) / 4000))), BayPos(Round(r)));
		const double f = double(S.front[r]); Show(RackComps[r], RackSpots, RackShown[r], f <= 20 ? int32(f) : int32(20 + (RackMax - 20) * f / double(FMath::Max<int64>(1, kFrontCap[r]))), RackPos(Round(r)));
	}
}

// ---------------------------------------------------------------- moving rounds
void AWCYard::Toss(Round R, const FVector& From, const FVector& To, float Sec, float Arc, ELand Land, int32 N)
{
	if (Flights.Num() > 900 && Land == ELand::Nothing) return;
	Flights.Add({R, From, To, 0, FMath::Max(.05f, Sec), Arc, RF(Rng, -900.f, 900.f), Land, N});
}

void AWCYard::Deliver(Round R, int32 N, const FVector& From, bool bFlight)
{
	const bool bJunk = R == Round::Junk;
	for (int32 i = 0; i < N; ++i) Rules->Deliver(R, R);
	if (OnSorted) OnSorted(R, N);
	if (bFlight) Toss(R, From, bJunk ? ScrapPos() + FVector(0, 0, 80) : BayPos(R) + FVector(RF(Rng, -30.f, 30.f), RF(Rng, -40.f, 40.f), 60), .45f, 60);
	Fx->Play(TEXT("Round_Bin"), 8, bJunk ? ScrapPos() : BayPos(R), .35f, .05f, 1800);
}

FVector AWCYard::LinePoint(float S, FVector& Dir) const
{
	if (S < 600) { Dir = FVector(1, 0, 0); return FVector(-2877 + S, 727, BeltTop); }
	if (S < 800) { const float a = (S - 600) / 200 * HALF_PI; Dir = FVector(FMath::Cos(a), -FMath::Sin(a), 0); return FVector(-2277 + 127.3 * FMath::Sin(a), 727 - 127.3 * (1 - FMath::Cos(a)), BeltTop); }
	Dir = FVector(0, -1, 0); return FVector(-2150, 600 - (S - 800), BeltTop);
}

void AWCYard::RunLine(float Dt)
{
	const State& S = Rules->Get(); if (!S.machines[0]) return;
	const double Rate = Rules->LineRate();
	if (MotorWeight) { WheelAngle += Dt * 700; MotorWeight->SetRelativeRotation(FRotator(0, 0, WheelAngle)); }
	if (Gate) Gate->SetRelativeLocation(HopperPos() + FVector(Rate > 0 ? -28 : 0, 0, 0));
	RunCrane(Dt); if (Rate <= 0) return;
	const int32 Batch = FMath::Max(1, FMath::CeilToInt32(Rate / 16)); LineAcc = FMath::Min(LineAcc + float(Rate * Dt), Batch * 6.f);
	while (LineAcc >= Batch && InHopper.Num())
	{
		// One visible round stands for a few of the same kind.
		LineAcc -= Batch; const Round R = InHopper.Pop(EAllowShrinking::No); int32 N = 1;
		for (int32 i = InHopper.Num() - 1; i >= 0 && N < Batch; --i) if (InHopper[i] == R) { InHopper.RemoveAtSwap(i, EAllowShrinking::No); ++N; }
		LineAcc += Batch - N; LineItems.Add({R, 0, RF(Rng, -24.f, 24.f), RF(Rng, 0.f, 360.f), N});
	}
}

void AWCYard::RunCrane(float Dt)
{
	if (!Jib) return;
	const float Rate = float(Rules->LineRate()), Cycle = 8.f / (1 + .06f * FMath::Min(12, Rules->Get().machines[0])); const bool bWork = InHopper.Num() < Rate * Cycle * 1.6f + 20;
	if (CraneT == 0) { if (!bWork) return; GrabAt = Pile->FindDigSpot(*Rules, Rng, PlayerLayer >= 0 ? PlayerLayer : Rules->DeepestLayer(), CranePos(), 280, 820); bBitten = false; Dropped = 0; }
	CraneT += Dt / Cycle; const float t = CraneT; auto Ease = [](float a) { a = FMath::Clamp(a, 0.f, 1.f); return a * a * (3 - 2 * a); };
	const FVector ToPile = GrabAt - CranePos(), ToHopper = HopperPos() - CranePos(); const float YP = float(ToPile.Rotation().Yaw), YH = float(ToHopper.Rotation().Yaw), Swing = FRotator::NormalizeAxis(YP - YH);
	const float XP = FMath::Clamp(float(ToPile.Size2D()), 265.f, 830.f), XH = FMath::Clamp(float(ToHopper.Size2D()), 265.f, 830.f), Low = FMath::Clamp(5.33f - float(GrabAt.Z) / 100 + .3f, .5f, 5.2f);
	const float Out = Ease(t / .28f), Back = Ease((t - .56f) / .28f), At = Out - Back; JibYaw = YH + Swing * At; TrolleyX = FMath::Lerp(XH, XP, At);
	Drop = FMath::Lerp(.5f, Low, Ease((t - .28f) / .12f) - Ease((t - .46f) / .10f)) + 1.5f * (Ease((t - .82f) / .05f) - Ease((t - .95f) / .05f));
	const float Open = FMath::Clamp(Ease((t - .24f) / .06f) - Ease((t - .40f) / .05f) + Ease((t - .87f) / .04f) - Ease((t - .97f) / .03f), 0.f, 1.f);
	if (!bBitten && t > .43f)
	{
		bBitten = true; const int32 Want = FMath::Clamp(FMath::CeilToInt32(FMath::Max(Rate, 2.f) * Cycle * 1.15f), 6, 900); int32 Got = 0;
		for (int32 k = 0; k < Want && Pile->CanDig(GrabAt, *Rules); ++k)
		{
			Round R; Result Res = Rules->Dig(FMath::Min(Pile->LayerAt(GrabAt), Rules->DeepestLayer()), Rng.FRand(), R);
			for (int32 L = 0; L < kLayers && Res != Result::Ok; ++L) Res = Rules->Dig(L, Rng.FRand(), R);
			if (Res != Result::Ok) break;
			InGrab.Add(R); ++Got; if (Got % 8 == 0) Pile->Dig(GrabAt, 8, *Rules);
		}
		if (Load) { Load->SetStaticMesh(WCA::Mesh(FString::Printf(TEXT("Pile_L%d"), Pile->LayerAt(GrabAt)))); Load->SetVisibility(Got > 0); }
		Fx->Dust(GrabAt + FVector(0, 0, 20), 60); Fx->Play(TEXT("Brass_Cascade"), 1, GrabAt, .5f, .5f, 3500);
	}
	if (t > .88f && Dropped == 0 && InGrab.Num())
	{
		if (Load) Load->SetVisibility(false);
		const FVector Mouth = HopperPos() + FVector(0, 0, 420);
		for (Round R : InGrab) { InHopper.Insert(R, 0); if (Dropped < 60) Toss(R, Mouth + FVector(RF(Rng, -45.f, 45.f), RF(Rng, -45.f, 45.f), RF(Rng, 0.f, 90.f)), HopperPos() + FVector(RF(Rng, -70.f, 70.f), RF(Rng, -70.f, 70.f), 235), RF(Rng, .35f, .8f), 0); ++Dropped; }
		InGrab.Reset(); Fx->Play(TEXT("Brass_Cascade"), 1, Mouth, .7f, .3f, 4000);
	}
	Jib->SetRelativeRotation(FRotator(0, JibYaw, 0)); Trolley->SetRelativeLocation(FVector(TrolleyX, 0, 330)); GrabTop->SetRelativeLocation(FVector(0, 0, -50 - Drop * 100));
	for (auto& C : Cables) C->SetRelativeScale3D(FVector(1, 1, Drop));
	ClawL->SetRelativeRotation(FRotator(-34 * Open, 0, 0)); ClawR->SetRelativeRotation(FRotator(34 * Open, 0, 0));
	if (CraneT >= 1) CraneT = 0;
}

void AWCYard::RunFeeds(float Dt)
{
	const State& S = Rules->Get();
	for (int32 r = 0; r < 7; ++r)
	{
		if (!S.feed[r]) continue;
		FeedAcc[r] = FMath::Min(FeedAcc[r] + float(kFeedPerSec) * Dt, 6.f);
		while (FeedAcc[r] >= 1)
		{
			FeedAcc[r] -= 1; if (Rules->FrontRoom(Round(r)) <= FeedItems[r].Num() || Rules->Draw(Round(r), 1) < 1) { FeedAcc[r] = 0; break; }
			FeedItems[r].Add({Round(r), RF(Rng, -10.f, 0.f), RF(Rng, -22.f, 22.f), RF(Rng, -30.f, 30.f), 1});
		}
	}
}

void AWCYard::MoveRounds(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCYard_MoveRounds);
	for (int32 i = Flights.Num() - 1; i >= 0; --i)
	{
		FFlight& F = Flights[i]; F.T += Dt; const float a = F.T / F.Dur;
		if (a >= 1)
		{
			const FFlight L = F; Flights.RemoveAtSwap(i, EAllowShrinking::No);
			if (L.Land == ELand::HopperIn) LineItems.Add({L.R, 0, RF(Rng, -24.f, 24.f), RF(Rng, 0.f, 360.f), L.N});
			continue;
		}
		RoundPools[int(F.R)].Add(F.Slot, FTransform(FRotator(F.Spin * a, F.Spin * .6f * a, 0), FMath::Lerp(F.From, F.To, a) + FVector(0, 0, 4 * F.Arc * a * (1 - a)), FVector(2)));
	}
	for (int32 i = LineItems.Num() - 1; i >= 0; --i)
	{
		FItem& T = LineItems[i]; T.S += BeltSpeed * Dt;
		if (T.S >= LineLength) { const FItem D = T; LineItems.RemoveAtSwap(i, EAllowShrinking::No); Deliver(D.R, D.N, D.R == Round::Junk ? FVector(-2150, -620, 80) : BayPos(D.R) + FVector(-30, 0, 205), true); continue; }
		FVector Dir; const FVector P = LinePoint(T.S, Dir); const FVector Side(-Dir.Y, Dir.X, 0);
		RoundPools[int(T.R)].Add(T.Slot, FTransform(FRotator(0, T.Spin, 0), P + Side * T.Off, FVector(2)));
	}
	for (int32 r = 0; r < 7; ++r) for (int32 i = FeedItems[r].Num() - 1; i >= 0; --i)
	{
		FItem& T = FeedItems[r][i]; T.S += BeltSpeed * Dt;
		if (T.S >= FeedLength) { FeedItems[r].RemoveAtSwap(i, EAllowShrinking::No); Rules->Stock(Round(r), 1); continue; }
		RoundPools[r].Add(T.Slot, FTransform(FRotator(0, T.Spin, 0), FVector(FeedStart + T.S, BayPos(Round(r)).Y + T.Off, BeltTop), FVector(2)));
	}
}

// ---------------------------------------------------------------- guards and guns
void AWCYard::SetAnim(FWCPost& P, int8 A)
{
	if (!P.Guard || P.Anim == A) return; P.Anim = A;
	static const TCHAR* N[] = {TEXT("AimIdle"), TEXT("BoredIdle"), TEXT("Fire"), TEXT("Reload")};
	if (UAnimSequence* S = WCA::Anim(FString::Printf(TEXT("Guard_%s_%s"), GuardName(P.Type), N[A]))) { P.Guard->PlayAnimation(S, A != Reloading); if (A == Bored) P.Guard->SetPosition(P.Seed, false); }
}

void AWCYard::Fire(FWCPost& P)
{
	const GunDef& D = kGunDefs[int(P.Type)]; const float Dmg = float(Rules->GunDamage(P.Type)); const FVector Chest = Horde->Chest(P.Target);
	const FVector Muzzle = P.Guard ? P.Guard->GetSocketTransform(TEXT("weapon_socket_r")).TransformPosition(FVector(62, 0, 2)) : P.Rig.Muzzle();
	FVector Dir = (Chest - Muzzle).GetSafeNormal(); const float Dist = float(FVector::Dist(Chest, Muzzle)); TArray<FWCHit> Hits; const FLinearColor Glow = WCA::RoundColor(D.round) * .4f + FLinearColor(1, .6f, .3f) * .6f;
	P.Rig.Kick();
	switch (P.Type)
	{
	case Gun::Rifleman: case Gun::SmgGuard: case Gun::MachineGun:
	{
		const bool bHit = Rng.FRand() < FMath::Lerp(.95f, .55f, Dist / RangeOf(P.Type)); FVector End = Chest + FVector(RF(Rng, -12.f, 12.f), RF(Rng, -16.f, 16.f), RF(Rng, -30.f, 35.f));
		if (bHit) { Horde->Damage(P.Target, Dmg, Muzzle); Fx->Blood(End, Dir); Fx->Play(TEXT("Impact_Flesh"), 5, End, .4f, .08f, 2500); }
		else { End += Dir * 300 + FVector(0, RF(Rng, -90.f, 90.f), -110); Fx->Dust(FVector(End.X, End.Y, WCHillZ(End.X, End.Y) + 5), 26); }
		Fx->Tracer(Muzzle, End, Glow, P.Type == Gun::MachineGun ? 3.f : 1.8f);
		if (P.Type == Gun::Rifleman) Fx->Play(TEXT("Rifle_556"), 4, Muzzle, .5f, .05f, 7000); else if (P.Type == Gun::SmgGuard) Fx->Play(TEXT("SMG_9mm"), 3, Muzzle, .36f, .06f, 5000); else Fx->Play(TEXT("MachineGun_762"), 4, Muzzle, .5f, .06f, 9000);
		break;
	}
	case Gun::ShotgunPost:
		Horde->HitRay(Muzzle, Dir, D.maxHits, Dmg, Hits, 55);
		for (int32 i = 0; i < 6; ++i) Fx->Tracer(Muzzle, Muzzle + (Dir + FMath::VRand() * .07).GetSafeNormal() * (Dist + 150), Glow, 1.2f);
		Fx->Play(TEXT("Shotgun"), 4, Muzzle, .55f, .06f, 6000); break;
	case Gun::HeavyGun:
		Horde->HitRay(Muzzle, Dir, D.maxHits, Dmg, Hits, 12); Fx->Tracer(Muzzle, Muzzle + Dir * (Dist + 900), Glow, 5); Fx->Play(TEXT("Heavy_50"), 4, Muzzle, .7f, .07f, 12000); break;
	case Gun::Launcher:
	{
		const FVector Land(Chest.X - 60, Chest.Y, WCHillZ(Chest.X, Chest.Y) + 10); Shells.Add({Muzzle, Land, 0, FMath::Max(.25f, Dist / 4200), Dmg}); Fx->Play(TEXT("Launcher_40mm"), 4, Muzzle, .7f, .08f, 6000); break;
	}
	case Gun::Railgun:
		Horde->HitRay(Muzzle, Dir, D.maxHits, Dmg, Hits, 45); Fx->Beam(Muzzle, Muzzle + Dir * 11000, FLinearColor(.35f, .8f, 1), 16, .4f); Fx->Play(TEXT("Rail_Discharge"), 4, Muzzle, .9f, .1f, 16000); break;
	default: break;
	}
	for (const FWCHit& H : Hits) Fx->Blood(H.Point, Dir);
	Fx->Flash(Muzzle, Dir, P.Guard ? .35f : P.Type == Gun::MachineGun ? .6f : 1.f, !P.Guard);
	if (P.Type != Gun::Railgun && P.Type != Gun::Launcher) Fx->Casing(D.round, Muzzle - Dir * 60, FVector(-60, 0, 0) + FVector(0, RF(Rng, 60.f, 150.f), RF(Rng, 90.f, 190.f)));
}

void AWCYard::RunPosts(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCYard_Posts);
	for (float& D : Dry) D = FMath::Max(0.f, D - Dt);
	for (FWCPost& P : Posts)
	{
		const GunDef& D = kGunDefs[int(P.Type)]; P.Cool -= Dt; P.Rig.Advance(Dt);
		if (P.Reload > 0) { P.Reload -= Dt; if (P.Reload > 0) continue; P.Anim = -1; SetAnim(P, Aim); }
		if (P.Mag <= 0)
		{
			P.Mag = int32(Rules->DrawFront(D.round, FMath::Max(1, D.magazine / kShotsPerRound[int(D.round)]))) * kShotsPerRound[int(D.round)]; P.bDry = P.Mag <= 0;
			if (P.Mag > 0) { P.Reload = P.Guard ? 2.f : 1.4f; SetAnim(P, Reloading); continue; }
			Dry[int(D.round)] = 1.5f;
			if (P.Type != Gun::Rifleman) { SetAnim(P, Bored); if (!P.Guard) { P.Pitch = FMath::FInterpTo(P.Pitch, -14, Dt, 2); P.Rig.Aim(P.Yaw, P.Pitch); } continue; }
			// Riflemen keep a few rounds in their pockets, so the wall is never completely quiet.
		}
		if (!Horde->IsTarget(P.Target) || (P.Rethink -= Dt) <= 0) { P.Rethink = 1.2f + P.Seed * .08f; P.Target = Horde->FindTarget(FVector2D(P.Pos.X, P.Pos.Y), RangeOf(P.Type), P.Guard ? 900 : 1500, P.Seed); }
		if (P.Target < 0) { SetAnim(P, Bored); continue; }
		const FVector To = Horde->Chest(P.Target) - (P.Pos + FVector(0, 0, 135)); const float WantYaw = float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))), WantPitch = float(FMath::RadiansToDegrees(FMath::Atan2(To.Z, To.Size2D())));
		P.Yaw = FMath::FInterpTo(P.Yaw, WantYaw, Dt, P.Guard ? 9.f : 6.f); P.Pitch = FMath::FInterpTo(P.Pitch, WantPitch, Dt, 7.f);
		if (P.Guard) P.Guard->SetRelativeRotation(FRotator(0, P.Yaw, 0)); else P.Rig.Aim(P.Yaw, P.Pitch);
		if (P.Cool > 0) continue;
		SetAnim(P, Aim); if (FMath::Abs(P.Yaw - WantYaw) > 7) continue;
		const bool bPocket = P.Mag <= 0; P.Cool = float(1 / Rules->GunRate(P.Type)) * RF(Rng, .85f, 1.15f) * (bPocket ? 3.f : 1.f);
		if (!bPocket) --P.Mag;
		SetAnim(P, Shoot); Fire(P);
	}
	for (int32 i = Shells.Num() - 1; i >= 0; --i)
	{
		FShell& S = Shells[i]; S.T += Dt; const float a = S.T / S.Dur; const FVector At = FMath::Lerp(S.From, S.To, FMath::Min(a, 1.f)) + FVector(0, 0, 600 * a * (1 - a));
		if (a >= 1) { Horde->HitArea(S.To, 420, S.Damage, 9); Fx->Explosion(S.To, 200); Fx->Play(TEXT("Explosion_40mm"), 4, S.To, .8f, .08f, 12000); Shells.RemoveAtSwap(i); }
		else { RoundPools[int(Round::R40mm)].Add(S.Slot, FTransform(FRotator(40 - 80 * a, 0, 0), At, FVector(1.6))); if (Rng.FRand() < .5f) Fx->Puff(At, FVector::ZeroVector, 9, .5f, FLinearColor(.3f, .3f, .3f, .35f)); }
	}
}

void AWCYard::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCYard_Advance);
	if (!Rules) return;
	if ((SyncTimer -= Dt) <= 0) { SyncTimer = .2f; SyncMachines(); SyncWall(); SyncPosts(); SyncHeaps(); }
	for (auto& P : RoundPools) P.Begin();
	RunLine(Dt); RunFeeds(Dt); MoveRounds(Dt); RunPosts(Dt);
	for (auto& P : RoundPools) P.End();
}

FString AWCYard::DebugLine() const { return FString::Printf(TEXT("posts %d, line items %d, flights %d"), Posts.Num(), LineItems.Num(), Flights.Num()); }
