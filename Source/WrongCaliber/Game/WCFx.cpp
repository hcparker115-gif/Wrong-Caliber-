#include "Game/WCFx.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

float AWCFx::MasterVolume = 1;

AWCFx::AWCFx() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }

void AWCFx::BeginPlay()
{
	Super::BeginPlay();
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	auto Make = [&](FWCInstPool& P, UStaticMesh* M, const TCHAR* Mat, int32 N)
	{
		P.Comp = WCA::AddInstanced(this, RootComponent, M, false, false); P.CustomN = N; P.Comp->SetNumCustomDataFloats(N);
		if (Mat) if (auto* X = WCA::Mat(Mat)) P.Comp->SetMaterial(0, X);
		P.Comp->bDisableCollision = true; P.Comp->SetAffectDistanceFieldLighting(false); P.Comp->bAffectDynamicIndirectLighting = false;
		Keep.Add(P.Comp);
	};
	Make(TracerPool, Cube, TEXT("M_Tracer"), 4); Make(FlashPool, Plane, TEXT("M_Flash"), 4); Make(PuffPool, Plane, TEXT("M_Puff"), 4);
	for (int32 r = 0; r < 7; ++r) { Make(CasePools[r], WCA::Mesh(FString(r == int32(wc::Round::Rail) ? TEXT("Rounds_") : TEXT("Case_")) + WCA::RoundId(wc::Round(r))), nullptr, 0); CasePools[r].Comp->SetCullDistances(2200, 2600); }
	for (int32 i = 0; i < 4; ++i)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetIntensityUnits(ELightUnits::Lumens);
		L->SetIntensity(0); L->SetAttenuationRadius(900); L->SetLightColor(FLinearColor(1, .62f, .28f)); L->SetCastShadows(false); L->RegisterComponent();
		AddInstanceComponent(L); Lights.Add(L); LightLeft.Add(0);
	}
}

void AWCFx::Tracer(const FVector& A, const FVector& B, const FLinearColor& C, float W, float Speed)
{
	if (Tracers.Num() < 300) Tracers.Add({A, B, 0, FMath::Max(.02f, float(FVector::Dist(A, B)) / Speed), W, C, false});
}
void AWCFx::Beam(const FVector& A, const FVector& B, const FLinearColor& C, float W, float Sec) { Tracers.Add({A, B, 0, Sec, W, C, true}); }

void AWCFx::Flash(const FVector& At, const FVector& Dir, float Size, bool bLight)
{
	if (Flashes.Num() < 120) Flashes.Add({At, (Dir.ToOrientationQuat() * FQuat(FVector::ForwardVector, FMath::FRand() * PI)), 0, Size});
	if (bLight)
	{
		NextLight = (NextLight + 1) % Lights.Num();
		Lights[NextLight]->SetWorldLocation(At + Dir * 90); Lights[NextLight]->SetIntensity(500 * Size); LightLeft[NextLight] = .05f;
	}
}
void AWCFx::Puff(const FVector& P, const FVector& V, float Size, float Life, const FLinearColor& C) { if (Puffs.Num() < 420) Puffs.Add({P, V, 0, Life, Size, FMath::FRand() * 6.28f, C}); }
void AWCFx::Blood(const FVector& At, const FVector& Dir)
{
	for (int32 i = 0; i < 2; ++i) Puff(At + FMath::VRand() * 8, Dir * FMath::FRandRange(40.f, 160.f) + FVector(0, 0, 40), FMath::FRandRange(16.f, 34.f), .45f, FLinearColor(.09f, .008f, .006f, .85f));
}
void AWCFx::Dust(const FVector& At, float Size)
{
	for (int32 i = 0; i < 2; ++i) Puff(At, FMath::VRand() * 50 + FVector(0, 0, 110), Size * FMath::FRandRange(.7f, 1.2f), .9f, FLinearColor(.16f, .13f, .10f, .5f));
}
void AWCFx::Explosion(const FVector& At, float Size)
{
	for (int32 i = 0; i < 3; ++i) { Flashes.Add({At + FVector(0, 0, 40), FRotator(90, i * 60, 0).Quaternion(), 0, Size * .032f}); }
	for (int32 i = 0; i < 12; ++i) Puff(At + FMath::VRand() * Size * .3f, FMath::VRand() * Size * .7f + FVector(0, 0, Size * .9f), Size * FMath::FRandRange(.35f, .8f), FMath::FRandRange(1.f, 2.2f), FLinearColor(.07f, .06f, .055f, .8f));
	NextLight = (NextLight + 1) % Lights.Num(); Lights[NextLight]->SetWorldLocation(At + FVector(0, 0, 120)); Lights[NextLight]->SetIntensity(26000); LightLeft[NextLight] = .09f;
}
void AWCFx::Casing(wc::Round R, const FVector& At, const FVector& Vel, float Floor)
{
	if (Cases.Num() < 260) Cases.Add({R, At, Vel, 0, FRotator(FMath::FRand() * 360, FMath::FRand() * 360, 0), FRotator(FMath::FRandRange(-900.f, 900.f), FMath::FRandRange(-900.f, 900.f), 0), -1, Floor});
}

void AWCFx::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCFx_Advance);
	const FVector Eye = GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager ? GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	for (int32 i = 0; i < Lights.Num(); ++i) if (LightLeft[i] > 0 && (LightLeft[i] -= Dt) <= 0) Lights[i]->SetIntensity(0);

	TracerPool.Begin();
	for (int32 i = Tracers.Num() - 1; i >= 0; --i)
	{
		FTracer& T = Tracers[i]; T.T += Dt; const float a = T.T / T.Dur;
		if (a >= 1) { Tracers.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const FVector D = T.B - T.A; const float L = float(D.Size()); const FQuat Q = D.ToOrientationQuat();
		if (T.bBeam) TracerPool.Add(T.Slot, FTransform(Q, T.A + D * .5, FVector(L / 100, T.W * (1 - a) / 100, T.W * (1 - a) / 100)), {T.C.R, T.C.G, T.C.B, 60 * (1 - a)});
		else { const float Len = FMath::Min(L * .5f, 420.f); TracerPool.Add(T.Slot, FTransform(Q, T.A + D * FMath::Clamp(a, .02f, 1.f), FVector(Len / 100, T.W / 100, T.W / 100)), {T.C.R, T.C.G, T.C.B, 28.f}); }
	}
	TracerPool.End();
	FlashPool.Begin();
	for (int32 i = Flashes.Num() - 1; i >= 0; --i)
	{
		FFlash& F = Flashes[i]; F.T += Dt; if (F.T > .055f) { Flashes.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const float S = F.Size * (1 - F.T * 9);
		// Two crossed sheets along the bore. The plane mesh lies in XY and is one metre across.
		FlashPool.Add(F.Slot, FTransform(F.Q, F.P + F.Q.GetForwardVector() * S * 42, FVector(S, S * .55f, 1)), {1, .6f, .25f, 40});
		const FQuat Q2 = F.Q * FQuat(FVector::ForwardVector, HALF_PI);
		FlashPool.Add(F.Slot2, FTransform(Q2, F.P + F.Q.GetForwardVector() * S * 42, FVector(S, S * .55f, 1)), {1, .6f, .25f, 40});
	}
	FlashPool.End();
	PuffPool.Begin();
	for (int32 i = Puffs.Num() - 1; i >= 0; --i)
	{
		FPuff& P = Puffs[i]; P.T += Dt; const float a = P.T / P.Life; if (a >= 1) { Puffs.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		P.V *= FMath::Exp(-2.6f * Dt); P.P += P.V * Dt;
		const FQuat Face = FRotationMatrix::MakeFromZ(Eye - P.P).ToQuat() * FQuat(FVector::UpVector, P.Spin);
		const float S = P.Size * (.45f + 1.1f * FMath::Sqrt(a)) / 50;
		PuffPool.Add(P.Slot, FTransform(Face, P.P, FVector(S, S, 1)), {P.C.R, P.C.G, P.C.B, P.C.A * (1 - a) * FMath::Min(1.f, a * 12)});
	}
	PuffPool.End();
	for (auto& P : CasePools) P.Begin();
	for (int32 i = Cases.Num() - 1; i >= 0; --i)
	{
		FCase& C = Cases[i]; C.T += Dt; if (C.T > 6) { Cases.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const float Ground = C.Floor >= 0 ? C.Floor + 2 : C.P.X > -165 && C.P.X < -30 ? 162 : 2;
		if (C.P.Z > Ground || C.V.Z > 0)
		{
			C.V.Z -= 980 * Dt; C.P += C.V * Dt; C.Rot += C.Spin * Dt;
			if (C.P.Z <= Ground) { C.P.Z = Ground; if (C.V.Z < -120) { C.V = FVector(C.V.X * .4, C.V.Y * .4, -C.V.Z * .32); Play(TEXT("Brass_Tink"), 6, C.P, .22f, .07f, 1400); } else { C.V = FVector::ZeroVector; C.Spin = FRotator::ZeroRotator; C.Rot.Pitch = 0; } }
		}
		CasePools[int(C.R)].Add(C.Slot, FTransform(C.Rot, C.P, FVector(1.3)));
	}
	for (auto& P : CasePools) P.End();
}

USoundAttenuation* AWCFx::FalloffFor(float Radius)
{
	const int32 Key = FMath::Max(1, FMath::RoundToInt32(Radius / 500));
	if (auto* F = Falloff.Find(Key)) return *F;
	USoundAttenuation* A = NewObject<USoundAttenuation>(this);
	A->Attenuation.bAttenuate = true; A->Attenuation.bSpatialize = true; A->Attenuation.AttenuationShape = EAttenuationShape::Sphere;
	A->Attenuation.AttenuationShapeExtents = FVector(Radius * .06); A->Attenuation.FalloffDistance = Radius; A->Attenuation.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
	A->Attenuation.bAttenuateWithLPF = true; A->Attenuation.LPFRadiusMin = Radius * .25f; A->Attenuation.LPFRadiusMax = Radius;
	Falloff.Add(Key, A); return A;
}
static USoundBase* PickSound(const TCHAR* Name, int32 Variants) { return WCA::Sound(Variants > 1 ? FString::Printf(TEXT("%s_%02d"), Name, FMath::RandRange(1, Variants)) : FString(Name)); }
void AWCFx::Play(const TCHAR* Name, int32 Variants, const FVector& At, float Volume, float MinGap, float Radius)
{
	if (MasterVolume <= 0) return;
	const double Now = GetWorld()->GetRealTimeSeconds(); double& L = LastPlayed.FindOrAdd(FName(Name), -100); if (Now - L < MinGap) return; L = Now;
	if (USoundBase* S = PickSound(Name, Variants)) UGameplayStatics::PlaySoundAtLocation(this, S, At, FRotator::ZeroRotator, Volume * MasterVolume, FMath::FRandRange(.95f, 1.05f), 0, FalloffFor(Radius));
}
void AWCFx::PlayUI(const TCHAR* Name, float Volume, float MinGap)
{
	if (MasterVolume <= 0) return;
	const double Now = GetWorld()->GetRealTimeSeconds(); double& L = LastPlayed.FindOrAdd(FName(Name), -100); if (Now - L < MinGap) return; L = Now;
	if (USoundBase* S = PickSound(Name, 1)) UGameplayStatics::PlaySound2D(this, S, Volume * MasterVolume);
}
UAudioComponent* AWCFx::Loop(const TCHAR* Name, const FVector& At, float Volume, float Radius)
{
	USoundBase* S = WCA::Sound(Name); if (!S || MasterVolume <= 0) return nullptr;
	return UGameplayStatics::SpawnSoundAtLocation(this, S, At, FRotator::ZeroRotator, Volume * MasterVolume, 1, 0, Radius > 0 ? FalloffFor(Radius) : nullptr, nullptr, false);
}
