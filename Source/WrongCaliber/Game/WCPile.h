// The pile: a height map that really is dug away. Strata follow depth, so deeper digging uncovers bigger calibers.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/WCRules.h"
#include "WCPile.generated.h"
class UProceduralMeshComponent; class UInstancedStaticMeshComponent;

UCLASS()
class AWCPile : public AActor
{
	GENERATED_BODY()
public:
	AWCPile();
	virtual void BeginPlay() override;
	void Advance(float Dt, const wc::Rules& Rules);

	static constexpr int32 N = 80; static constexpr float Cell = 32, Radius = 1120, Height = 620;
	float HeightAt(const FVector& World) const;
	int32 LayerAt(const FVector& World) const;                          // 0 on top, 2 at the bottom
	bool CanDig(const FVector& World, const wc::Rules& Rules) const;    // false on bare ground or on a layer still packed solid
	void Dig(const FVector& World, float Rounds, const wc::Rules& Rules);
	bool Trace(const FVector& From, const FVector& Dir, float Range, FVector& Hit) const;
	FVector FindDigSpot(const wc::Rules& Rules, FRandomStream& Rng, int32 WantLayer, const FVector& Around = FVector::ZeroVector, float MinR = 0, float MaxR = 1e6f) const;   // for the crane, within its reach
	void Reconcile(const wc::Rules& Rules);                            // keeps what you see equal to what is left to sort, to the last round
	bool HasRoundsNear(const FVector& Around, float MinR, float MaxR, const wc::Rules& Rules) const;
	void Save(TArray<float>& Out) const { Out = H; }
	void Load(const TArray<float>& In);

private:
	int32 I(int32 x, int32 y) const { return y * N + x; }
	float FloorOf(int32 i, int32 OpenLayer) const;                      // lowest height this column may be dug to right now
	void Relax(int32 Deepest);
	void Rebuild(bool bForceAll);
	int32 LayerOfColumn(int32 i) const;
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> Surface;
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> Blocker;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Clumps;
	struct FClump { FVector2f At; float Yaw, Size; int8 Shown = -1; float Z = -1e9f; };
	TArray<FClump> ClumpInfo;
	TArray<float> H, H0;
	float VolumePerRound = 1, SinceSurface = 0, SinceBlocker = 0;
	bool bDirty = true, bBlockerDirty = true, bSettling = false;
};
