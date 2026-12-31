#include "City/CityField.h"
#include "City/CityPlaces.h"
#include "City/CityLand.h"
#include "Game/WCAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Async/Async.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

//                                       5.56  9mm   slug  7.62  .50   40mm  rail    junk
const float AWCField::Mixes[4][3][wc::kRounds] = {{{.37f, .35f, .18f, 0, 0, 0, 0, .10f}, {.13f, .11f, .09f, .55f, .05f, 0, 0, .07f}, {.09f, .03f, .04f, .30f, .32f, .15f, .002f, .068f}},
	{{.29f, .27f, .15f, .17f, .03f, 0, 0, .09f}, {.09f, .07f, .06f, .45f, .23f, .03f, 0, .07f}, {.05f, .02f, .03f, .21f, .35f, .27f, .01f, .06f}},
	{{.19f, .16f, .12f, .28f, .12f, .03f, 0, .10f}, {.06f, .04f, .05f, .34f, .34f, .10f, .004f, .066f}, {.03f, .01f, .03f, .15f, .36f, .33f, .03f, .06f}},
	{{.11f, .08f, .09f, .29f, .22f, .09f, .01f, .11f}, {.04f, .02f, .04f, .23f, .38f, .19f, .03f, .07f}, {.02f, .01f, .02f, .11f, .33f, .36f, .09f, .06f}}};
static constexpr float GDeeps[4][2] = {{110, 320}, {75, 230}, {65, 200}, {55, 170}};              // where the second and third layers begin, below the original surface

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

// ---------------------------------------------------------------- tiles
void AWCField::EndPlay(const EEndPlayReason::Type Why) { Stop(); Forget(); Super::EndPlay(Why); }
void AWCField::Stop() { if (FarJob.IsValid()) FarJob.Wait(); FarJob.Reset(); if (Ahead.IsValid()) { if (auto A = Ahead.Get()) for (auto* G : A->G) delete G; Ahead.Reset(); } }
void AWCField::Forget() { for (int32 t : Live) { delete Tiles[t]; Tiles[t] = nullptr; } Live.Reset(); Dug = 0; Net = 0; }
AWCField::FTile& AWCField::Work(int32 t) const { Tiles[t] = Grow(t, Wild); Live.Add(t); return *Tiles[t]; }
void AWCField::LookAhead()
{
	// The ground somebody is about to reach is worked out on a spare core, nearest first.
	if (Ahead.IsValid()) { if (!Ahead.IsReady()) return; auto A = Ahead.Get(); Ahead.Reset(); for (int32 i = 0; i < A->T.Num(); ++i) if (Tiles[A->T[i]]) delete A->G[i]; else { Tiles[A->T[i]] = A->G[i]; Live.Add(A->T[i]); } }
	constexpr int32 R = 10; TArray<TPair<int32, int32>> L; auto Round = [&](const FVector2D& P) { const int32 cx = FMath::FloorToInt32((P.X - X0) / (Chunk * Cell)), cy = FMath::FloorToInt32((P.Y - Y0) / (Chunk * Cell)); for (int32 b = -R; b <= R; ++b) for (int32 a = -R; a <= R; ++a) if (const int32 x = cx + a, y = cy + b; x >= 0 && y >= 0 && x < CX && y < CY && !Tiles[y * CX + x]) L.Add({a * a + b * b, y * CX + x}); };
	for (auto& A : Anchors) Round(A); if (Mid0.X >= 0) Round(FVector2D(X0 + (Mid0.X + .5) * Chunk * Cell, Y0 + (Mid0.Y + .5) * Chunk * Cell)); if (!L.Num()) return; L.Sort([](auto& a, auto& b) { return a.Key < b.Key; }); TArray<int32> T; for (auto& Q : L) { T.AddUnique(Q.Value); if (T.Num() >= 24) break; }
	Ahead = Async(EAsyncExecution::ThreadPool, [T, Sh = Wild]() -> TSharedPtr<FAhead> { auto A = MakeShared<FAhead>(); A->T = T; for (int32 t : T) A->G.Add(Grow(t, Sh)); return A; });
}
AWCField::FTile* AWCField::Grow(int32 t, FShape Sh)
{
	auto* T = new FTile; const int32 bx = t % CX * Chunk, by = t / CX * Chunk; for (int32 y = 0; y < Chunk; ++y) for (int32 x = 0; x < Chunk; ++x) { const FVector2D P = Mid(bx + x, by + y); T->H[y * Chunk + x] = T->Top[y * Chunk + x] = FMath::Max(0.f, Sh(P.X, P.Y)); }
	return T;
}
AWCField::FTile& AWCField::Mine(int32 x, int32 y) { FTile& T = Need(y / Chunk * CX + x / Chunk); if (!T.bDug) { T.bDug = true; ++Dug; } return T; }
void AWCField::Sweep()
{
	// Untouched ground that nobody is near can be worked out again another time.
	constexpr double Far = 40000; for (int32 i = Live.Num() - 1; i >= 0; --i)
	{
		const int32 t = Live[i]; if (Tiles[t]->bDug) continue; const FVector2D P(X0 + (t % CX + .5) * Chunk * Cell, Y0 + (t / CX + .5) * Chunk * Cell); bool bStay = FMath::Abs(t % CX - Mid0.X) <= View && FMath::Abs(t / CX - Mid0.Y) <= View;
		for (auto& A : Anchors) bStay |= FMath::Abs(P.X - A.X) < Far && FMath::Abs(P.Y - A.Y) < Far; if (bStay) continue; delete Tiles[t]; Tiles[t] = nullptr; Live.RemoveAtSwap(i, EAllowShrinking::No);
	}
}

void AWCField::Fill(FShape InShape, const FVector2D& Eye)
{
	Stop(); Wild = InShape; if (Tiles.IsEmpty()) Tiles.SetNumZeroed(CX * CY); Forget(); Mid0 = FarAt = FIntPoint(-1, -1);
	if (Sheets.IsEmpty())
	{
		FRandomStream R(41); Clumps.SetNum(View * View); Slots.SetNum(View * View);
		for (int32 c = 0; c < View * View; ++c)
		{
			auto* M = NewObject<UProceduralMeshComponent>(this); M->SetupAttachment(RootComponent); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->RegisterComponent(); AddInstanceComponent(M); Sheets.Add(M); constexpr float Gap = 82, Wd = Chunk * float(Cell);
			for (float y = Gap / 2; y < Wd; y += Gap) for (float x = Gap / 2; x < Wd; x += Gap) Clumps[c].Add({FVector2f(x + R.FRandRange(-34.f, 34.f), y + R.FRandRange(-34.f, 34.f)), float(R.FRandRange(0.f, 360.f)), float(R.FRandRange(1.05f, 1.5f))});
			for (int32 L = 0; L < 3; ++L) { auto* I = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString::Printf(TEXT("Pile_L%d"), L)), false, true); I->SetHasPerInstancePrevTransforms(false); I->SetCullDistances(15000, 18000); I->bDisableCollision = true; Sets.Add(I); }
		}
		FarSheet = NewObject<UProceduralMeshComponent>(this); FarSheet->SetupAttachment(RootComponent); FarSheet->SetCollisionEnabled(ECollisionEnabled::NoCollision); FarSheet->SetCastShadow(false); FarSheet->RegisterComponent(); AddInstanceComponent(FarSheet);
		Floor = WCA::AddBox(this, RootComponent, FVector(0, 0, -12), FRotator::ZeroRotator, FVector(View * Chunk * Cell + 400, View * Chunk * Cell + 400, 10), TEXT("M_Ground_Yard"), true, false);
	}
	for (auto& S : Slots) S = FSlot(); Rest(FVector(Eye, 0));
}

void AWCField::Centre(const FVector2D& Eye)
{
	// Some slack, so that standing on a line does not shake the horizon.
	const double fx = (Eye.X - X0) / (Chunk * Cell), fy = (Eye.Y - Y0) / (Chunk * Cell); if (Mid0.X >= 0 && FMath::Abs(fx - Mid0.X - .5) < .8 && FMath::Abs(fy - Mid0.Y - .5) < .8) return;
	const FIntPoint N(FMath::Clamp(FMath::FloorToInt32(fx), View / 2, CX - 1 - View / 2), FMath::Clamp(FMath::FloorToInt32(fy), View / 2, CY - 1 - View / 2)); if (N == Mid0) return; Mid0 = N;
	for (int32 b = -View / 2; b <= View / 2; ++b) for (int32 a = -View / 2; a <= View / 2; ++a) { const int32 tx = N.X + a, ty = N.Y + b; FSlot& S = Slots[SlotOf(tx, ty)]; if (const int32 t = ty * CX + tx; S.Tile != t) { S.Tile = t; S.Dirty = 100; } }
	Floor->SetWorldLocation(FVector(X0 + (N.X + .5) * Chunk * Cell, Y0 + (N.Y + .5) * Chunk * Cell, -12));
}
void AWCField::Rest(const FVector& Eye) { Centre(FVector2D(Eye)); for (int32 s = 0; s < Slots.Num(); ++s) if (Slots[s].Dirty) Redraw(s); Horizon(true); }

void AWCField::Horizon(bool bWait)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCField_Horizon); auto Swap = [&]()
	{
		TSharedPtr<FFar> F = FarJob.Get(); FarJob.Reset(); if (!F) return; FarSheet->SetWorldLocation(FVector(F->O, 0)); TArray<FProcMeshTangent> T; T.Init(FProcMeshTangent(1, 0, 0), F->V.Num()); FarAt = F->At;
		if (!FarSheet->GetNumSections()) { FarSheet->CreateMeshSection_LinearColor(0, F->V, F->I, F->N, F->UV, F->C, T, false); if (auto* X = WCA::Mat(TEXT("M_Pile"))) FarSheet->SetMaterial(0, X); } else FarSheet->UpdateMeshSection_LinearColor(0, F->V, F->N, F->UV, F->C, T);
	};
	if (FarJob.IsValid()) { if (!bWait && !FarJob.IsReady()) return; Swap(); } if (FarAt == Mid0) return;
	// What has been dug and is still in sight has to be told to the other thread, a tile at a time.
	using FCut = TMap<int32, TSharedPtr<TArray<float>, ESPMode::ThreadSafe>>; const FIntPoint At = Mid0; FCut Cut; for (int32 t : Live) if (Tiles[t]->bDug && FMath::Abs(t % CX - At.X) < 40 && FMath::Abs(t / CX - At.Y) < 40) { auto L = MakeShared<TArray<float>, ESPMode::ThreadSafe>(); L->Append(Tiles[t]->H, Chunk * Chunk); Cut.Add(t, L); }
	const FShape Sh = Wild; const bool bFirst = !FarSheet->GetNumSections();
	FarJob = Async(EAsyncExecution::ThreadPool, [At, Cut = MoveTemp(Cut), Sh, bFirst]() -> TSharedPtr<FFar>
	{
		auto F = MakeShared<FFar>(); F->At = At; F->O = FVector2D(X0 + (At.X + .5) * Chunk * Cell, Y0 + (At.Y + .5) * Chunk * Cell); constexpr double Half = View * Chunk * Cell / 2, In = Half - 150;
		// Lines at the rim of the tiles, then every five metres, then further and further apart until there is no more country.
		TArray<double> X; X.Add(In); X.Add(Half + 50); double d = Half + 50, g = 500; while (d < 1700000) { d += g; X.Add(d); if (d > Half + 22000) g *= 1.16; } const int32 M = X.Num(); constexpr int32 Gut = 24; const int32 W = M * 2 + Gut; auto Line = [&](int32 i) { return i < M ? -X[M - 1 - i] : i >= M + Gut ? X[i - M - Gut] : -In + 2 * In * (i - M + 1) / (Gut + 1); };
		TArray<float> H; H.SetNumUninitialized(W * W); auto Real = [&](double x, double y)
		{
			const double wx = FMath::Clamp(F->O.X + x, X0 + 1, X0 + NX * Cell - 1), wy = FMath::Clamp(F->O.Y + y, Y0 + 1, Y0 + NY * Cell - 1); const int32 ix = IX(wx), iy = IY(wy);
			if (const auto* C = Cut.Find(iy / Chunk * CX + ix / Chunk)) return (**C)[iy % Chunk * Chunk + ix % Chunk]; return Sh(wx, wy);
		};
		for (int32 j = 0; j < W; ++j) for (int32 i = 0; i < W; ++i) { const double x = Line(i), y = Line(j), Mx = FMath::Max(FMath::Abs(x), FMath::Abs(y)); H[j * W + i] = Mx < In - 1 ? -30.f : Mx < Half ? FMath::Max(-30.f, Real(x, y) - 25) : Real(x, y); }
		F->V.Reserve(W * W); F->N.Reserve(W * W); F->UV.Reserve(W * W); const FVector2D Off(FMath::Fmod(F->O.X, 200.) / 200, FMath::Fmod(F->O.Y, 200.) / 200);
		for (int32 j = 0; j < W; ++j) for (int32 i = 0; i < W; ++i)
		{
			const int32 a = FMath::Max(0, i - 1), b = FMath::Min(W - 1, i + 1), c = FMath::Max(0, j - 1), e = FMath::Min(W - 1, j + 1); const double x = Line(i), y = Line(j); const float h = H[j * W + i]; F->V.Add(FVector(x, y, h)); F->UV.Add(FVector2D(x, y) / 200 + Off); F->C.Add(FLinearColor(0, 0, FMath::Clamp(h / 20, 0.f, 1.f)));
			F->N.Add(FVector(-(H[j * W + b] - H[j * W + a]) / (Line(b) - Line(a)), -(H[e * W + i] - H[c * W + i]) / (Line(e) - Line(c)), 1).GetSafeNormal());
		}
		if (bFirst) for (int32 j = 0; j + 1 < W; ++j) for (int32 i = 0; i + 1 < W; ++i) { const double cx = (Line(i) + Line(i + 1)) / 2, cy = (Line(j) + Line(j + 1)) / 2; if (FMath::Abs(cx) < In && FMath::Abs(cy) < In) continue; const int32 a = j * W + i; F->I.Append({a, a + W, a + 1, a + 1, a + W, a + W + 1}); }
		return F;
	});
	if (bWait) Swap();
}

float AWCField::HeightAt(double X, double Y) const
{
	const double fx = (X - X0) / Cell - .5, fy = (Y - Y0) / Cell - .5; const int32 x = FMath::FloorToInt32(fx), y = FMath::FloorToInt32(fy); const float a = float(fx - x), b = float(fy - y);
	return FMath::Lerp(FMath::Lerp(Raw(x, y), Raw(x + 1, y), a), FMath::Lerp(Raw(x, y + 1), Raw(x + 1, y + 1), a), b);
}
float AWCField::DriveAt(double X, double Y) const { return FMath::Max(0.f, HeightAt(X, Y) * .94f - 5); }
void AWCField::Touch(int32 x, int32 y)
{
	// The next tile draws our first row as its last, and its slopes look one further.
	const int32 tx = x / Chunk, ty = y / Chunk; for (int32 b = -1; b <= 1; ++b) for (int32 a = -1; a <= 1; ++a)
	{
		if ((a < 0 && x % Chunk > 1) || (b < 0 && y % Chunk > 1) || (a > 0 && x % Chunk < Chunk - 1) || (b > 0 && y % Chunk < Chunk - 1)) continue; const int32 cx = tx + a, cy = ty + b; if (FMath::Abs(cx - Mid0.X) > View / 2 || FMath::Abs(cy - Mid0.Y) > View / 2) continue; uint8& D = Slots[SlotOf(cx, cy)].Dirty; D = FMath::Max<uint8>(D, 1);
	}
}
int32 AWCField::Rich(const FVector2D& P) { return CityLand::Boulevard(P) ? 1 : CityLand::Ring(P); }
int32 AWCField::LayerOf(int32 x, int32 y) const { x = FMath::Clamp(x, 0, NX - 1); y = FMath::Clamp(y, 0, NY - 1); const FTile& T = Need(y / Chunk * CX + x / Chunk); const int32 i = y % Chunk * Chunk + x % Chunk; const float d = T.Top[i] - T.H[i]; const int32 q = Rich(Mid(x, y)); return d > GDeeps[q][1] - 6 ? 2 : d > GDeeps[q][0] - 6 ? 1 : 0; }

double AWCField::Take(int32 x, int32 y, float Most, FCityLot* Out)
{
	if (!In(x, y) || Most <= 0 || Raw(x, y) <= 0) return 0; FTile& T = Mine(x, y); const int32 i = y % Chunk * Chunk + x % Chunk; float& h = T.H[i]; const float Top = T.Top[i]; const int32 Rn = Rich(Mid(x, y)); float Left = FMath::Min(Most, h); const double Got = Left;
	while (Left > .001f)
	{
		const float d = Top - h; const int32 L = d >= GDeeps[Rn][1] ? 2 : d >= GDeeps[Rn][0] ? 1 : 0; const float n = L == 2 ? Left : FMath::Min(Left, FMath::Max(.01f, GDeeps[Rn][L] - d));
		if (Out) for (int32 r = 0; r < wc::kRounds; ++r) (*Out)[r] += n * Mix(L, Rn)[r];
		h = FMath::Max(0.f, h - n); Left -= n;
	}
	if (Out) Taken += Got; Net -= Got; Touch(x, y); return Got;
}
void AWCField::Pour(int32 x, int32 y, float Much) { if (!In(x, y) || Much <= 0) return; FTile& T = Mine(x, y); const int32 i = y % Chunk * Chunk + x % Chunk; T.H[i] += Much; T.Top[i] = FMath::Max(T.Top[i], T.H[i]); Net += Much; Touch(x, y); }
void AWCField::Settle(int32 x0, int32 y0, int32 x1, int32 y1)
{
	constexpr float Steep = 115; x0 = FMath::Max(0, x0); y0 = FMath::Max(0, y0); x1 = FMath::Min(NX - 2, x1); y1 = FMath::Min(NY - 2, y1);
	for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) for (int32 k = 0; k < 2; ++k)
	{
		const int32 bx = k ? x : x + 1, by = k ? y + 1 : y; const float d = Raw(x, y) - Raw(bx, by); if (FMath::Abs(d) <= Steep) continue; const int32 hx = d > 0 ? x : bx, hy = d > 0 ? y : by, lx = d > 0 ? bx : x, ly = d > 0 ? by : y;
		const float m = (FMath::Abs(d) - Steep) * .3f; Mine(hx, hy).H[hy % Chunk * Chunk + hx % Chunk] -= m; FTile& Lo = Mine(lx, ly); const int32 l = ly % Chunk * Chunk + lx % Chunk; Lo.H[l] += m; Lo.Top[l] = FMath::Max(Lo.Top[l], Lo.H[l]); Touch(x, y); Touch(bx, by);
	}
}

bool AWCField::Trace(const FVector& From, const FVector& Dir, float Most, FVector& Hit) const
{
	const float Range = CityPlaces::Ray(From, Dir, Most); 	for (float t = 30; t < Range; t += FMath::Clamp(t * .02f, 15.f, 80.f)) { const FVector P = From + Dir * t; const float Z = HeightAt(P.X, P.Y); if (P.Z <= Z) { Hit = FVector(P.X, P.Y, Z); return true; } }
	if (Range < Most) { Hit = From + Dir * Range; return true; } return false;
}

void AWCField::Advance(float Dt, const FVector& Eye)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCField_Advance);
	Centre(FVector2D(Eye)); if ((SweepIn -= Dt) < 0) { SweepIn = 5; Sweep(); } LookAhead();
	// Nearest first, for as long as there is time. Ground that was only dug waits for its turn, a fresh tile does not.
	Since += Dt; const double T0 = FPlatformTime::Seconds(); const bool bTurn = Since >= .07f; if (bTurn) Since = 0; int32 Done = 0;
	while (FPlatformTime::Seconds() - T0 < .0015)
	{
		int32 Best = -1; double Bd = 1e18; for (int32 s = 0; s < Slots.Num(); ++s) if (const FSlot& S = Slots[s]; (S.Dirty >= 100 && Tiles[S.Tile]) || (S.Dirty && S.Dirty < 100 && bTurn && Done < 3)) { const double d = FMath::Square(X0 + (S.Tile % CX + .5) * Chunk * Cell - Eye.X) + FMath::Square(Y0 + (S.Tile / CX + .5) * Chunk * Cell - Eye.Y) - S.Dirty * 2e6; if (d < Bd) { Bd = d; Best = s; } }
		if (Best < 0) break; Done += Slots[Best].Dirty < 100; Redraw(Best);
	}
	if (bTurn) for (auto& S : Slots) if (S.Dirty && S.Dirty < 99) ++S.Dirty;                // the ones left waiting move up the queue
	Horizon(false); Slow = FMath::Max(Slow * .995f, float((FPlatformTime::Seconds() - T0) * 1000));
}

void AWCField::Redraw(int32 s)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCField_Tile);
	const bool bNew = Slots[s].Dirty >= 100; Slots[s].Dirty = 0; constexpr int32 V1 = Chunk + 1, W = V1 + 2; const int32 t = Slots[s].Tile, bx = t % CX * Chunk, by = t / CX * Chunk; const FVector2D O(X0 + bx * Cell, Y0 + by * Cell), Off(FMath::Fmod(O.X, 200.) / 200, FMath::Fmod(O.Y, 200.) / 200);
	static TArray<float> Hs; Hs.SetNumUninitialized(W * W); for (int32 y = 0; y < W; ++y) for (int32 x = 0; x < W; ++x) Hs[y * W + x] = Raw(bx + x - 1, by + y - 1);
	auto H = [&](int32 x, int32 y) { return Hs[(y + 1) * W + x + 1]; }; auto Up = [&](int32 x, int32 y) { return FVector(H(x - 1, y) - H(x + 1, y), H(x, y - 1) - H(x, y + 1), Cell * 2).GetSafeNormal(); };
	static TArray<FVector> V, N; static TArray<FVector2D> UV; static TArray<FLinearColor> C; static TArray<FProcMeshTangent> T; V.Reset(V1 * V1); N.Reset(V1 * V1); UV.Reset(V1 * V1); C.Reset(V1 * V1); T.Reset(V1 * V1);
	for (int32 y = 0; y < V1; ++y) for (int32 x = 0; x < V1; ++x)
	{
		const FVector2D P((x + .5) * Cell, (y + .5) * Cell); const float h = H(x, y); const FVector G = Up(x, y); const int32 L = LayerOf(bx + x, by + y);
		V.Add(FVector(P.X, P.Y, h < 3 ? h - 9 : h)); N.Add(G); UV.Add(P / 200 + Off); T.Add(FProcMeshTangent(FVector(G.Z, 0, -G.X).GetSafeNormal(), false)); C.Add(FLinearColor(L == 1, L == 2, FMath::Clamp(h / 20, 0.f, 1.f)));
	}
	auto* S = Sheets[s].Get(); if (bNew) S->SetWorldLocation(FVector(O, 0));
	if (!S->GetNumSections()) { TArray<int32> I; for (int32 y = 0; y < Chunk; ++y) for (int32 x = 0; x < Chunk; ++x) { const int32 a = y * V1 + x; I.Append({a, a + V1, a + 1, a + 1, a + V1, a + V1 + 1}); } S->CreateMeshSection_LinearColor(0, V, I, N, UV, C, T, false); if (auto* M = WCA::Mat(TEXT("M_Pile"))) S->SetMaterial(0, M); }
	else S->UpdateMeshSection_LinearColor(0, V, N, UV, C, T);
	bool bCh[3] = {bNew, bNew, bNew}; auto& Cl = Clumps[s];
	for (auto& K : Cl)
	{
		const double fx = K.At.X / Cell - .5, fy = K.At.Y / Cell - .5; const int32 x = FMath::Clamp(FMath::FloorToInt32(fx), -1, Chunk - 1), y = FMath::Clamp(FMath::FloorToInt32(fy), -1, Chunk - 1); const float a = float(fx - x), b = float(fy - y), Z = FMath::Lerp(FMath::Lerp(H(x, y), H(x + 1, y), a), FMath::Lerp(H(x, y + 1), H(x + 1, y + 1), a), b);
		const int8 L = Z < 5 ? int8(3) : int8(LayerOf(bx + FMath::Clamp(int32(K.At.X / Cell), 0, Chunk - 1), by + FMath::Clamp(int32(K.At.Y / Cell), 0, Chunk - 1))); if (!bNew && L == K.Shown && FMath::Abs(Z - K.Z) < 1.5f) continue;
		if (K.Shown >= 0 && K.Shown < 3) bCh[K.Shown] = true; if (L < 3) bCh[L] = true; K.Shown = L; K.Z = Z;
	}
	static TArray<FTransform> Xf; for (int32 L = 0; L < 3; ++L) if (bCh[L])
	{
		auto* I = Sets[s * 3 + L].Get(); bool bAny = false; for (auto& K : Cl) bAny |= K.Shown == L; if (!bAny) { if (I->GetInstanceCount()) I->ClearInstances(); continue; } I->SetWorldLocation(FVector(O, 0)); Xf.Reset(Cl.Num());
		for (auto& K : Cl)
		{
			if (K.Shown != L) { Xf.Add(FTransform(FQuat::Identity, FVector(K.At.X, K.At.Y, -300), FVector::ZeroVector)); continue; } const int32 x = FMath::Clamp(int32(K.At.X / Cell), 0, Chunk - 1), y = FMath::Clamp(int32(K.At.Y / Cell), 0, Chunk - 1);
			Xf.Add(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Up(x, y)) * FQuat(FVector::UpVector, FMath::DegreesToRadians(K.Yaw)), FVector(K.At.X, K.At.Y, K.Z - 9), FVector(K.Size, K.Size, K.Size * FMath::Clamp(K.Z / 40, .3f, 1.f))));
		}
		if (I->GetInstanceCount() != Xf.Num()) { I->ClearInstances(); I->AddInstances(Xf, false, false, false); } else I->BatchUpdateInstancesTransforms(0, Xf, false, true, true);
	}
}
