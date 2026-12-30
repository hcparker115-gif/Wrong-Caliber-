#include "City/CityField.h"
#include "Game/WCAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

//                                       5.56  9mm   slug  7.62  .50   40mm  rail    junk
const float AWCField::Mixes[2][3][wc::kRounds] = {{{.37f, .35f, .18f, 0, 0, 0, 0, .10f}, {.13f, .11f, .09f, .55f, .05f, 0, 0, .07f}, {.09f, .03f, .04f, .30f, .32f, .15f, .002f, .068f}},
	{{.29f, .27f, .15f, .17f, .03f, 0, 0, .09f}, {.09f, .07f, .06f, .45f, .23f, .03f, 0, .07f}, {.05f, .02f, .03f, .21f, .35f, .27f, .01f, .06f}}};
static constexpr float GDeeps[2][2] = {{110, 320}, {75, 230}};              // where the second and third layers begin, below the original surface

FVector2D CityTurn(const FVector2D& V, float Deg) { float S, C; FMath::SinCos(&S, &C, FMath::DegreesToRadians(Deg)); return FVector2D(V.X * C - V.Y * S, V.X * S + V.Y * C); }
bool CityOverlap(const FCityBlock& A, const FCityBlock& B)
{
	const FVector2D D = B.C - A.C, Ax[4] = {CityTurn(FVector2D(1, 0), A.Yaw), CityTurn(FVector2D(0, 1), A.Yaw), CityTurn(FVector2D(1, 0), B.Yaw), CityTurn(FVector2D(0, 1), B.Yaw)};
	for (const FVector2D& N : Ax)
	{
		const double Ra = A.Half.X * FMath::Abs(N | Ax[0]) + A.Half.Y * FMath::Abs(N | Ax[1]), Rb = B.Half.X * FMath::Abs(N | Ax[2]) + B.Half.Y * FMath::Abs(N | Ax[3]);
		if (FMath::Abs(D | N) > Ra + Rb) return false;
	}
	return true;
}

AWCField::AWCField() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }

void AWCField::Fill(TFunctionRef<float(float, float)> Shape)
{
	H.SetNumZeroed(NX * NY); for (int32 y = 0; y < NY; ++y) for (int32 x = 0; x < NX; ++x) { const FVector2D P = Mid(x, y); H[y * NX + x] = FMath::Max(0.f, Shape(P.X, P.Y)); }
	Top = H; Dirty.Init(0, CX * CY); if (Sheets.Num()) { for (int32 c = 0; c < CX * CY; ++c) Redraw(c); return; } FRandomStream R(41); Clumps.SetNum(CX * CY);
	for (int32 c = 0; c < CX * CY; ++c)
	{
		auto* M = NewObject<UProceduralMeshComponent>(this); M->SetupAttachment(RootComponent); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->RegisterComponent(); AddInstanceComponent(M); Sheets.Add(M);
		const FVector2D O(X0 + (c % CX) * Chunk * Cell, Y0 + (c / CX) * Chunk * Cell); constexpr float Gap = 82;
		for (float y = Gap / 2; y < Chunk * Cell; y += Gap) for (float x = Gap / 2; x < Chunk * Cell; x += Gap) Clumps[c].Add({FVector2f(float(O.X + x) + R.FRandRange(-34.f, 34.f), float(O.Y + y) + R.FRandRange(-34.f, 34.f)), float(R.FRandRange(0.f, 360.f)), float(R.FRandRange(1.05f, 1.5f))});
		TArray<FTransform> No; No.Init(FTransform(FQuat::Identity, FVector(O.X, O.Y, -300), FVector::ZeroVector), Clumps[c].Num());
		for (int32 L = 0; L < 3; ++L) { auto* I = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString::Printf(TEXT("Pile_L%d"), L)), false, true); I->SetHasPerInstancePrevTransforms(false); I->SetCullDistances(15000, 18000); I->bDisableCollision = true; I->AddInstances(No, false, true, false); Sets.Add(I); }
		Redraw(c);
	}
}

float AWCField::HeightAt(double X, double Y) const
{
	const float fx = float((X - X0) / Cell) - .5f, fy = float((Y - Y0) / Cell) - .5f; const int32 x = FMath::FloorToInt32(fx), y = FMath::FloorToInt32(fy); const float a = fx - x, b = fy - y;
	return FMath::Lerp(FMath::Lerp(Raw(x, y), Raw(x + 1, y), a), FMath::Lerp(Raw(x, y + 1), Raw(x + 1, y + 1), a), b);
}
float AWCField::DriveAt(double X, double Y) const { return FMath::Max(0.f, HeightAt(X, Y) * .94f - 5); }
int64 AWCField::Total() const { double S = 0; for (float h : H) S += h; return int64(S); }
void AWCField::Touch(int32 x, int32 y) { for (int32 b = 0; b < 2; ++b) for (int32 a = 0; a < 2; ++a) { const int32 cx = (x - a) / Chunk, cy = (y - b) / Chunk; if (x >= a && y >= b) Dirty[cy * CX + cx] = 1; } }
int32 AWCField::LayerOf(int32 i) const { const float d = Top[i] - H[i]; return d > GDeeps[Town][1] - 6 ? 2 : d > GDeeps[Town][0] - 6 ? 1 : 0; }

double AWCField::Take(int32 x, int32 y, float Most, FCityLot* Out)
{
	if (!In(x, y)) return 0; const int32 i = y * NX + x; float Left = FMath::Min(Most, H[i]); const double Got = Left; if (Left <= 0) return 0;
	while (Left > .001f)
	{
		const float d = Top[i] - H[i]; const int32 L = d >= GDeeps[Town][1] ? 2 : d >= GDeeps[Town][0] ? 1 : 0; const float n = L == 2 ? Left : FMath::Min(Left, FMath::Max(.01f, GDeeps[Town][L] - d));
		if (Out) for (int32 r = 0; r < wc::kRounds; ++r) (*Out)[r] += n * Mix(L)[r];
		H[i] = FMath::Max(0.f, H[i] - n); Left -= n;
	}
	if (Out) Taken += Got; Touch(x, y); return Got;
}
void AWCField::Pour(int32 x, int32 y, float Much) { if (!In(x, y) || Much <= 0) return; const int32 i = y * NX + x; H[i] += Much; Top[i] = FMath::Max(Top[i], H[i]); Touch(x, y); }
void AWCField::Settle(int32 x0, int32 y0, int32 x1, int32 y1)
{
	constexpr float Steep = 115; x0 = FMath::Max(0, x0); y0 = FMath::Max(0, y0); x1 = FMath::Min(NX - 2, x1); y1 = FMath::Min(NY - 2, y1);
	for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) for (int32 k = 0; k < 2; ++k)
	{
		const int32 a = y * NX + x, b = k ? a + NX : a + 1; const float d = H[a] - H[b]; if (FMath::Abs(d) <= Steep) continue; const int32 Hi = d > 0 ? a : b, Lo = d > 0 ? b : a;
		const float m = (FMath::Abs(d) - Steep) * .3f; H[Hi] -= m; H[Lo] += m; Top[Lo] = FMath::Max(Top[Lo], H[Lo]); Touch(x, y); Touch(k ? x : x + 1, k ? y + 1 : y);
	}
}

bool AWCField::Trace(const FVector& From, const FVector& Dir, float Range, FVector& Hit) const
{
	for (float t = 30; t < Range; t += FMath::Clamp(t * .02f, 15.f, 80.f)) { const FVector P = From + Dir * t; const float Z = HeightAt(P.X, P.Y); if (P.Z <= Z) { Hit = FVector(P.X, P.Y, Z); return true; } }
	return false;
}

void AWCField::Advance(float Dt, const FVector& Eye)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCField_Advance);
	if ((Since += Dt) < .07f) return; Since = 0;
	// Nearest first, a few at a time.
	for (int32 n = 0; n < 3; ++n)
	{
		int32 Best = -1; double Bd = 1e18; for (int32 c = 0; c < Dirty.Num(); ++c) if (Dirty[c]) { const double d = FMath::Square(X0 + (c % CX + .5) * Chunk * Cell - Eye.X) + FMath::Square(Y0 + (c / CX + .5) * Chunk * Cell - Eye.Y) - Dirty[c] * 2e6; if (d < Bd) { Bd = d; Best = c; } }
		if (Best < 0) return; Redraw(Best);
	}
	for (uint8& d : Dirty) if (d && d < 250) ++d;                        // the ones left waiting move up the queue
}

void AWCField::Redraw(int32 c)
{
	Dirty[c] = 0; constexpr int32 V1 = Chunk + 1; const int32 bx = (c % CX) * Chunk, by = (c / CX) * Chunk;
	TArray<FVector> V, N; TArray<FVector2D> UV; TArray<FLinearColor> C; TArray<FProcMeshTangent> T; V.Reserve(V1 * V1); N.Reserve(V1 * V1); UV.Reserve(V1 * V1); C.Reserve(V1 * V1); T.Reserve(V1 * V1);
	for (int32 y = by; y < by + V1; ++y) for (int32 x = bx; x < bx + V1; ++x)
	{
		const FVector2D P = Mid(x, y); const float h = Raw(x, y); const FVector G = FVector(Raw(x - 1, y) - Raw(x + 1, y), Raw(x, y - 1) - Raw(x, y + 1), Cell * 2).GetSafeNormal(); const int32 L = LayerOf(FMath::Min(y, NY - 1) * NX + FMath::Min(x, NX - 1));
		V.Add(FVector(P.X, P.Y, h < 3 ? h - 9 : h)); N.Add(G); UV.Add(P / 200); T.Add(FProcMeshTangent(FVector(G.Z, 0, -G.X).GetSafeNormal(), false)); C.Add(FLinearColor(L == 1, L == 2, FMath::Clamp(h / 20, 0.f, 1.f)));
	}
	auto* S = Sheets[c].Get();
	if (!S->GetNumSections()) { TArray<int32> I; for (int32 y = 0; y < Chunk; ++y) for (int32 x = 0; x < Chunk; ++x) { const int32 a = y * V1 + x; I.Append({a, a + V1, a + 1, a + 1, a + V1, a + V1 + 1}); } S->CreateMeshSection_LinearColor(0, V, I, N, UV, C, T, false); if (auto* M = WCA::Mat(TEXT("M_Pile"))) S->SetMaterial(0, M); }
	else S->UpdateMeshSection_LinearColor(0, V, N, UV, C, T);
	bool bCh[3] = {}; const FTransform No(FQuat::Identity, FVector(X0 + bx * Cell, Y0 + by * Cell, -300), FVector::ZeroVector);
	for (int32 k = 0; k < Clumps[c].Num(); ++k)
	{
		FClump& K = Clumps[c][k]; const float Z = HeightAt(K.At.X, K.At.Y); const int32 x = FMath::Clamp(IX(K.At.X), 0, NX - 1), y = FMath::Clamp(IY(K.At.Y), 0, NY - 1); const int8 L = Z < 5 ? int8(3) : int8(LayerOf(y * NX + x));
		if (L == K.Shown && FMath::Abs(Z - K.Z) < 1.5f) continue;
		if (K.Shown >= 0 && K.Shown < 3 && K.Shown != L) { Sets[c * 3 + K.Shown]->UpdateInstanceTransform(k, No, true, false, true); bCh[K.Shown] = true; }
		if (L < 3) { const FVector G = FVector(Raw(x - 1, y) - Raw(x + 1, y), Raw(x, y - 1) - Raw(x, y + 1), Cell * 2).GetSafeNormal(); Sets[c * 3 + L]->UpdateInstanceTransform(k, FTransform(FQuat::FindBetweenNormals(FVector::UpVector, G) * FQuat(FVector::UpVector, FMath::DegreesToRadians(K.Yaw)), FVector(K.At.X, K.At.Y, Z - 9), FVector(K.Size, K.Size, K.Size * FMath::Clamp(Z / 40, .3f, 1.f))), true, false, true); bCh[L] = true; }
		K.Shown = L; K.Z = Z;
	}
	for (int32 L = 0; L < 3; ++L) if (bCh[L]) Sets[c * 3 + L]->MarkRenderStateDirty();
}
