// Gun rigs: the small turrets and every stage of the heavy emplacement. One place knows which meshes make which gun.
#include "Game/WCYard.h"
#include "City/CityForge.h"
#include "Components/StaticMeshComponent.h"
using namespace wc;
static const TCHAR* KeyOf(Round R) { static const TCHAR* K[] = {TEXT("556"), TEXT("9mm"), TEXT("12ga"), TEXT("762"), TEXT("50"), TEXT("40mm")}; return K[FMath::Min(int(R), 5)]; }

void FWCGunRig::Destroy()
{
	for (auto& P : Parts) if (P) P->DestroyComponent();
	for (auto* C : {Barrel.Get(), Pitch.Get(), Yaw.Get(), Root.Get()}) if (C) C->DestroyComponent();
	*this = FWCGunRig();
}
void FWCGunRig::Nodes(AActor* Owner, USceneComponent* Parent, const FTransform& At, float Z)
{
	auto Node = [&](USceneComponent* P, const FVector& L) { USceneComponent* C = NewObject<USceneComponent>(Owner); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocation(L); C->RegisterComponent(); return C; };
	PivotZ = Z; Root = Node(Parent, FVector::ZeroVector); Root->SetRelativeTransform(At);
	Yaw = Node(Root, FVector::ZeroVector); Pitch = Node(Yaw, FVector(0, 0, Z)); Barrel = Node(Pitch, FVector::ZeroVector);
}
void FWCGunRig::Mesh(AActor* Owner, const FString& Name, USceneComponent* P, const FVector& Off, float Scale) { Parts.Add(WCA::AddMesh(Owner, P, Name, FTransform(FQuat::Identity, Off, FVector(Scale)))); }

void FWCGunRig::BuildTurret(AActor* Owner, USceneComponent* Parent, const FTransform& At, Kind K, int32 Tier)
{
	static const float Muzzles[] = {48, 32, 42, 62, 92, 44};
	static const TCHAR* Stand[] = {TEXT("Rifle"), TEXT("SMG"), TEXT("Shotgun"), TEXT("Rifle"), TEXT("Rifle"), TEXT("Shotgun")};      // until the real head is imported
	Destroy(); Nodes(Owner, Parent, At, 30); MuzzleX = Muzzles[TurretIndex(K)]; Travel = K == Kind::THeavy ? 4 : 2.2f;
	const FString Head = FString(TEXT("Auto_")) + KeyOf(TurretDef(K).round);
	if (WCA::Mesh(TEXT("Auto_Base"))) { Mesh(Owner, TEXT("Auto_Base"), Root, FVector::ZeroVector); Mesh(Owner, TEXT("Auto_Yoke"), Yaw, FVector::ZeroVector); }
	else Parts.Add(WCA::AddBox(Owner, Yaw, FVector(0, 0, 14), FRotator::ZeroRotator, FVector(16, 16, 28), TEXT("M_Metal"), true, false));
	Mesh(Owner, WCA::Best({*Head, Stand[TurretIndex(K)]}), Barrel, FVector::ZeroVector);
	if (Tier >= 1 && WCA::Mesh(TEXT("Auto_Kit2"))) Mesh(Owner, TEXT("Auto_Kit2"), Pitch, FVector::ZeroVector);
	if (Tier >= 2 && WCA::Mesh(TEXT("Auto_Kit3"))) Mesh(Owner, TEXT("Auto_Kit3"), Pitch, FVector::ZeroVector);
}

void FWCGunRig::BuildOwn(AActor* Owner, USceneComponent* Parent, const FTransform& At, const FCityMake& M)
{
	// Every part has its own place on the frame, measured from the pin it nods on. Docs/SALVAGE16-KIT.md.
	using FM = FCityMake; static const TCHAR* Cells[] = {TEXT("A1"), TEXT("A2"), TEXT("B1"), TEXT("B2"), TEXT("C1"), TEXT("C2")}; static const TCHAR* Mounts[] = {TEXT("Steady"), TEXT("Brake"), TEXT("Snap")}; static const TCHAR* Trips[] = {TEXT("Lever"), TEXT("Cam"), TEXT("Governor")}; static const TCHAR* Sights[] = {TEXT("Scope"), TEXT("Twin"), TEXT("Scanner")}; static const TCHAR* Feeds[] = {TEXT("Stick"), TEXT("Drum"), TEXT("Box")}; static const TCHAR* Cools[] = {TEXT("Fins"), TEXT("Loop"), TEXT("Sink")}; static const TCHAR* Ends[] = {TEXT("Plain"), TEXT("Brake"), TEXT("Inductor")};
	Destroy(); Nodes(Owner, Parent, At, 30); BarrelX = 16; Barrel->SetRelativeLocation(FVector(BarrelX, 0, 0)); const FString C = Cells[M.K[FM::Cell]]; const FString S = TEXT("SV_");
	Mesh(Owner, S + TEXT("Mount_") + Mounts[M.K[FM::Mount]], Yaw, FVector::ZeroVector); Mesh(Owner, S + TEXT("Frame"), Pitch, FVector::ZeroVector); Mesh(Owner, S + TEXT("762_") + C + TEXT("_Action"), Pitch, FVector(0, 0, -6)); Mesh(Owner, S + TEXT("Trip_") + Trips[M.K[FM::Trip]], Pitch, FVector(-22, 0, 0)); Mesh(Owner, S + TEXT("Sight_") + Sights[M.K[FM::Sight]], Pitch, FVector(6, 0, 6)); Mesh(Owner, S + TEXT("Feed_") + Feeds[M.K[FM::Feed]], Pitch, FVector(-17, 7, 0)); Mesh(Owner, S + TEXT("Cool_") + Cools[M.K[FM::Cool]], Pitch, FVector(-17, -7, 0));
	const float L = M.Tube(), Rest = M.K[FM::Cell] < 2 ? 48 : M.K[FM::Cell] < 4 ? 40 : L, Es = M.Ports() > 1 ? .5f : 1.f; Mesh(Owner, S + TEXT("762_") + C + TEXT("_Barrel"), Barrel, FVector::ZeroVector); Parts.Last()->SetRelativeScale3D(FVector(L / Rest, 1, 1));
	for (int32 k = 0; k < M.Ports(); ++k) { const float a = k * 2 * PI / 5; const FVector2D Q = M.Ports() == 2 ? FVector2D(0, k ? -3 : 3) : M.Ports() == 5 ? FVector2D(4.4f * FMath::Sin(a), 4.4f * FMath::Cos(a)) : FVector2D::ZeroVector; Mesh(Owner, S + TEXT("End_") + Ends[M.K[FM::End]], Barrel, FVector(L, Q.X, Q.Y), Es); }
	static const float EndL[] = {4, 8, 10}; MuzzleX = 16 + L + EndL[M.K[FM::End]] * Es; MuzzleZ = M.Ports() == 5 ? 4.4f : M.Ports() == 2 ? 3 : 0; bSpins = M.Ports() == 5; Travel = 1.4f;
}

void FWCGunRig::Fit(AActor* Owner, int32 K)
{
	if (K < 1 || !WCA::Mesh(TEXT("WK_Barrel_Long"))) return; const float S = K == 2 ? .27f : .2f; Mesh(Owner, K == 2 ? TEXT("WK_Barrel_Long") : TEXT("WK_Barrel_Short"), Barrel, FVector(MuzzleX - (K == 2 ? 12 : 16), 0, 0), S); MuzzleX += K == 2 ? 50 : 15;
}

void FWCGunRig::BuildStation(AActor* Owner, USceneComponent* Parent, bool bTwin)
{
	Destroy(); Nodes(Owner, Parent, FTransform(FVector(0, 0, 200)), 144); Pitch->SetRelativeLocation(FVector(18, 0, 144)); const FString N = bTwin ? TEXT("GS_40") : TEXT("GS_50"); if (!WCA::Mesh(N + TEXT("_Gun"))) { Parts.Add(WCA::AddBox(Owner, Pitch, FVector(60, 0, 0), FRotator::ZeroRotator, FVector(300, 90, 60), TEXT("M_Metal"), true, false)); MuzzleX = 210; return; }
	Mesh(Owner, N + TEXT("_Yoke"), Yaw, FVector::ZeroVector); Mesh(Owner, N + TEXT("_Gun"), Pitch, FVector::ZeroVector); Mesh(Owner, N + TEXT("_Barrels"), Barrel, FVector::ZeroVector); MuzzleX = bTwin ? 312 : 235; Travel = bTwin ? 28 : 7; Back = bTwin ? 3.2f : 14;
}

void FWCGunRig::BuildEmplacement(AActor* Owner, USceneComponent* Parent, const FTransform& At, int32 Stage)
{
	Destroy(); const FString N = Stage == 0 ? TEXT("EmpWater") : Stage == 1 ? TEXT("EmpAir") : TEXT("EmpRotary");
	if (Stage != 2 && Stage != 4 && WCA::Mesh(N + TEXT("_Gun")))
	{
		Nodes(Owner, Parent, At, 95); Mesh(Owner, N + TEXT("_Mount"), Root, FVector::ZeroVector); Mesh(Owner, N + TEXT("_Yoke"), Yaw, FVector::ZeroVector); Mesh(Owner, N + TEXT("_Gun"), Pitch, FVector::ZeroVector);
		Mesh(Owner, N + TEXT("_Belt"), Pitch, FVector::ZeroVector); Feed = Parts.Last();
		if (WCA::Mesh(N + TEXT("_Barrel"))) Mesh(Owner, N + TEXT("_Barrel"), Barrel, FVector::ZeroVector);
		MuzzleX = Stage == 0 ? 86.6f : Stage == 1 ? 85.7f : 122.2f; bSpins = Stage == 3; Travel = 1.2f; return;
	}
	// The older rigs were authored standing on the ground, so their parts hang below the pin.
	const float Z = Stage == 4 ? 125 : Stage >= 2 ? 116 : 62; const FVector Off(0, 0, -Z); Nodes(Owner, Parent, FTransform(At.GetRotation(), At.GetLocation() + FVector(0, 0, 95 - Z)), Z);
	if (Stage == 4)
	{
		Mesh(Owner, TEXT("Rail_Mount"), Root, FVector::ZeroVector); Mesh(Owner, TEXT("Rail_Yoke"), Yaw, FVector::ZeroVector);
		for (auto* P : {TEXT("Rail_Gun"), TEXT("Rail_Coils"), TEXT("Rail_Rack")}) Mesh(Owner, P, Barrel, Off);
		MuzzleX = 232; Travel = 10;
	}
	else if (Stage >= 2)
	{
		Mesh(Owner, TEXT("HeavyGun_Base"), Root, FVector::ZeroVector); Mesh(Owner, TEXT("HeavyGun_Yoke"), Yaw, FVector::ZeroVector);
		for (auto* P : {TEXT("HeavyGun_Body"), TEXT("HeavyGun_Belt")}) Mesh(Owner, P, Pitch, Off);
		Feed = Parts.Last();
		Mesh(Owner, TEXT("HeavyGun_Barrel"), Barrel, Off); MuzzleX = 140; MuzzleZ = 5.5f; Travel = 3;
	}
	else
	{
		Mesh(Owner, TEXT("MG762_Mount"), Root, FVector::ZeroVector); Mesh(Owner, TEXT("MG762_Strut"), Yaw, FVector::ZeroVector);
		Mesh(Owner, TEXT("MG762_Gun"), Barrel, Off); Mesh(Owner, TEXT("MG762_Belt"), Pitch, Off); MuzzleX = 79; Travel = 1.2f;
	}
}

void FWCGunRig::Aim(float Y, float P) { if (Yaw) { Yaw->SetRelativeRotation(FRotator(0, Y, 0)); Pitch->SetRelativeRotation(FRotator(P, 0, 0)); } }
void FWCGunRig::Kick() { Recoil = 1; SpinRate = 1; }
void FWCGunRig::Advance(float Dt)
{
	if (!Barrel) return;
	if (bSpins)
	{
		if (SpinRate > 0) { Spin += SpinRate * 1500 * Dt; SpinRate = FMath::Max(0.f, SpinRate - Dt * 1.1f); Barrel->SetRelativeRotation(FRotator(0, 0, FMath::Fmod(Spin, 360.f))); }
		return;
	}
	if (Recoil > 0) { Recoil = FMath::Max(0.f, Recoil - Dt * Back); Barrel->SetRelativeLocation(FVector(BarrelX - Travel * Recoil, 0, 0)); }
}
FVector FWCGunRig::Muzzle() const { return Pitch ? Pitch->GetComponentTransform().TransformPosition(FVector(MuzzleX, MuzzleY, MuzzleZ)) : FVector::ZeroVector; }
