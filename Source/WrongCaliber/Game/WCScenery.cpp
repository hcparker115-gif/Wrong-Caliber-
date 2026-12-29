#include "Game/WCScenery.h"
#include "Misc/FileHelper.h"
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
void AWCScenery::BeginPlay() { Super::BeginPlay(); Light(); Ground(); Props(); }

template <class T> static T* Comp(AActor* A, TFunctionRef<void(T*)> Set)
{
	T* C = NewObject<T>(A); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(A->GetRootComponent()); Set(C); C->RegisterComponent(); A->AddInstanceComponent(C); return C;
}

void AWCScenery::Light()
{
	// Late afternoon, heavy cloud, one break of sun low behind the hill.
	Comp<USkyAtmosphereComponent>(this, [](USkyAtmosphereComponent* C) {});
	Comp<UDirectionalLightComponent>(this, [](UDirectionalLightComponent* C)
	{
		C->SetRelativeRotation(FRotator(-24, 140, 0)); C->SetIntensity(5.f); C->SetLightColor(FLinearColor(1, .88f, .74f)); C->SetAtmosphereSunLight(true);
		C->LightSourceAngle = 3; C->DynamicShadowDistanceMovableLight = 14000; C->bCastCloudShadows = false; C->SetVolumetricScatteringIntensity(.6f);
	});
	Comp<UVolumetricCloudComponent>(this, [](UVolumetricCloudComponent* C)
	{
		if (auto* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst")))
		{
			auto* D = UMaterialInstanceDynamic::Create(M, C); D->SetScalarParameterValue(TEXT("Cloud_GlobalCoverage"), .12f); D->SetScalarParameterValue(TEXT("Cloud_GlobalDensity"), .012f); C->SetMaterial(D);
		}
		C->SetLayerBottomAltitude(2.2f); C->SetLayerHeight(4.f); C->SetViewSampleCountScale(.5f); C->SetReflectionViewSampleCountScale(.2f); C->SetShadowViewSampleCountScale(.2f);
	});
	Comp<USkyLightComponent>(this, [](USkyLightComponent* C) { C->bRealTimeCapture = true; C->SetIntensity(2.6f); C->SetLightColor(FLinearColor(.92f, .96f, 1)); C->SetLowerHemisphereColor(FLinearColor(.06f, .058f, .052f)); });
	Comp<UExponentialHeightFogComponent>(this, [](UExponentialHeightFogComponent* C)
	{
		C->SetFogDensity(.013f); C->SetFogHeightFalloff(.08f); C->SetStartDistance(1500); C->SetVolumetricFog(true); C->SetVolumetricFogDistance(7000); C->SetVolumetricFogExtinctionScale(1.2f);
	});
	Comp<UPostProcessComponent>(this, [](UPostProcessComponent* C)
	{
		C->bUnbound = true; FPostProcessSettings& S = C->Settings;
#define WC_PP(Name, Value) S.bOverride_##Name = true; S.Name = Value
		WC_PP(AutoExposureMinBrightness, -4.f); WC_PP(AutoExposureMaxBrightness, 4.f); WC_PP(AutoExposureBias, .5f); WC_PP(AutoExposureSpeedUp, 2.f); WC_PP(AutoExposureSpeedDown, 1.f);
		WC_PP(BloomIntensity, .35f); WC_PP(VignetteIntensity, .3f); WC_PP(FilmGrainIntensity, .12f); WC_PP(MotionBlurAmount, 0.f);
		WC_PP(ColorSaturation, FVector4(.94, .95, .97, 1)); WC_PP(ColorContrast, FVector4(1.05, 1.05, 1.05, 1)); WC_PP(AmbientOcclusionIntensity, .6f);
#undef WC_PP
	});
	// Work lights along the wall, aimed at the field.
	for (int32 k = -2; k <= 2; ++k)
	{
		if (k == 0) continue; const FVector At(-150, k * 900.f, 160);
		WCA::AddMesh(this, RootComponent, TEXT("Wall_Floodlight"), FTransform(At));
		Comp<USpotLightComponent>(this, [&](USpotLightComponent* C) { C->SetRelativeLocationAndRotation(At + FVector(30, 0, 235), FRotator(-9, k * 5.f, 0)); C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(450); C->SetLightColor(FLinearColor(1, .93f, .8f));
			C->SetAttenuationRadius(6500); C->SetInnerConeAngle(16); C->SetOuterConeAngle(38); C->SetCastShadows(false); C->SetVolumetricScatteringIntensity(.25f); });
	}
	WCA::AddMesh(this, RootComponent, TEXT("Wall_PA"), FTransform(FRotator(0, 180, 0), FVector(-240, 2020, 0)));
	// Yard lamps.
	for (const FVector& At : {FVector(-2650, -1700, 0), FVector(-2650, 1750, 0)})
	{
		WCA::AddMesh(this, RootComponent, TEXT("LightMast"), FTransform(At), true); WCA::AddMesh(this, RootComponent, TEXT("LightMast_Lens"), FTransform(At));
		Comp<USpotLightComponent>(this, [&](USpotLightComponent* C) { C->SetRelativeLocationAndRotation(At + FVector(60, 0, 860), (FVector(-2300, 0, 0) - At - FVector(0, 0, 860)).Rotation()); C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(160);
			C->SetLightColor(FLinearColor(1, .78f, .5f)); C->SetAttenuationRadius(3600); C->SetOuterConeAngle(58); C->SetCastShadows(false); });
	}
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
	Sheet(TEXT("M_Ground_Yard"), -7000, 20, -4000, 4000, 8, 8, 400, [](float, float) { return 0.f; }, true);
	Sheet(TEXT("M_Ground_Field"), 20, 26000, -16000, 16000, 130, 90, 400, [](float X, float Y) { return WCHillZ(X, Y) + FMath::PerlinNoise2D(FVector2D(X, Y) / 700.) * FMath::Clamp((X - 100) / 40, 0.f, 9.f); }, false);

	// Ramps up to the walkway and quiet walls around the play area.
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	auto Box = [&](const FVector& At, const FRotator& R, const FVector& Size, const TCHAR* Mat, bool bShow)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(Cube); C->SetupAttachment(RootComponent); C->SetRelativeTransform(FTransform(R, At, Size / 100));
		C->SetCollisionProfileName(TEXT("BlockAll")); if (auto* M = WCA::Mat(Mat)) C->SetMaterial(0, M); C->SetVisibility(bShow); C->RegisterComponent(); AddInstanceComponent(C);
	};
	for (float Y : {-1400.f, 200.f, 1400.f})
	{
		const float Len = FMath::Sqrt(380.f * 380 + 160 * 160), Deg = FMath::RadiansToDegrees(FMath::Atan2(160.f, 380.f));
		Box(FVector(-350, Y, 76), FRotator(Deg, 0, 0), FVector(Len, 110, 8), TEXT("M_Metal"), true);
		for (float S : {-1.f, 1.f}) Box(FVector(-350, Y + S * 56, 82), FRotator(Deg, 0, 0), FVector(Len, 5, 16), TEXT("M_Hazard"), true);
	}
	Box(FVector(-96, 0, 153), FRotator::ZeroRotator, FVector(128, 4800, 12), TEXT("M_Metal"), false);                    // walkway floor
	// The rail along the back of the walkway, broken where the ramps arrive.
	const float Rail[] = {-2400, -1466, -1334, 134, 266, 1334, 1466, 2400}; for (int32 i = 0; i < 8; i += 2) Box(FVector(-154, (Rail[i] + Rail[i + 1]) / 2, 210), FRotator::ZeroRotator, FVector(8, Rail[i + 1] - Rail[i], 110), TEXT("M_Metal"), false);
	Box(FVector(20, 0, 250), FRotator::ZeroRotator, FVector(70, 4800, 500), TEXT("M_Metal"), false);                     // nobody jumps over the wall
	Box(FVector(-2700, 2460, 300), FRotator::ZeroRotator, FVector(5600, 40, 600), TEXT("M_Metal"), false); Box(FVector(-2700, -2460, 300), FRotator::ZeroRotator, FVector(5600, 40, 600), TEXT("M_Metal"), false);
	Box(FVector(-5500, 0, 300), FRotator::ZeroRotator, FVector(40, 5000, 600), TEXT("M_Metal"), false);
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
	P(TEXT("Terminal"), -1960, -420, 200); P(TEXT("Terminal_Screen"), -1960, -420, 200, false);
	for (const FVector2D& B : {FVector2D(-1500, -1420), FVector2D(-1440, -1480), FVector2D(-2620, 1560), FVector2D(-2560, 1620), FVector2D(-420, 1500), FVector2D(-3000, -1500)}) P(TEXT("Barrel"), B.X, B.Y, B.X);
	for (const FVector2D& B : {FVector2D(-1700, -1560), FVector2D(-2400, 1700), FVector2D(-2430, 1560)}) P(TEXT("Pallet"), B.X, B.Y, B.Y);
	// Set dressing is data: Content/Data/dressing.json, Unreal centimetres and degrees.
	FString Json; TSharedPtr<FJsonObject> Root; const TArray<TSharedPtr<FJsonValue>>* Items = nullptr;
	if (FFileHelper::LoadFileToString(Json, *(FPaths::ProjectContentDir() / TEXT("Data/dressing.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) && Root && Root->TryGetArrayField(FStringView(TEXT("items")), Items))
		for (auto& V : *Items) if (auto O = V->AsObject()) { auto F = [&](const TCHAR* K, double D) { O->TryGetNumberField(FStringView(K), D); return float(D); }; bool bHit = false; O->TryGetBoolField(FStringView(TEXT("collide")), bHit);
			P(*O->GetStringField(FStringView(TEXT("mesh"))), F(TEXT("x"), 0), F(TEXT("y"), 0), F(TEXT("yaw"), 0), bHit, F(TEXT("z"), 0), F(TEXT("scale"), 1)); }
	auto Hill = [&](const TCHAR* Name, float X, float Y, float Yaw, float S = 1) { P(Name, X, Y, Yaw, false, WCHillZ(X, Y) - 4, S); };
	Hill(TEXT("CarWreck"), 2300, -1300, 34); Hill(TEXT("CarWreck"), 3900, 1500, -70); Hill(TEXT("CarWreck"), 6100, -400, 120);
	FRandomStream R(5);
	for (int32 i = 0; i < 26; ++i) { const float X = R.FRandRange(3500.f, 21000.f), Y = R.FRandRange(-9000.f, 9000.f); Hill(i & 1 ? TEXT("DeadTree_A") : TEXT("DeadTree_B"), X, Y, R.FRandRange(0.f, 360.f), R.FRandRange(.8f, 1.5f)); }
	Hill(TEXT("Pylon"), 14000, -5200, 20); Hill(TEXT("Pylon"), 17000, 5600, 24);
	for (float S : {-1.f, 1.f}) for (int32 i = 0; i < 10; ++i) Hill(TEXT("FencePanel"), 200 + i * 400, S * 2560, 90);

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
	Shown = WaitSpots.Num();
}

void AWCScenery::ShowWaiting(int64 Left, int32 Alive)
{
	const int32 Want = FMath::Clamp(int32(double(Left - Alive) / double(wc::kHorde) * WaitSpots.Num()), 0, WaitSpots.Num()); if (Want >= Shown) return;
	const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
	for (int32 i = Want; i < Shown; ++i) Waiting[i % 4]->UpdateInstanceTransform(i / 4, Hidden, true, i + 4 >= Shown, true);    // the back of the queue leaves first
	Shown = Want;
}
