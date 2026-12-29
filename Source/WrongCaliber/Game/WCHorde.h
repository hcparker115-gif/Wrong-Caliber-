// The horde: plain arrays, no actor per zombie. Drawn as instances whose walk is played by the material.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WCHorde.generated.h"
class UInstancedStaticMeshComponent;

// The field climbs away from the wall, so the queue can be seen from inside the yard.
FORCEINLINE float WCHillZ(float X, float Y)
{
	const float d = FMath::Max(0.f, X - 1200.f);
	return d * d / (d + 5200.f) * .27f + FMath::Sin(Y * .0011f + X * .0006f) * FMath::Min(d * .02f, 70.f);
}

struct FWCHit { FVector Point; bool bHead = false, bKilled = false; };

UCLASS()
class AWCHorde : public AActor
{
	GENERATED_BODY()
public:
	AWCHorde();
	virtual void BeginPlay() override;
	void Advance(float Dt, double WorldTime, bool bDraw = true);
	void Warm(float MinX);                                        // spreads whoever is out there between MinX and the hill, so a shift does not open on an empty field

	static constexpr int32 MaxSlots = 2048;                       // living and freshly fallen together
	static constexpr float SpawnX = 9500, WallX = 95, HalfWidth = 2250, BodyRadius = 30;
	enum EState : uint8 { Free, Walk, Attack, Dying };

	int32 Alive() const { return NumAlive; }
	int32 AtWall() const { return NumAtWall; }
	bool Spawn(float Health, float Speed, bool bBrute, float GoalY, float FromX = SpawnX);      // GoalY: the stretch of wall that made the noise
	void Follow(TFunctionRef<float()> PickY, float Share);         // some of those still far off turn toward whatever is loud now
	float WallMinY = -600, WallMaxY = 600;                         // where there is a wall to walk up to
	void Clear(float PushBackX);                                  // after a breach the front ranks fall back

	int32 FindTarget(const FVector2D& From, float MaxRange, float HalfArc, float Jitter) const;
	bool IsTarget(int32 i) const { return i >= 0 && i < MaxSlots && (State[i] == Walk || State[i] == Attack); }
	FVector Chest(int32 i) const { return FVector(PX[i], PY[i], WCHillZ(PX[i], PY[i]) + 120); }

	// All damage goes through these. Hits come back nearest first.
	int32 HitRay(const FVector& From, const FVector& Dir, int32 MaxHits, float Damage, TArray<FWCHit>& Out, float ExtraRadius = 0);
	int32 HitArea(const FVector& At, float Radius, float Damage, int32 MaxHits);
	bool Damage(int32 i, float Amount, const FVector& PushFrom);

	TFunction<void(const FVector&, bool)> OnKill;                       // one call per death
	float SectionHits[12] = {};                                   // blows landed this step on each four metres of wall
	TArray<float> PX, PY;
	TArray<uint8> State;
	FString DebugLine() const;

private:
	void Fall(int32 i);
	void Draw(double PlayTime);
	TArray<float> Goal, Speed, HP, Yaw, Phase, StateAt, Wobble, NextBlow, Scale;
	TArray<int32> FreeSlots;
	TArray<uint8> Grid, Brute;
	int32 NumAlive = 0, NumAtWall = 0;
	double Now = 0;
	FRandomStream Rng;
	static constexpr int32 Variants = 4, PerVariant = MaxSlots / Variants;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Near;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Far;
	TArray<FTransform> Xf[Variants], Last[Variants];
	TArray<float> Custom[Variants];
};
