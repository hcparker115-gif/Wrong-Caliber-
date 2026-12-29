#include "Game/WCHorde.h"
#include "Game/WCAssets.h"
#include "WrongCaliber.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

namespace
{
	constexpr float Cell = 62;                     // roughly one body
	constexpr int32 GX = 170, GY = 80;             // covers the field in front of the wall
	FORCEINLINE int32 CellOf(float X, float Y)
	{
		const int32 cx = FMath::Clamp(int32(X / Cell), 0, GX - 1), cy = FMath::Clamp(int32((Y + GY * Cell * .5f) / Cell), 0, GY - 1);
		return cy * GX + cx;
	}
	constexpr float FallSeconds = 1.85f, BodyStays = 7.f;
	constexpr float LodSwap = 2600, FarCull = 40000;
}

AWCHorde::AWCHorde()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void AWCHorde::BeginPlay()
{
	Super::BeginPlay();
	Rng.Initialize(9417);
	for (auto* A : {&PX, &PY, &Goal, &Speed, &HP, &Yaw, &Phase, &StateAt, &Wobble, &NextBlow, &Scale}) A->SetNumZeroed(MaxSlots);
	State.SetNumZeroed(MaxSlots); Brute.SetNumZeroed(MaxSlots);
	Grid.SetNumZeroed(GX * GY);
	for (int32 i = MaxSlots - 1; i >= 0; --i) FreeSlots.Add(i);
	const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
	for (int32 v = 0; v < Variants; ++v)
	{
		Xf[v].Init(Hidden, PerVariant);
		Custom[v].SetNumZeroed(PerVariant * 4);
		for (int32 L = 1; L <= 2; ++L)
		{
			UInstancedStaticMeshComponent* C = WCA::AddInstanced(this, RootComponent, WCA::Mesh(FString::Printf(TEXT("Crowd_%c_LOD%d"), TCHAR('A' + v), L)), false, true);
			C->SetNumCustomDataFloats(4);
			C->bDisableCollision = true;
			if (L == 1) C->SetCullDistances(LodSwap, LodSwap); else { C->InstanceMinDrawDistance = int32(LodSwap); C->SetCullDistances(FarCull, FarCull); }
			C->AddInstances(Xf[v], false, true, false);
			(L == 1 ? Near : Far).Add(C);
		}
	}
}

bool AWCHorde::Spawn(float Health, float Spd, bool bBrute, float GoalY, float FromX)
{
	if (FreeSlots.IsEmpty()) return false;
	const int32 i = FreeSlots.Pop(EAllowShrinking::No);
	PX[i] = FromX + Rng.FRandRange(-250.f, 900.f);
	Goal[i] = GoalY; PY[i] = FMath::Clamp(GoalY + Rng.FRandRange(-1900.f, 1900.f), -HalfWidth - 700, HalfWidth + 700);
	Speed[i] = Spd * Rng.FRandRange(.8f, 1.3f);
	HP[i] = Health * Rng.FRandRange(.85f, 1.2f);
	Phase[i] = Rng.FRand(); Wobble[i] = Rng.FRandRange(-1.f, 1.f); Yaw[i] = 180; Scale[i] = bBrute ? Rng.FRandRange(1.36f, 1.46f) : Rng.FRandRange(.93f, 1.08f); Brute[i] = bBrute;
	State[i] = Walk; StateAt[i] = float(Now); ++NumAlive;
	return true;
}

void AWCHorde::Clear(float PushBackX)
{
	for (int32 i = 0; i < MaxSlots; ++i) if ((State[i] == Walk || State[i] == Attack) && PX[i] < PushBackX)
	{
		PX[i] = PushBackX + Rng.FRandRange(0.f, 1800.f); State[i] = Walk;
	}
}

void AWCHorde::Follow(TFunctionRef<float()> PickY, float Share) { for (int32 i = 0; i < MaxSlots; ++i) if (State[i] == Walk && PX[i] > 3000 && Rng.FRand() < Share) Goal[i] = PickY(); }

void AWCHorde::Fall(int32 i)
{
	State[i] = Dying; StateAt[i] = float(Now); --NumAlive;
	if (OnKill) OnKill(FVector(PX[i], PY[i], WCHillZ(PX[i], PY[i]) + 90), Brute[i] != 0);
}

bool AWCHorde::Damage(int32 i, float Amount, const FVector& PushFrom)
{
	if (!IsTarget(i)) return false;
	HP[i] -= Amount;
	if (HP[i] > 0) { PX[i] = FMath::Min(PX[i] + FMath::Min(Amount * .12f, Brute[i] ? 2.f : 14.f), SpawnX); return false; }
	Fall(i);
	return true;
}

int32 AWCHorde::FindTarget(const FVector2D& From, float MaxRange, float HalfArc, float Jitter) const
{
	// Nearest wins, with a per-gun jitter so twenty riflemen do not all pick the same visitor.
	int32 Best = -1; float BestScore = MAX_FLT; const float R2 = MaxRange * MaxRange;
	for (int32 i = 0; i < MaxSlots; ++i)
	{
		if (State[i] != Walk && State[i] != Attack) continue;
		const float dx = PX[i] - float(From.X), dy = PY[i] - float(From.Y);
		if (FMath::Abs(dy) > HalfArc + dx * .35f) continue;
		const float D2 = dx * dx + dy * dy; if (D2 > R2) continue;
		const float Score = dx + FMath::Abs(dy) * .8f + FMath::Frac(Phase[i] * 7.13f + Jitter) * 420.f;
		if (Score < BestScore) { BestScore = Score; Best = i; }
	}
	return Best;
}

int32 AWCHorde::HitRay(const FVector& From, const FVector& Dir, int32 MaxHits, float Dmg, TArray<FWCHit>& Out, float Extra)
{
	struct FCand { float T; int32 I; float Z; };
	TArray<FCand, TInlineAllocator<64>> C;
	const FVector2D D2(Dir.X, Dir.Y); const float L2 = float(D2.SizeSquared()); if (L2 < 1e-4f) return 0;
	const float R = BodyRadius + Extra;
	for (int32 i = 0; i < MaxSlots; ++i)
	{
		if (State[i] != Walk && State[i] != Attack) continue;
		const FVector2D To(PX[i] - From.X, PY[i] - From.Y);
		const float T = float(FVector2D::DotProduct(To, D2)) / L2; if (T < 0) continue;
		if ((To - D2 * T).SizeSquared() > R * R) continue;
		const float Z = float(From.Z + Dir.Z * T) - WCHillZ(PX[i], PY[i]); if (Z < -10 - Extra || Z > 180 * Scale[i] + Extra) continue;
		C.Add({T, i, Z});
	}
	C.Sort([](const FCand& A, const FCand& B) { return A.T < B.T; });
	int32 N = 0;
	for (const FCand& K : C)
	{
		if (N >= MaxHits) break;
		FWCHit H; H.Point = From + Dir * K.T - Dir.GetSafeNormal() * 15; H.bHead = K.Z > 150 * Scale[K.I];
		H.bKilled = Damage(K.I, H.bHead ? Dmg * 2 : Dmg, From); Out.Add(H); ++N;
	}
	return N;
}

int32 AWCHorde::HitArea(const FVector& At, float Radius, float Dmg, int32 MaxHits)
{
	int32 N = 0, K = 0;
	for (int32 i = 0; i < MaxSlots && N < MaxHits; ++i)
	{
		if (State[i] != Walk && State[i] != Attack) continue;
		const float D2 = FMath::Square(PX[i] - float(At.X)) + FMath::Square(PY[i] - float(At.Y)); if (D2 > Radius * Radius) continue;
		++N; if (Damage(i, Dmg * (1 - .6f * FMath::Sqrt(D2) / Radius), At)) ++K;
	}
	return K;
}

void AWCHorde::Warm(float MinX) { for (int32 i = 0; i < MaxSlots; ++i) if (State[i] == Walk) PX[i] = Rng.FRandRange(MinX, SpawnX); }

void AWCHorde::Advance(float Dt, double PlayTime, bool bDraw)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCHorde_Advance);
	Now = PlayTime; FMemory::Memzero(SectionHits); NumAtWall = 0;
	FMemory::Memzero(Grid.GetData(), Grid.Num());
	for (int32 i = 0; i < MaxSlots; ++i) if (State[i] == Walk || State[i] == Attack) { uint8& G = Grid[CellOf(PX[i], PY[i])]; if (G < 255) ++G; }

	for (int32 i = 0; i < MaxSlots; ++i)
	{
		switch (State[i])
		{
		case Walk:
		{
			if (PX[i] <= WallX + 6) { State[i] = Attack; StateAt[i] = float(Now); NextBlow[i] = float(Now) + .7f; break; }
			const float Step = Speed[i] * Dt, Look = Cell * .9f;
			const int32 Here = CellOf(PX[i], PY[i]), Ahead = CellOf(PX[i] - Look, PY[i]);
			// Wander, with a pull toward the noise that grows as the wall gets close. Nobody slides sideways once they are there.
			const float Aim = FMath::Clamp(Goal[i], WallMinY, WallMaxY), Off = Aim - PY[i];
			float DirY = FMath::Sin(float(Now) * .35f + Wobble[i] * 9) * .22f + FMath::Clamp(Off / FMath::Max(300.f, PX[i] * .55f), -1.1f, 1.1f);
			if (PX[i] < 700 && (PY[i] < WallMinY - 40 || PY[i] > WallMaxY + 40)) DirY = Off > 0 ? 1.2f : -1.2f;
			if (Ahead == Here || Grid[Ahead] < 2) { PX[i] -= Step; PY[i] += DirY * Step; }
			else
			{
				// The queue is full. Shuffle toward whichever side is emptier.
				const uint8 Lf = Grid[CellOf(PX[i] - Look, PY[i] - Cell)], Rt = Grid[CellOf(PX[i] - Look, PY[i] + Cell)];
				DirY = Lf == Rt ? (Wobble[i] < 0 ? -1.f : 1.f) : Lf < Rt ? -1.f : 1.f; if (PX[i] < 900) { if (PY[i] < WallMinY) DirY = 1; else if (PY[i] > WallMaxY) DirY = -1; }
				PY[i] += DirY * Step * .6f; PX[i] -= Step * .12f;
			}
			PY[i] = FMath::Clamp(PY[i], -HalfWidth - 760, HalfWidth + 760);
			PX[i] = FMath::Max(PX[i], WallX);
			Yaw[i] = FMath::FInterpTo(Yaw[i], 180 - FMath::Clamp(DirY, -1.2f, 1.2f) * 40 + Wobble[i] * 6, Dt, 3.f);
			break;
		}
		case Attack:
			++NumAtWall;
			if (Now >= NextBlow[i]) { SectionHits[FMath::Clamp(int32((PY[i] + 2400) / 400), 0, 11)] += Brute[i] ? 5 : 1; NextBlow[i] = float(Now) + 1.6f + Phase[i] * .8f; }
			break;
		case Dying:
			if (Now - StateAt[i] > FallSeconds + BodyStays) { State[i] = Free; FreeSlots.Add(i); }
			break;
		default: break;
		}
	}
	if (bDraw) Draw(PlayTime);
}

void AWCHorde::Draw(double PlayTime)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCHorde_Draw);
	// Custom data: clip start time, clip (0 walk, 1 reach, 2 fall), rate, dirt seed. Times are world seconds, as in the material.
	const FTransform Hidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
	for (int32 i = 0; i < MaxSlots; ++i)
	{
		const int32 v = i % Variants, k = i / Variants; float* D = &Custom[v][k * 4];
		if (State[i] == Free) { Xf[v][k] = Hidden; continue; }
		float Z = WCHillZ(PX[i], PY[i]);
		if (State[i] == Dying) Z -= FMath::Max(0.f, float(Now) - StateAt[i] - FallSeconds - BodyStays + 2) * 25;   // sinks into the mud
		Xf[v][k] = FTransform(FRotator(0, Yaw[i], 0), FVector(PX[i], PY[i], Z), FVector(Scale[i]));
		D[1] = State[i] == Walk ? 0.f : State[i] == Attack ? 1.f : 2.f;
		D[0] = State[i] == Dying ? StateAt[i] : -Phase[i] * 10;
		D[2] = State[i] == Walk ? Speed[i] / (65.2f * Scale[i]) : 1.f;
		D[3] = Phase[i];
	}
	for (int32 v = 0; v < Variants; ++v)
	{
		if (Last[v].Num() != PerVariant) Last[v] = Xf[v];
		for (int32 k = 0; k < PerVariant; ++k) if (FVector::DistSquared(Last[v][k].GetLocation(), Xf[v][k].GetLocation()) > 40000) Last[v][k] = Xf[v][k];     // spawned or freed, not moved
	}
	// An empty field costs nothing: skip a set with nobody in it, once it has been cleared.
	bool bAny[Variants] = {}; for (int32 i = 0; i < MaxSlots; ++i) bAny[i % Variants] |= State[i] != Free; static bool bWas[Variants] = {true, true, true, true}; bool bSkip[Variants]; for (int32 v = 0; v < Variants; ++v) { bSkip[v] = !bAny[v] && !bWas[v]; bWas[v] = bAny[v]; }
	for (int32 v = 0; v < Variants; ++v) if (!bSkip[v]) for (auto* Set : {&Near, &Far})
	{
		UInstancedStaticMeshComponent* C = (*Set)[v];
		C->BatchUpdateInstancesTransforms(0, Xf[v], Last[v], true, false, false);
		for (int32 k = 0; k < PerVariant; ++k) C->SetCustomData(k, MakeArrayView(&Custom[v][k * 4], 4), false);
		C->MarkRenderInstancesDirty();
	}
	for (int32 v = 0; v < Variants; ++v) Last[v] = Xf[v];
}

FString AWCHorde::DebugLine() const { return FString::Printf(TEXT("alive %d, at wall %d, free slots %d"), NumAlive, NumAtWall, FreeSlots.Num()); }
