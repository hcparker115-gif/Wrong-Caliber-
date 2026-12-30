// The first street: a flat start, ruins on both sides, a bank of ammunition across the road, and a pump on the far side of it.
#include "City/CityMode.h"
#include "Game/WCScenery.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "ProceduralMeshComponent.h"

static float Ease(float a, float b, float x) { const float t = FMath::Clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }
static float Wave(float X, float Y, float S, float O = 0) { return FMath::PerlinNoise2D(FVector2D(X / S + O, Y / S - O)); }

float AWCCityWorld::Shape(float X, float Y)
{
	const float Flat = 1 - Ease(1800, 5200, X); float h = 34 + Wave(X, Y, 900) * 26 + Wave(X, Y, 2600, 7) * 34 + Wave(X, Y, 330, 3) * 7; h = FMath::Lerp(h, 20 + Wave(X, Y, 800) * 9, Flat);
	h += 60 * FMath::Max(0.f, Wave(X, Y, 4200, 21) - .1f) * (1 - Flat); h = FMath::Clamp(h, 9.f, 128.f);
	// It has drifted up against the fronts of the buildings.
	const float Edge = FMath::Abs(Y); if (X > 3000 && X < 14300) h += 46 * Ease(2050, 2650, Edge) * (1 - Ease(2650, 3000, Edge));
	// The bank. Front slope walks up, back slope is where they have been waiting.
	const float Ridge = Ease(16500, 18100, X + Wave(X, Y, 1300, 5) * 500) * (1 - Ease(19300, 20700, X + Wave(X, Y, 1500, 9) * 400)), Side = Ease(-4500, -4100, Y) * (1 - Ease(3900, 4400, Y)); h += (560 + Wave(X, Y, 1100, 13) * 110) * Ridge * Side;
	// Nobody gets round the south side of the baths.
	h += 420 * Ease(16900, 17800, X) * (1 - Ease(19600, 20600, X)) * (1 - Ease(-6900, -6100, Y)); h += 380 * Ease(8700, 9700, FMath::Abs(Y)) * (.6f + Wave(X, Y, 1500, 31)) * Ease(2500, 5500, X);
	return h;
}

void AWCCityWorld::Build(AWCField* Field)
{
	WCSky(this); FRandomStream R(77);
	auto Block = [&](const TCHAR* N, float X, float Y, float Yaw, const FVector& Half) { Blocks.Add({FVector2D(X, Y), FVector2D(Half.X, Half.Y), Yaw, float(Half.Z * 2)}); USceneComponent* Part = nullptr; if (WCA::Mesh(N)) Part = WCA::AddMesh(this, RootComponent, N, FTransform(FRotator(0, Yaw, 0), FVector(X, Y, 0)), false, true); else Part = WCA::AddBox(this, RootComponent, FVector(X, Y, Half.Z), FRotator(0, Yaw, 0), Half * 2, TEXT("M_Metal"), true, false); BlockParts.Add(Part); };
	auto Find = [&](ECityThing K, const TCHAR* N, float X, float Y, float Yaw, const FVector& Half) { FCityFind& F = Finds.AddDefaulted_GetRef(); F.Kind = K; F.P = FVector(X, Y, 0); F.Yaw = Yaw; F.Block = Blocks.Num(); const bool bArt = WCA::Mesh(N) != nullptr; Block(N, X, Y, Yaw, Half); F.Part = BlockParts.Last(); F.Up = bArt ? 0 : Half.Z; if (const FString Ln = FString(N) + TEXT("_Lens"); WCA::Mesh(Ln)) F.Lens = WCA::AddMesh(this, RootComponent, Ln, FTransform(FRotator(0, Yaw, 0), F.P)); if (Half.Z > 135 && K != ECityThing::Bus) Blocks.Last().High = 301; };
	const FVector A(1200, 700, 750), B(900, 800, 450), C(1500, 700, 1000);
	Block(TEXT("Ruin_A"), 4300, 3450, 0, A); Block(TEXT("Ruin_C"), 7150, 3500, 0, C); Block(TEXT("Ruin_B"), 10650, 3500, 180, B); Block(TEXT("Ruin_A"), 13000, 3450, 180, A);
	Block(TEXT("Ruin_C"), 4500, -3500, 180, C); Block(TEXT("Ruin_B"), 7450, -3600, 0, B); Block(TEXT("Ruin_A"), 9950, -3450, 180, A); Block(TEXT("Ruin_C"), 13000, -3500, 0, C);
	Block(TEXT("Ruin_C"), 18600, 4900, 0, C); Block(TEXT("Ruin_B"), 5200, 6900, 90, B); Block(TEXT("Ruin_A"), 11500, 7000, 0, A); Block(TEXT("Ruin_B"), 6200, -7000, 0, B); Block(TEXT("Ruin_C"), 11200, -7200, 180, C); Block(TEXT("Ruin_A"), 25500, 5600, 90, A); Block(TEXT("Ruin_C"), 26300, -3900, 0, C); Block(TEXT("Ruin_B"), 23000, -5600, 90, B);
	Block(TEXT("Baths"), 18500, -5300, 180, FVector(1800, 900, 550)); Find(ECityThing::Bus, TEXT("Bus_Wreck"), 21900, 7300, 24, FVector(550, 140, 130)); Find(ECityThing::Wreck, TEXT("CarWreck"), 3300, 1900, 70, FVector(210, 90, 70)); Find(ECityThing::Wreck, TEXT("CarWreck"), 11900, -1900, -20, FVector(210, 90, 70)); Find(ECityThing::Wreck, TEXT("CarWreck"), 8700, 5600, 110, FVector(210, 90, 70));
	// Small buildings that nobody has got round to flattening. Too tall to drive over, not too heavy to steal.
	Find(ECityThing::Kiosk, TEXT("FK_Kiosk"), 8900, 2300, -90, FVector(130, 180, 142.5)); Find(ECityThing::Gunsmith, TEXT("FK_Gunsmith"), 14700, -2250, 90, FVector(150, 200, 142.5)); Find(ECityThing::Signal, TEXT("FK_Signal"), 23300, 2700, 0, FVector(150, 150, 142.5));
	Field->Fill([](float X, float Y) { return Shape(X, Y); }); auto Ground = [&](float X, float Y) { return FVector(X, Y, Field->HeightAt(X, Y)); };

	// Skyline and set dressing: nothing out here is ever reached.
	auto Far = [&](const TCHAR* N, float X, float Y, float Yaw, float S = 1) { if (WCA::Mesh(N)) WCA::AddMesh(this, RootComponent, N, FTransform(FRotator(0, Yaw, 0), FVector(X, Y, -40), FVector(S)), false, true)->SetCastShadow(FMath::Abs(Y) < 14000); };
	Far(TEXT("Overpass"), 30200, -700, 90); Far(TEXT("Overpass"), 30200, 2800, 90); Far(TEXT("Water_Tower"), 28500, 9500, 30); Far(TEXT("Water_Tower"), 9000, -12800, 80); static const TCHAR* Rn[] = {TEXT("Ruin_A"), TEXT("Ruin_B"), TEXT("Ruin_C")};
	for (int32 i = 0; i < 46; ++i) { const float a = R.FRandRange(0.f, 6.283f), X = 14000 + FMath::Cos(a) * R.FRandRange(24000.f, 42000.f), Y = FMath::Sin(a) * R.FRandRange(13500.f, 34000.f); if (X > -7500 && X < 35500 && FMath::Abs(Y) < 11800) continue; Far(Rn[R.RandRange(0, 2)], X, Y, R.FRandRange(0.f, 360.f), R.FRandRange(1.f, 1.7f)); }
	for (int32 i = 0; i < 26; ++i) { const bool bRock = i % 3 == 0; const float X = R.FRandRange(2600.f, 27000.f), Y = (i & 1 ? 1 : -1) * R.FRandRange(2150.f, 2550.f); if (X > 14200 && X < 21000) continue; if (WCA::Mesh(bRock ? TEXT("Rock_A") : TEXT("Debris_A"))) WCA::AddMesh(this, RootComponent, bRock ? TEXT("Rock_A") : TEXT("Debris_A"), FTransform(FRotator(0, R.FRandRange(0.f, 360.f), 0), Ground(X, Y) - FVector(0, 0, 25), FVector(R.FRandRange(.7f, 1.3f)))); }

	// The ammunition does not stop where the map does.
	auto* M = NewObject<UProceduralMeshComponent>(this); M->SetupAttachment(RootComponent); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->RegisterComponent(); AddInstanceComponent(M); TArray<FVector> V, N; TArray<FVector2D> UV; TArray<FLinearColor> Col; TArray<FProcMeshTangent> T; TArray<int32> I;
	constexpr float x0 = AWCField::X0 + 50, y0 = AWCField::Y0 + 50, x1 = x0 + 39900, y1 = y0 + 19900; constexpr int32 Nx = 60, Ny = 48; TArray<float> Xs, Ys; auto Axis = [](TArray<float>& O, float a, float b, int32 n, int32 Out) { for (int32 i = Out; i > 0; --i) O.Add(a - 900 * FMath::Pow(1.45f, float(i)) + 900); for (int32 i = 0; i <= n; ++i) O.Add(FMath::Lerp(a, b, float(i) / n)); for (int32 i = 1; i <= Out; ++i) O.Add(b + 900 * FMath::Pow(1.45f, float(i)) - 900); }; Axis(Xs, x0, x1, Nx, 13); Axis(Ys, y0, y1, Ny, 13);
	auto Out = [&](float X, float Y) { const float dx = FMath::Max3(x0 - X, X - x1, 0.f), dy = FMath::Max3(y0 - Y, Y - y1, 0.f), d = FMath::Sqrt(dx * dx + dy * dy); return d < 1 ? 40.f : 40 + Ease(0, 5000, d) * (140 + 260 * Wave(X, Y, 5200, 41) + 90 * Wave(X, Y, 1700, 2)); };
	for (float Y : Ys) for (float X : Xs) { V.Add(FVector(X, Y, Out(X, Y))); N.Add(FVector(Out(X - 100, Y) - Out(X + 100, Y), Out(X, Y - 100) - Out(X, Y + 100), 200).GetSafeNormal()); UV.Add(FVector2D(X, Y) / 200); Col.Add(FLinearColor(0, 0, 1)); T.Add(FProcMeshTangent(1, 0, 0)); }
	const int32 W = Xs.Num(); for (int32 y = 0; y + 1 < Ys.Num(); ++y) for (int32 x = 0; x + 1 < W; ++x) { const float cx = (Xs[x] + Xs[x + 1]) / 2, cy = (Ys[y] + Ys[y + 1]) / 2; if (cx > x0 && cx < x1 && cy > y0 && cy < y1) continue; const int32 a = y * W + x; I.Append({a, a + W, a + 1, a + 1, a + W, a + W + 1}); }
	M->CreateMeshSection_LinearColor(0, V, I, N, UV, Col, T, false); if (auto* X = WCA::Mat(TEXT("M_Pile"))) M->SetMaterial(0, X); M->SetCastShadow(false);
	WCA::AddBox(this, RootComponent, FVector(14000, 0, -12), FRotator::ZeroRotator, FVector(41000, 21000, 10), TEXT("M_Ground_Yard"), true, false);

	// The pump, and everything worth driving out for.
	const FVector Pm = Pump(); const FVector G = Ground(Pm.X, Pm.Y) - FVector(0, 0, 20); if (WCA::Mesh(TEXT("Fuel_Pump"))) { WCA::AddMesh(this, RootComponent, TEXT("Fuel_Pump"), FTransform(FRotator(0, -90, 0), G, FVector(1.35f))); WCA::AddMesh(this, RootComponent, TEXT("Fuel_Pump_Lens"), FTransform(FRotator(0, -90, 0), G, FVector(1.35f))); } else WCA::AddBox(this, RootComponent, G + FVector(0, 0, 95), FRotator::ZeroRotator, FVector(80, 60, 190), TEXT("M_Hazard"), true, false);
	auto Lamp = [&](const FVector& At, float Cd, const FLinearColor& Cl) { auto* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetRelativeLocation(At); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(Cl); L->SetAttenuationRadius(1100); L->SetCastShadows(false); L->RegisterComponent(); AddInstanceComponent(L); }; Lamp(G + FVector(0, -120, 300), 60, FLinearColor(1, .5f, .2f));
	auto Put = [&](float X, float Y, int32 Kind) { FCityLoot& K = Loot.AddDefaulted_GetRef(); K.Kind = Kind; K.P = Ground(X, Y); const FTransform At(FRotator(R.FRandRange(-6.f, 6.f), R.FRandRange(0.f, 360.f), R.FRandRange(-6.f, 6.f)), K.P - FVector(0, 0, 9)); const TCHAR* Nm = Kind ? TEXT("Parts_Crate") : TEXT("Fuel_Drum"); if (WCA::Mesh(Nm)) { K.Parts.Add(WCA::AddMesh(this, RootComponent, Nm, At)); if (Kind) K.Parts.Add(WCA::AddMesh(this, RootComponent, TEXT("Parts_Crate_Lens"), At)); } else K.Parts.Add(WCA::AddBox(this, RootComponent, K.P + FVector(0, 0, 45), FRotator::ZeroRotator, FVector(60, 60, 90), Kind ? TEXT("M_Metal") : TEXT("M_Hazard"), true, false)); };
	Put(9050, 5000, 0); Put(5900, -5300, 0); Put(15800, 6900, 0); Put(21200, 6500, 0); Put(22600, -2300, 0); Put(2300, 6300, 0);
	Put(7900, 5250, 1); Put(8700, -5400, 2); Put(16000, -3100, 3); Put(22300, 6600, 4);
	for (auto& K : Loot) Lamp(K.P + FVector(0, 0, 190), K.Kind ? 10 : 7, K.Kind ? FLinearColor(.4f, .8f, 1) : FLinearColor(1, .3f, .1f));
}
