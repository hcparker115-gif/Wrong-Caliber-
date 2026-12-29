#include "Game/WCPile.h"
#include "Game/WCAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

static constexpr float GLayerTop[4] = {1.f, .70f, .35f, 0.f};      // share of the original height where each layer starts

AWCPile::AWCPile()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Surface = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Surface")); Surface->SetupAttachment(RootComponent);
	Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Blocker = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Blocker")); Blocker->SetupAttachment(RootComponent);
	Blocker->bUseAsyncCooking = true; Blocker->SetVisibility(false); Blocker->SetCastShadow(false);
}

void AWCPile::BeginPlay()
{
	Super::BeginPlay();
	H0.SetNumZeroed(N * N);
	double Volume = 0;
	for (int32 y = 0; y < N; ++y) for (int32 x = 0; x < N; ++x)
	{
		const FVector2D P((x - (N - 1) * .5) * Cell, (y - (N - 1) * .5) * Cell);
		const double Lump = FMath::PerlinNoise2D(P / 520. + FVector2D(3.1, 7.7)) * .22 + FMath::PerlinNoise2D(P / 170. + FVector2D(9.3, 1.2)) * .06;
		const double r = P.Size() / (Radius * (1 + .12 * FMath::PerlinNoise2D(P.GetSafeNormal() * 1.7 + FVector2D(5, 5))));
		const double Cone = FMath::Clamp(1.06 - r, 0., 1.);
		H0[I(x, y)] = r >= 1 ? 0 : float(FMath::Min(Height * (Cone * .97 + Lump * FMath::Clamp(Cone * 3, 0., 1.)), Height * .93));
		H0[I(x, y)] = FMath::Max(0.f, H0[I(x, y)]);
		Volume += H0[I(x, y)] * Cell * Cell;
	}
	H = H0;
	int64 Total = 0; for (auto L : wc::kLayerSize) Total += L;
	VolumePerRound = float(Volume / double(Total));

	FRandomStream Rng(77);
	for (float y = -Radius; y <= Radius; y += 66) for (float x = -Radius; x <= Radius; x += 66)
	{
		FClump C; C.At = FVector2f(x + Rng.FRandRange(-26.f, 26.f), y + Rng.FRandRange(-26.f, 26.f)); C.Yaw = Rng.FRandRange(0.f, 360.f); C.Size = Rng.FRandRange(.85f, 1.2f);
		if (C.At.Size() < Radius * 1.05f) ClumpInfo.Add(C);
	}
	TArray<FTransform> Hidden; Hidden.Init(FTransform(FQuat::Identity, FVector(0, 0, -500), FVector::ZeroVector), ClumpInfo.Num());
	for (int32 L = 0; L < 3; ++L)
	{
		UInstancedStaticMeshComponent* C = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString::Printf(TEXT("Pile_L%d"), L)));
		C->AddInstances(Hidden, false, false, false); Clumps.Add(C);
	}
	Rebuild(true);
}

void AWCPile::Load(const TArray<float>& In) { if (In.Num() == H.Num()) { H = In; Rebuild(true); } }

float AWCPile::HeightAt(const FVector& W) const
{
	const FVector L = W - GetActorLocation();
	const float fx = FMath::Clamp(float(L.X) / Cell + (N - 1) * .5f, 0.f, N - 1.001f), fy = FMath::Clamp(float(L.Y) / Cell + (N - 1) * .5f, 0.f, N - 1.001f);
	const int32 x = int32(fx), y = int32(fy); const float a = fx - x, b = fy - y;
	return FMath::Lerp(FMath::Lerp(H[I(x, y)], H[I(x + 1, y)], a), FMath::Lerp(H[I(x, y + 1)], H[I(x + 1, y + 1)], a), b);
}

static int32 CellIndex(const AWCPile& P, const FVector& W, int32& x, int32& y)
{
	const FVector L = W - P.GetActorLocation();
	x = FMath::Clamp(FMath::RoundToInt32(L.X / AWCPile::Cell + (AWCPile::N - 1) * .5), 0, AWCPile::N - 1);
	y = FMath::Clamp(FMath::RoundToInt32(L.Y / AWCPile::Cell + (AWCPile::N - 1) * .5), 0, AWCPile::N - 1);
	return y * AWCPile::N + x;
}

int32 AWCPile::LayerOfColumn(int32 i) const
{
	if (H0[i] < 30) return 0;                            // the thin skirt is always surface rounds
	const float f = H[i] / H0[i];
	return f > GLayerTop[1] ? 0 : f > GLayerTop[2] ? 1 : 2;
}
int32 AWCPile::LayerAt(const FVector& W) const { int32 x, y; return LayerOfColumn(CellIndex(*this, W, x, y)); }
float AWCPile::FloorOf(int32 i, int32 Deepest) const { return Deepest >= 2 || H0[i] < 30 || H[i] < 14 ? 0.f : H0[i] * GLayerTop[Deepest + 1] + 1.f; }

bool AWCPile::CanDig(const FVector& W, const wc::Rules& R) const
{
	int32 cx, cy; CellIndex(*this, W, cx, cy); const int32 D = R.DeepestLayer();
	for (int32 y = FMath::Max(0, cy - 1); y <= FMath::Min(N - 1, cy + 1); ++y) for (int32 x = FMath::Max(0, cx - 1); x <= FMath::Min(N - 1, cx + 1); ++x)
		if (H[I(x, y)] - FloorOf(I(x, y), D) > 1) return true;
	return false;
}

void AWCPile::Dig(const FVector& W, float Rounds, const wc::Rules& R)
{
	int32 cx, cy; CellIndex(*this, W, cx, cy); const int32 D = R.DeepestLayer(); constexpr int32 Reach = 2;
	float Take = Rounds * VolumePerRound / (Cell * Cell);
	for (int32 Pass = 0; Pass < 3 && Take > .01f; ++Pass)
	{
		float Sum = 0;
		for (int32 y = FMath::Max(0, cy - Reach); y <= FMath::Min(N - 1, cy + Reach); ++y) for (int32 x = FMath::Max(0, cx - Reach); x <= FMath::Min(N - 1, cx + Reach); ++x)
			if (H[I(x, y)] > FloorOf(I(x, y), D)) Sum += FMath::Exp(-.45f * float((x - cx) * (x - cx) + (y - cy) * (y - cy)));
		if (Sum <= 0) break;
		const float Unit = Take / Sum; Take = 0;
		for (int32 y = FMath::Max(0, cy - Reach); y <= FMath::Min(N - 1, cy + Reach); ++y) for (int32 x = FMath::Max(0, cx - Reach); x <= FMath::Min(N - 1, cx + Reach); ++x)
		{
			const int32 i = I(x, y); const float F = FloorOf(i, D); if (H[i] <= F) continue;
			const float Want = Unit * FMath::Exp(-.45f * float((x - cx) * (x - cx) + (y - cy) * (y - cy))), Got = FMath::Min(Want, H[i] - F);
			H[i] -= Got; Take += Want - Got;
		}
	}
	bDirty = bBlockerDirty = bSettling = true;
}

void AWCPile::Reconcile(const wc::Rules& R)
{
	const double Want = double(R.PileLeft()) * VolumePerRound; double Have = 0; for (float h : H) Have += h * Cell * Cell;
	if (Want <= 0) { if (Have > 0) { for (float& h : H) h = 0; bDirty = bBlockerDirty = true; } return; }
	// Never leave a dusting nobody can pick up: gather it into one heap.
	const int32 D = R.DeepestLayer(); bool bAny = false; for (int32 i = 0; i < H.Num() && !bAny; ++i) bAny = H[i] - FloorOf(i, D) > 1.5f; if (!bAny) { for (float& h : H) h = 0; Have = 0; }
	if (Have < Want * .5)
	{
		// Rounds came back after their spot was cleared: a small heap in the middle of the slab.
		const double Add = Want - Have; const int32 Reach = FMath::Clamp(int32(FMath::Sqrt(Add / (Cell * Cell * 18.))), 1, 8), c = N / 2; double Sum = 0;
		auto W = [&](int32 x, int32 y) { return FMath::Max(0., 1.05 - FMath::Sqrt(double((x - c) * (x - c) + (y - c) * (y - c))) / (Reach + .5)); };
		for (int32 y = c - Reach; y <= c + Reach; ++y) for (int32 x = c - Reach; x <= c + Reach; ++x) Sum += W(x, y);
		for (int32 y = c - Reach; y <= c + Reach; ++y) for (int32 x = c - Reach; x <= c + Reach; ++x) H[I(x, y)] += float(Add * W(x, y) / Sum / (Cell * Cell));
		bDirty = bBlockerDirty = bSettling = true; return;
	}
	const double Ratio = Want / Have; if (FMath::Abs(Ratio - 1) < .004) return;
	for (float& h : H) h *= float(FMath::Clamp(Ratio, .9, 1.1)); bDirty = bBlockerDirty = true;
}
bool AWCPile::HasRoundsNear(const FVector& Around, float MinR, float MaxR, const wc::Rules& R) const
{
	const int32 D = R.DeepestLayer(); for (int32 y = 0; y < N; ++y) for (int32 x = 0; x < N; ++x) { const float Free = H[I(x, y)] - FloorOf(I(x, y), D); if (Free < 5) continue; const FVector P = GetActorLocation() + FVector((x - (N - 1) * .5) * Cell, (y - (N - 1) * .5) * Cell, 0); const double d = FVector::Dist2D(P, Around); if (d >= MinR && d <= MaxR) return true; }
	return false;
}

void AWCPile::Relax(int32 Deepest)
{
	// Loose rounds slide until no slope is steeper than about 38 degrees.
	constexpr float MaxStep = Cell * .78f; bool bMoved = false;
	for (int32 y = 0; y < N - 1; ++y) for (int32 x = 0; x < N - 1; ++x) for (int32 k = 0; k < 2; ++k)
	{
		const int32 a = I(x, y), b = k ? I(x, y + 1) : I(x + 1, y);
		const float d = H[a] - H[b]; if (FMath::Abs(d) <= MaxStep) continue;
		const int32 Hi = d > 0 ? a : b, Lo = d > 0 ? b : a;
		const float Move = FMath::Min((FMath::Abs(d) - MaxStep) * .35f, H[Hi] - FloorOf(Hi, Deepest)); if (Move <= .05f) continue;
		H[Hi] -= Move; H[Lo] += Move; bMoved = true;
	}
	bSettling = bMoved; if (bMoved) bDirty = bBlockerDirty = true;
}

void AWCPile::Advance(float Dt, const wc::Rules& R)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCPile_Advance);
	SinceSurface += Dt; SinceBlocker += Dt;
	if (bSettling && SinceSurface > .1f) Relax(R.DeepestLayer());
	if (bDirty && SinceSurface > .1f) { SinceSurface = 0; Rebuild(false); }
}

void AWCPile::Rebuild(bool bAll)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCPile_Rebuild);
	bDirty = false;
	TArray<FVector> V; TArray<FVector> Nm; TArray<FVector2D> UV; TArray<FLinearColor> C; TArray<FProcMeshTangent> T; TArray<int32> Tri;
	V.SetNumUninitialized(N * N); Nm.SetNumUninitialized(N * N); UV.SetNumUninitialized(N * N); C.SetNumUninitialized(N * N); T.SetNumUninitialized(N * N);
	auto At = [&](int32 x, int32 y) { return H[I(FMath::Clamp(x, 0, N - 1), FMath::Clamp(y, 0, N - 1))]; };
	for (int32 y = 0; y < N; ++y) for (int32 x = 0; x < N; ++x)
	{
		const int32 i = I(x, y); const FVector P((x - (N - 1) * .5) * Cell, (y - (N - 1) * .5) * Cell, H[i] - (H[i] < 2 ? 12 : 0));
		const FVector G(At(x - 1, y) - At(x + 1, y), At(x, y - 1) - At(x, y + 1), Cell * 2);
		V[i] = P; Nm[i] = G.GetSafeNormal(); UV[i] = FVector2D(P.X, P.Y) / 200.; T[i] = FProcMeshTangent(FVector(Nm[i].Z, 0, -Nm[i].X).GetSafeNormal(), false);
		const int32 L = LayerOfColumn(i); C[i] = FLinearColor(L == 1 ? 1.f : 0.f, L == 2 ? 1.f : 0.f, FMath::Clamp(H[i] / 20, 0.f, 1.f));
	}
	if (Surface->GetNumSections() == 0)
	{
		for (int32 y = 0; y < N - 1; ++y) for (int32 x = 0; x < N - 1; ++x) { const int32 a = I(x, y), b = I(x + 1, y), c = I(x, y + 1), d = I(x + 1, y + 1); Tri.Append({a, c, b, b, c, d}); }
		Surface->CreateMeshSection_LinearColor(0, V, Tri, Nm, UV, C, T, false);
		if (auto* M = WCA::Mat(TEXT("M_Pile"))) Surface->SetMaterial(0, M);
	}
	else Surface->UpdateMeshSection_LinearColor(0, V, Nm, UV, C, T);

	if (bAll || (bBlockerDirty && SinceBlocker > 1.2f))
	{
		bBlockerDirty = false; SinceBlocker = 0;
		constexpr int32 S = 2, M = N / S; TArray<FVector> BV; TArray<int32> BT;
		for (int32 y = 0; y < M; ++y) for (int32 x = 0; x < M; ++x) BV.Add(V[I(x * S, y * S)]);
		for (int32 y = 0; y < M - 1; ++y) for (int32 x = 0; x < M - 1; ++x) { const int32 a = y * M + x, b = a + 1, c = a + M, d = c + 1; BT.Append({a, c, b, b, c, d}); }
		Blocker->CreateMeshSection_LinearColor(0, BV, BT, TArray<FVector>(), TArray<FVector2D>(), TArray<FLinearColor>(), TArray<FProcMeshTangent>(), true);
	}
	else if (bBlockerDirty) bDirty = true;          // come back for it

	bool Changed[3] = {bAll, bAll, bAll};
	const FTransform Hidden(FQuat::Identity, FVector(0, 0, -500), FVector::ZeroVector);
	for (int32 k = 0; k < ClumpInfo.Num(); ++k)
	{
		FClump& K = ClumpInfo[k]; const FVector W = GetActorLocation() + FVector(K.At.X, K.At.Y, 0);
		const float Z = HeightAt(W); const int8 L = Z < 9 ? int8(3) : int8(LayerAt(W));
		if (!bAll && L == K.Shown && FMath::Abs(Z - K.Z) < 1.5f) continue;
		if (K.Shown >= 0 && K.Shown < 3 && K.Shown != L) { Clumps[K.Shown]->UpdateInstanceTransform(k, Hidden, false, false, true); Changed[K.Shown] = true; }
		if (L < 3)
		{
			int32 x, y; CellIndex(*this, W, x, y);
			const FQuat Q = FQuat::FindBetweenNormals(FVector::UpVector, FVector(Nm[I(x, y)])) * FQuat(FVector::UpVector, FMath::DegreesToRadians(K.Yaw));
			Clumps[L]->UpdateInstanceTransform(k, FTransform(Q, FVector(K.At.X, K.At.Y, Z - 9), FVector(K.Size, K.Size, K.Size * FMath::Clamp(Z / 40, .3f, 1.f))), false, false, true);
			Changed[L] = true;
		}
		K.Shown = L; K.Z = Z;
	}
	for (int32 L = 0; L < 3; ++L) if (Changed[L]) Clumps[L]->MarkRenderStateDirty();
}

bool AWCPile::Trace(const FVector& From, const FVector& Dir, float Range, FVector& Hit) const
{
	for (float t = 20; t < Range; t += 12)
	{
		const FVector P = From + Dir * t; const FVector L = P - GetActorLocation();
		if (FMath::Abs(L.X) > N * Cell * .5 || FMath::Abs(L.Y) > N * Cell * .5) continue;
		const float Z = HeightAt(P); if (Z > 1 && P.Z <= Z) { Hit = FVector(P.X, P.Y, Z); return true; }
	}
	return false;
}

FVector AWCPile::FindDigSpot(const wc::Rules& R, FRandomStream& Rng, int32 Want, const FVector& Around, float MinR, float MaxR) const
{
	FVector Best = FVector::ZeroVector; float BestScore = -1;                  // zero: nothing in reach
	for (int32 k = 0; k < 600 && (k < 120 || BestScore < 0); ++k)
	{
		const FVector P = GetActorLocation() + FVector(Rng.FRandRange(-Radius, Radius), Rng.FRandRange(-Radius, Radius), 0);
		const float Z = HeightAt(P); if (Z < 2 || !CanDig(P, R)) continue;
		const float Off = float(FVector::Dist2D(P, Around)); if (Off < MinR || Off > MaxR) continue;
		const float S = Z / Height + (LayerAt(P) == Want ? 2.f : 0.f) + Rng.FRand() * .5f;
		if (S > BestScore) { BestScore = S; Best = FVector(P.X, P.Y, Z); }
	}
	return Best;
}
