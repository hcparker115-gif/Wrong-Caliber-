#include "Game/WCScenery.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Game/WCAssets.h"
#include "Game/WCHorde.h"
#include "Game/WCYard.h"
#include "Components/BoxComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

AWCScenery::AWCScenery() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
void AWCScenery::BeginPlay() { Super::BeginPlay(); Light(); Ground(); Props(); Issue(); }

template <class T> static T* Comp(AActor* A, TFunctionRef<void(T*)> Set)
{
	T* C = NewObject<T>(A); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(A->GetRootComponent()); Set(C); C->RegisterComponent(); A->AddInstanceComponent(C); return C;
}

void WCSky(AActor* Owner)
{
	// Just after rain. One low break of warm sun raking across the yard, cool sky everywhere it does not reach.
	Comp<USkyAtmosphereComponent>(Owner, [](USkyAtmosphereComponent* C) {});
	Comp<UDirectionalLightComponent>(Owner, [](UDirectionalLightComponent* C)
	{
		C->SetRelativeRotation(FRotator(-26, 72, 0)); C->SetIntensity(13.f); C->SetLightColor(FLinearColor(1, .89f, .76f)); C->SetAtmosphereSunLight(true);
		C->LightSourceAngle = 1.1f; C->DynamicShadowDistanceMovableLight = 14000; C->bCastCloudShadows = false; C->SetVolumetricScatteringIntensity(.45f);
	});
	Comp<UVolumetricCloudComponent>(Owner, [](UVolumetricCloudComponent* C)
	{
		if (auto* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst")))
		{
			auto* D = UMaterialInstanceDynamic::Create(M, C); D->SetScalarParameterValue(TEXT("Cloud_GlobalCoverage"), .34f); D->SetScalarParameterValue(TEXT("Cloud_GlobalDensity"), .022f); C->SetMaterial(D);
		}
		C->SetLayerBottomAltitude(2.2f); C->SetLayerHeight(4.f); C->SetViewSampleCountScale(.5f); C->SetReflectionViewSampleCountScale(.2f); C->SetShadowViewSampleCountScale(.2f);
	});
	Comp<USkyLightComponent>(Owner, [](USkyLightComponent* C) { C->bRealTimeCapture = true; C->SetIntensity(2.1f); C->SetLightColor(FLinearColor(.70f, .86f, 1)); C->SetLowerHemisphereColor(FLinearColor(.022f, .026f, .032f)); });
	Comp<UExponentialHeightFogComponent>(Owner, [](UExponentialHeightFogComponent* C)
	{
		C->SetFogDensity(.016f); C->SetFogInscatteringColor(FLinearColor(.17f, .21f, .25f)); C->SetFogHeightFalloff(.2f); C->SetStartDistance(2500); C->SetVolumetricFog(true); C->SetVolumetricFogDistance(9000); C->SetVolumetricFogExtinctionScale(.8f);
	});
	Comp<UPostProcessComponent>(Owner, [](UPostProcessComponent* C)
	{
		C->bUnbound = true; FPostProcessSettings& S = C->Settings;
#define WC_PP(Name, Value) S.bOverride_##Name = true; S.Name = Value
		float Ev = 1.1f; FParse::Value(FCommandLine::Get(), TEXT("wcev="), Ev); WC_PP(AutoExposureMinBrightness, Ev); WC_PP(AutoExposureMaxBrightness, Ev); WC_PP(AutoExposureBias, 0.f);      // fixed, so the yard has bright places and dark ones
		WC_PP(BloomIntensity, .18f); WC_PP(VignetteIntensity, .15f); WC_PP(FilmGrainIntensity, .04f); WC_PP(MotionBlurAmount, 0.f); WC_PP(WhiteTemp, 6100.f);
		WC_PP(ColorContrast, FVector4(1.06, 1.06, 1.06, 1)); WC_PP(ColorGainShadows, FVector4(.90, .99, 1.12, 1)); WC_PP(ColorGainHighlights, FVector4(1.03, 1, .95, 1)); WC_PP(ColorSaturationMidtones, FVector4(1.06, 1.06, 1.06, 1)); WC_PP(AmbientOcclusionIntensity, .7f);
#undef WC_PP
	});
}

void AWCScenery::Light()
{
	WCSky(this);
	// Work lights along the wall, aimed at the field. They are moved to wherever the wall is.
	for (int32 k = 0; k < 4; ++k)
	{
		Floods.Add(WCA::AddMesh(this, RootComponent, TEXT("Wall_Floodlight"), FTransform(FVector(-150, 0, 160))));
		FloodLights.Add(Comp<USpotLightComponent>(this, [&](USpotLightComponent* C) { C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(2600); C->SetLightColor(FLinearColor(.86f, .93f, 1));
			C->SetAttenuationRadius(5200); C->SetInnerConeAngle(7); C->SetOuterConeAngle(14); C->SetCastShadows(false); C->SetVolumetricScatteringIntensity(.5f); }));
	}
	// Caged lamps under the walkway, so the working side of the wall is not a black strip.
	for (int32 k = 0; k < 4; ++k) Lamps.Add(Comp<UPointLightComponent>(this, [&](UPointLightComponent* C) { C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(17); C->SetLightColor(FLinearColor(1, .68f, .36f)); C->SetAttenuationRadius(520); C->SetCastShadows(false); C->SetSourceRadius(6); }));
	// Yard lamps.
	for (const FVector& At : {FVector(-2650, -1700, 0), FVector(-2650, 1950, 0)})
	{
		WCA::AddMesh(this, RootComponent, TEXT("LightMast"), FTransform(At), true); WCA::AddMesh(this, RootComponent, TEXT("LightMast_Lens"), FTransform(At));
		Comp<USpotLightComponent>(this, [&](USpotLightComponent* C) { C->SetRelativeLocationAndRotation(At + FVector(60, 0, 860), (FVector(-2300, 0, 0) - At - FVector(0, 0, 860)).Rotation()); C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(900);
			C->SetLightColor(FLinearColor(1, .66f, .34f)); C->SetAttenuationRadius(2800); C->SetOuterConeAngle(52); C->SetInnerConeAngle(20); C->SetCastShadows(false); });
	}
}

void AWCScenery::FitWall(int32 First, int32 Count)
{
	for (int32 k = 0; k < Floods.Num(); ++k)
	{
		// At the joints between sections, clear of the ramps in the middle of every third one.
		const int32 Joint = Count ? First + FMath::RoundToInt32(Count * (k + .5f) / Floods.Num()) : 0; const bool b = Count > 0 && (k == 0 || Joint != First + FMath::RoundToInt32(Count * (k - .5f) / Floods.Num())); const FVector At(-150, -2400 + Joint * 400, 160);
		Lamps[k]->SetVisibility(Count > 0); Lamps[k]->SetRelativeLocation(FVector(-172, -2400 + 400 * (First + Count * (k + .5f) / Floods.Num()), 142));
		Floods[k]->SetVisibility(b, true); FloodLights[k]->SetVisibility(b); Floods[k]->SetRelativeLocation(At); FloodLights[k]->SetRelativeLocationAndRotation(At + FVector(30, 0, 235), FRotator(-7, (k - 1.5f) * 7, 0));
	}
}

// ---------------------------------------------------------------- the three kits
void AWCScenery::Issue()
{
	auto Node = [&](USceneComponent* P, const FVector& At) { USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocation(At); C->RegisterComponent(); return C; };
	Bench = Node(RootComponent, IssueAt()); static const TCHAR* Guns[3][2] = {{TEXT("Bare_556"), TEXT("Rifle")}, {TEXT("Bare_9mm"), TEXT("SMG")}, {TEXT("Bare_12ga"), TEXT("Shotgun")}};
	WCA::AddBox(this, Bench, FVector(20, 0, 84), FRotator::ZeroRotator, FVector(120, 420, 6), TEXT("M_Metal"), true, false); for (float Y : {-190.f, 190.f}) for (float X : {-30.f, 70.f}) WCA::AddBox(this, Bench, FVector(X, Y, 41), FRotator::ZeroRotator, FVector(6, 6, 82), TEXT("M_Metal"), true, false);
	for (int32 k = 0; k < 3; ++k)
	{
		// An open crate, tipped toward whoever is choosing, with the gun in its cut-out and the matching turret behind.
		const float Y = (k - 1) * 136; USceneComponent* Case = Node(Bench, FVector(-10, Y, 95)); Case->SetRelativeRotation(FRotator(-14, 180, 0)); static const TCHAR* Crates[] = {TEXT("Issue_556"), TEXT("Issue_9mm"), TEXT("Issue_12ga")}; static const FVector Seat[] = {FVector(-9.4, -17.5, 17.3), FVector(-5.2, -13, 16.3), FVector(-5.2, -15.4, 17.3)};
		WCA::AddMesh(this, Case, Crates[k], FTransform::Identity); KitAt[k] = Seat[k]; USceneComponent* Kit = Node(Case, KitAt[k]); Kits.Add(Kit); WCA::AddMesh(this, Kit, WCA::Best({Guns[k][0], Guns[k][1]}), FTransform::Identity);
		FWCGunRig Rig; Rig.BuildTurret(this, Bench, FTransform(FRotator(0, 205, 0), FVector(78, Y + 8, 87)), wc::HandTurret(k), 0); Rig.Aim(-20, 4);
	}
	Comp<USpotLightComponent>(this, [&](USpotLightComponent* C) { C->AttachToComponent(Bench, FAttachmentTransformRules::KeepRelativeTransform); C->SetRelativeLocationAndRotation(FVector(-60, -60, 330), FRotator(-74, 40, 0)); C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(210); C->SetLightColor(FLinearColor(1, .82f, .60f)); C->SetAttenuationRadius(700); C->SetInnerConeAngle(22); C->SetOuterConeAngle(46); });
	ShowIssue(false);
}
void AWCScenery::ShowIssue(bool b) { if (Bench) Bench->SetVisibility(b, true); }
void AWCScenery::TurnIssue(int32 Chosen, float Dt)
{
	for (int32 k = 0; k < Kits.Num(); ++k) { Lift[k] = FMath::FInterpTo(Lift[k], k == Chosen ? 1.f : 0.f, Dt, 7); Kits[k]->SetRelativeLocationAndRotation(KitAt[k] + FVector(10, 0, 20) * Lift[k], FRotator(0, 90 + FMath::Sin(Spin) * 7 * Lift[k], 90 - 34 * Lift[k])); } Spin += Dt * .9f;
}

void AWCScenery::Ground()
{
	auto Sheet = [&](const TCHAR* Mat, float X0, float X1, float Y0, float Y1, int32 NX, int32 NY, float Tile, TFunctionRef<float(float, float)> Z, bool bCollide)
	{
		UProceduralMeshComponent* M = NewObject<UProceduralMeshComponent>(this); M->SetupAttachment(RootComponent); M->RegisterComponent(); AddInstanceComponent(M);
		TArray<FVector> V, N; TArray<FVector2D> UV; TArray<FLinearColor> C; TArray<FProcMeshTangent> T; TArray<int32> I;
		for (int32 y = 0; y <= NY; ++y) for (int32 x = 0; x <= NX; ++x)
		{
			const float X = FMath::Lerp(X0, X1, float(x) / NX), Y = FMath::Lerp(Y0, Y1, float(y) / NY); V.Add(FVector(X, Y, Z(X, Y))); UV.Add(FVector2D(X, Y) / Tile);
			const FVector G = FVector(Z(X - 20, Y) - Z(X + 20, Y), Z(X, Y - 20) - Z(X, Y + 20), 40).GetSafeNormal(); N.Add(G); T.Add(FProcMeshTangent(FVector(G.Z, 0, -G.X).GetSafeNormal(), false));
			C.Add(FLinearColor(FMath::Clamp(X / 9000, 0.f, 1.f), 0, 0));
			if (x < NX && y < NY) { const int32 a = y * (NX + 1) + x, b = a + 1, c = a + NX + 1, d = c + 1; I.Append({a, c, b, b, c, d}); }
		}
		M->CreateMeshSection_LinearColor(0, V, I, N, UV, C, T, bCollide); if (auto* X = WCA::Mat(Mat)) M->SetMaterial(0, X); return M;
	};
	Sheet(TEXT("M_Ground_Yard"), -5600, 20, -2620, 2620, 8, 8, 400, [](float, float) { return 0.f; }, true);
	Sheet(TEXT("M_Ground_Field"), 20, 26000, -16000, 16000, 130, 90, 400, [](float X, float Y) { return WCHillZ(X, Y) + FMath::PerlinNoise2D(FVector2D(X, Y) / 700.) * FMath::Clamp((X - 100) / 40, 0.f, 9.f); }, false);

	// Low country all the way round, so no direction ends in nothing.
	auto Round = [](float X, float Y) { const float D = FMath::Max(FMath::Max(FMath::Abs(Y) - 2620, -5600 - X), 0.f), Join = FMath::SmoothStep(0.f, 3500.f, 20 - X); return Join * (FMath::SmoothStep(300.f, 14000.f, D) * (1500 + 900 * FMath::PerlinNoise2D(FVector2D(X, Y) / 6500)) + FMath::PerlinNoise2D(FVector2D(X, Y) / 1500) * FMath::Min(D * .06f, 90.f)) - 3; };
	Sheet(TEXT("M_Ground_Field"), -24000, 20, -24000, -2600, 70, 60, 400, Round, false); Sheet(TEXT("M_Ground_Field"), -24000, 20, 2600, 24000, 70, 60, 400, Round, false); Sheet(TEXT("M_Ground_Field"), -24000, -5580, -2620, 2620, 50, 16, 400, Round, false);
	{ FRandomStream T(11); for (int32 i = 0; i < 60; ++i) { const float A = T.FRandRange(1.9f, 4.4f), D = T.FRandRange(4200.f, 15000.f), X = -2600 + FMath::Cos(A) * D, Y = FMath::Sin(A) * D * 1.2f; if (X > -300 || (X > -6200 && FMath::Abs(Y) < 3200)) continue; WCA::AddMesh(this, RootComponent, i & 1 ? TEXT("DeadTree_A") : TEXT("DeadTree_B"), FTransform(FRotator(0, T.FRandRange(0.f, 360.f), 0), FVector(X, Y, Round(X, Y) - 6), FVector(T.FRandRange(.9f, 1.7f)))); } }

	// Quiet limits around the play area. The wall itself belongs to the player.
	auto Box = [&](const FVector& At, const FVector& Size) { WCA::AddBox(this, RootComponent, At, FRotator::ZeroRotator, Size, TEXT("M_Metal"), false, true); };
	Box(FVector(105, 0, 300), FVector(70, 5000, 600));                     // nobody leaves
	Box(FVector(-2700, 2460, 300), FVector(5600, 40, 600)); Box(FVector(-2700, -2460, 300), FVector(5600, 40, 600));
	Box(FVector(-5500, 0, 300), FVector(40, 5000, 600));
}

void AWCScenery::Props()
{
	auto P = [&](const TCHAR* Name, float X, float Y, float Yaw, bool bCollide = true, float Z = 0, float S = 1) { return WCA::AddMesh(this, RootComponent, Name, FTransform(FRotator(0, Yaw, 0), FVector(X, Y, Z), FVector(S)), bCollide, true); };
	auto Tint = [&](UStaticMeshComponent* C, const FLinearColor& T) { if (C->GetNumMaterials()) if (auto* M = C->CreateDynamicMaterialInstance(0)) M->SetVectorParameterValue(TEXT("Tint"), T); };
	const FLinearColor Cols[] = {FLinearColor(.34f, .12f, .07f), FLinearColor(.12f, .22f, .20f), FLinearColor(.42f, .31f, .10f), FLinearColor(.17f, .20f, .27f)};
	int32 n = 0;
	for (float X = -5150; X < -700; X += 640) for (float S : {-1.f, 1.f})
	{
		if (S < 0 && X > -1700) continue;
		Tint(P(TEXT("Container"), X, S * 2330, 0), Cols[(n * 7 + 1) % 4]); if (n++ % 3 == 0) Tint(P(TEXT("Container"), X + 40, S * 2345, 2, true, 262), Cols[(n * 5 + 2) % 4]);
	}
	for (float Y = -2100; Y < 2200; Y += 640) Tint(P(TEXT("Container"), -5380, Y, 90), Cols[(n++ * 3) % 4]);
	P(TEXT("Shed"), -950, -1960, 90); P(TEXT("Shed_Glass"), -950, -1960, 90, false);
	for (const FVector2D& B : {FVector2D(-1500, -1420), FVector2D(-1440, -1480), FVector2D(-2620, 1560), FVector2D(-2560, 1620), FVector2D(-3000, -1500)}) P(TEXT("Barrel"), B.X, B.Y, B.X);
	for (const FVector2D& B : {FVector2D(-1700, -1560), FVector2D(-2400, 1700), FVector2D(-2430, 1560)}) P(TEXT("Pallet"), B.X, B.Y, B.Y);
	// Set dressing is data: Content/Data/dressing.json, Unreal centimetres and degrees.
	FString Json; TSharedPtr<FJsonObject> Root; const TArray<TSharedPtr<FJsonValue>>* Items = nullptr;
	if (FFileHelper::LoadFileToString(Json, *(FPaths::ProjectContentDir() / TEXT("Data/dressing.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) && Root && Root->TryGetArrayField(FStringView(TEXT("items")), Items))
		for (auto& V : *Items) if (auto O = V->AsObject()) { auto F = [&](const TCHAR* K, double D) { O->TryGetNumberField(FStringView(K), D); return float(D); }; bool bHit = false; O->TryGetBoolField(FStringView(TEXT("collide")), bHit);
			if (bHit && FMath::Abs(F(TEXT("y"), 0)) < 1650) continue; P(*O->GetStringField(FStringView(TEXT("mesh"))), F(TEXT("x"), 0), F(TEXT("y"), 0), F(TEXT("yaw"), 0), bHit, F(TEXT("z"), 0), F(TEXT("scale"), 1)); }
	auto Hill = [&](const TCHAR* Name, float X, float Y, float Yaw, float S = 1) { P(Name, X, Y, Yaw, false, WCHillZ(X, Y) - 4, S); };
	Hill(TEXT("CarWreck"), 2300, -1300, 34); Hill(TEXT("CarWreck"), 3900, 1500, -70); Hill(TEXT("CarWreck"), 6100, -400, 120);
	FRandomStream R(5);
	for (int32 i = 0; i < 26; ++i) { const float X = R.FRandRange(3500.f, 21000.f), Y = R.FRandRange(-9000.f, 9000.f); Hill(i & 1 ? TEXT("DeadTree_A") : TEXT("DeadTree_B"), X, Y, R.FRandRange(0.f, 360.f), R.FRandRange(.8f, 1.5f)); }
	Hill(TEXT("Pylon"), 14000, -5200, 20); Hill(TEXT("Pylon"), 17000, 5600, 24);
	for (float S : {-1.f, 1.f}) for (int32 i = 0; i < 10; ++i) Hill(TEXT("FencePanel"), 200 + i * 400, S * 2560, 90);
	Hill(TEXT("CarWreck"), 1300, 1900, 160);

	// Dead grass, thick beyond the killing ground and trampled thin near the wall.
	TArray<FTransform> Tufts[3]; for (int32 i = 0; i < 15000; ++i)
	{
		const float X = 260 + 8200 * FMath::Pow(R.FRand(), .8f), Y = R.FRandRange(-4200.f, 4200.f); const float Patch = FMath::PerlinNoise2D(FVector2D(X, Y) / 900) + FMath::PerlinNoise2D(FVector2D(X, Y) / 260) * .5f;
		if (Patch < .10f - FMath::Clamp((X - 1500) / 6000, 0.f, .35f)) continue;
		Tufts[i % 3].Add(FTransform(FRotator(R.FRandRange(-8.f, 8.f), R.FRandRange(0.f, 360.f), 0), FVector(X, Y, WCHillZ(X, Y) + 2), FVector(R.FRandRange(.8f, 1.7f), R.FRandRange(.8f, 1.7f), R.FRandRange(.6f, 1.35f))));
	}
	for (int32 k = 0; k < 3; ++k) { auto* C = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString(TEXT("Grass_")) + TCHAR('A' + k)), false, false); C->SetHasPerInstancePrevTransforms(false); C->AddInstances(Tufts[k], false, true, false); }
	for (int32 i = 0; i < 40; ++i) { const float X = R.FRandRange(500.f, 9000.f), Y = R.FRandRange(-3500.f, 3500.f); Hill(i & 1 ? TEXT("Rock_A") : TEXT("Rock_B"), X, Y, R.FRandRange(0.f, 360.f), R.FRandRange(.7f, 1.8f)); }
	Hill(TEXT("Debris_A"), 620, -420, 20); Hill(TEXT("Debris_A"), 1500, 1250, 200); Hill(TEXT("Debris_A"), 2800, -200, 90);

	for (int32 i = 0; i < 2400; ++i)
	{
		const float X = 9800 + 13500 * FMath::Pow(R.FRand(), 1.1f), Y = R.FRandRange(-9500.f, 9500.f) * (.45f + (X - 9800) / 15000);
		WaitSpots.Add(FTransform(FRotator(0, 180 + R.FRandRange(-40.f, 40.f), 0), FVector(X, Y, WCHillZ(X, Y)), FVector(R.FRandRange(.92f, 1.1f))));
	}
	WaitSpots.Sort([](const FTransform& A, const FTransform& B) { return A.GetLocation().X < B.GetLocation().X; });
	for (int32 v = 0; v < 4; ++v)
	{
		UInstancedStaticMeshComponent* C = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString::Printf(TEXT("Crowd_%c_LOD2"), TCHAR('A' + v))), false, false); C->SetNumCustomDataFloats(4);
		TArray<FTransform> T; for (int32 i = v; i < WaitSpots.Num(); i += 4) T.Add(WaitSpots[i]);
		C->AddInstances(T, false, true, false);
		for (int32 k = 0; k < T.Num(); ++k) { const float D[4] = {-R.FRand() * 40, 0, R.FRandRange(.25f, .5f), R.FRand()}; C->SetCustomData(k, MakeArrayView(D, 4), false); }
		C->MarkRenderStateDirty(); Waiting.Add(C);
	}
	Shown = WaitSpots.Num(); const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector); for (int32 v = 0; v < Waiting.Num(); ++v) { TArray<FTransform> T; T.Init(Hidden, Waiting[v]->GetInstanceCount()); Waiting[v]->BatchUpdateInstancesTransforms(0, T, true, true, true); } Shown = 0;
}

void AWCScenery::ShowWaiting(float Share)
{
	// A few at a time, furthest first, so nobody is seen to appear.
	const int32 N = WaitSpots.Num(), Want = FMath::RoundToInt32(Share * N); if (Want == Shown || !Waiting.Num()) return; const int32 To = Shown + FMath::Clamp(Want - Shown, -12, 12); const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
	for (int32 i = FMath::Min(To, Shown); i < FMath::Max(To, Shown); ++i) { const int32 k = N - 1 - i; Waiting[k % 4]->UpdateInstanceTransform(k / 4, To > Shown ? WaitSpots[k] : Hidden, true, false, true); }
	for (auto& W : Waiting) W->MarkRenderStateDirty(); Shown = To;
}
