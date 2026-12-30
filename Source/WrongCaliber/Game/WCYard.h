// Everything the player builds between the pile and the wall, drawn and kept moving. The rules decide; this shows.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/WCRules.h"
#include "Game/WCAssets.h"
#include "WCYard.generated.h"
class AWCHorde; class AWCPile; class AWCFx; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UMaterialInstanceDynamic; class UTextRenderComponent; class UPointLightComponent; class USplineMeshComponent;

// The moving parts of one gun: the small turrets and every stage of the heavy emplacement.
USTRUCT()
struct FWCGunRig
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TObjectPtr<USceneComponent> Yaw;
	UPROPERTY() TObjectPtr<USceneComponent> Pitch;
	UPROPERTY() TObjectPtr<USceneComponent> Barrel;       // recoils or spins
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
	UPROPERTY() TObjectPtr<USceneComponent> Feed;         // the visible belt, hidden when there is nothing in it
	float PivotZ = 30, MuzzleX = 60, MuzzleZ = 0, MuzzleY = 0, BarrelX = 0, Travel = 2, Back = 12; bool bSpins = false; float Recoil = 0, Spin = 0, SpinRate = 0;
	void BuildTurret(AActor* Owner, USceneComponent* Parent, const FTransform& At, wc::Kind K, int32 Tier);
	void BuildEmplacement(AActor* Owner, USceneComponent* Parent, const FTransform& At, int32 Stage);
	void BuildStation(AActor* Owner, USceneComponent* Parent, bool bTwin);      // the big ones that bolt to a plot
	void BuildOwn(AActor* Owner, USceneComponent* Parent, const FTransform& At, const struct FCityMake& M);      // one the player put together
	void Fit(AActor* Owner, int32 BarrelKind);      // 1 short, 2 long: a different barrel on a small turret
	void Destroy();
	void Aim(float YawDeg, float PitchDeg);
	void Kick();
	void Advance(float Dt);
	FVector Muzzle() const;
private:
	void Nodes(AActor* Owner, USceneComponent* Parent, const FTransform& At, float InPivotZ);
	void Mesh(AActor* Owner, const FString& Name, USceneComponent* P, const FVector& Off, float Scale = 1);
};

// What one placed thing looks like right now.
USTRUCT()
struct FWCView
{
	GENERATED_BODY()
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Heap;
	UPROPERTY() TObjectPtr<UTextRenderComponent> Label; UPROPERTY() TObjectPtr<UTextRenderComponent> Plate;
	UPROPERTY() FWCGunRig Rig;
	wc::Thing Was; int32 Tier = -1, HeapShown = -1; wc::Round HeapRound = wc::Round::Count;
	// turrets
	int32 Target = -1; float Cool = 0, Reload = 0, Yaw = 0, Pitch = 0, Rethink = 0, Seed = 0; bool bDry = false; double Kills = 0;
	// digger
	UPROPERTY() TObjectPtr<USceneComponent> Jib; UPROPERTY() TObjectPtr<USceneComponent> Trolley; UPROPERTY() TObjectPtr<USceneComponent> Grab; UPROPERTY() TObjectPtr<USceneComponent> ClawL; UPROPERTY() TObjectPtr<USceneComponent> ClawR;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Cables; UPROPERTY() TObjectPtr<UStaticMeshComponent> Load; UPROPERTY() TObjectPtr<UStaticMeshComponent> Motor;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mound;
	TArray<wc::Round> InGrab; FVector GrabAt = FVector::ZeroVector; float CraneT = 0, Turn = 0; bool bBitten = false, bNothing = false;
};

UCLASS()
class AWCYard : public AActor
{
	GENERATED_BODY()
public:
	AWCYard();
	void Setup(wc::Rules* InRules, AWCHorde* InHorde, AWCPile* InPile, AWCFx* InFx);
	void Advance(float Dt);
	void Forget();                                                // tears everything down before another shift is loaded

	static FVector PilePos() { return FVector(-4260, 500, 0); }
	static constexpr float ParapetZ = 276, DeckZ = 160, EmplacementX = -100;
	FVector Where(const wc::Thing& T) const;                      // centre of its footprint on the ground, or the mount on the wall
	static FVector Where(wc::Kind K, int32 X, int32 Y, int32 Dir);
	void Toss(wc::Round R, const FVector& From, const FVector& To, float Seconds, float Arc, bool bShow = true);
	void Sorted(wc::Round R, int32 N, int32 Id);                  // a little flight into the heap and a sound
	FVector EmplacementAt() const { return FVector(EmplacementX, Rules->Get().emplacementY, DeckZ); }
	FWCGunRig& Emplacement() { return Heavy; }
	void InGrabs(std::array<int, wc::kRounds>& Out) const;        // rounds hanging from a crane, for the save
	int32 IdleTurrets(wc::Round* Which = nullptr) const;          // turrets with nothing to fire
	int64 LooseN = 0;                                    // rounds thrown back from the scrap bin, for the test log
	bool DiggerIdle() const { for (auto& V : Views) if (V.bNothing) return true; return false; }
	int32 ShotsFired = 0;
	FString DebugLine() const;

	// Also used by the build view for its ghost, so what you see is what you get.
	void MakeParts(TArray<TObjectPtr<USceneComponent>>& Out, USceneComponent* Parent, const wc::Thing& T, bool bCollide, int32 Tier = 0, FWCView* View = nullptr);
	static bool IsTurn(const wc::Rules& R, int32 Id, int32& From);

private:
	struct FFlight { wc::Round R; FVector From, To; float T, Dur, Arc, Spin; int32 Slot = -1; };
	struct FShell { FVector From, To; float T, Dur, Damage; int32 Slot = -1; };
	void SyncThings(); void SyncLanes(); void SyncWall(); void SyncHoses(); void SyncHeaps(); void Drop(FWCView& V);
	void RunCrane(FWCView& V, int32 Id, float Dt); void RunTurrets(float Dt); void MoveRounds(float Dt); void Fire(FWCView& V, const wc::Thing& T);
	UStaticMeshComponent* Part(const FString& Name, const FVector& At, float Yaw = 0, bool bCollide = true);
	UTextRenderComponent* Sign(USceneComponent* Parent, const FString& Text, const FVector& At, float Yaw, float Size, FColor Color);
	void Hose(const TArray<FVector>& Pts);

	wc::Rules* Rules = nullptr;
	UPROPERTY() TObjectPtr<AWCHorde> Horde; UPROPERTY() TObjectPtr<AWCPile> Pile; UPROPERTY() TObjectPtr<AWCFx> Fx;
	UPROPERTY() TArray<FWCView> Views;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> WallParts;
	UPROPERTY() TArray<TObjectPtr<USplineMeshComponent>> Hoses;
	UPROPERTY() TMap<FString, TObjectPtr<UInstancedStaticMeshComponent>> LaneComps;   // belts are drawn as sets, one per mesh
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> RoundComps;
	UPROPERTY() FWCGunRig Heavy; UPROPERTY() TArray<TObjectPtr<USceneComponent>> CartParts; UPROPERTY() TObjectPtr<USceneComponent> Cart; int32 HeavyStage = -1;
	FWCInstPool RoundPools[8];
	TArray<FTransform> HeapSpots, BinSpots; TArray<FFlight> Flights; TArray<FShell> Shells;
	unsigned SeenVersion = 0; uint32 HoseKey = 0; float SyncTimer = 0; int32 WallShown = -1;
	FRandomStream Rng;
};
