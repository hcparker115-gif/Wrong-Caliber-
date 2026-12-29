// Everything between the pile and the wall: hopper, belts, sorter, stockpile bays, ready racks, guards and guns.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/WCRules.h"
#include "Game/WCAssets.h"
#include "WCYard.generated.h"
class AWCHorde; class AWCPile; class AWCFx; class USkeletalMeshComponent; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UMaterialInstanceDynamic; class UTextRenderComponent; class UPointLightComponent;

// The moving parts of one mounted gun. Shared by the wall guns and the player's own turret.
USTRUCT()
struct FWCGunRig
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TObjectPtr<USceneComponent> Yaw;
	UPROPERTY() TObjectPtr<USceneComponent> Pitch;
	UPROPERTY() TObjectPtr<USceneComponent> Barrel;       // recoils
	UPROPERTY() TObjectPtr<USceneComponent> Drum;         // turns
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
	wc::Gun Type = wc::Gun::Count; int32 Tier = -1;
	float Recoil = 0, DrumAngle = 0, DrumGoal = 0; FVector BarrelHome = FVector::ZeroVector;
	void Build(AActor* Owner, USceneComponent* Parent, const FTransform& At, wc::Gun G, int32 InTier);
	void Destroy();
	void Aim(float YawDeg, float PitchDeg);
	void Kick();
	void Advance(float Dt);
	FVector Muzzle() const;
	static float PivotZ(wc::Gun G);
	static float MuzzleX(wc::Gun G);
};

USTRUCT()
struct FWCPost
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Guard;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Weapon;
	UPROPERTY() FWCGunRig Rig;
	wc::Gun Type = wc::Gun::Rifleman; int32 Slot = 0, Tier = 0; FVector Pos = FVector::ZeroVector;
	int32 Mag = 0, Target = -1; float Cool = 0, Reload = 0, Yaw = 0, Pitch = 0, Rethink = 0, Seed = 0; int8 Anim = -1; bool bDry = false;
};

UCLASS()
class AWCYard : public AActor
{
	GENERATED_BODY()
public:
	AWCYard();
	void Setup(wc::Rules* InRules, AWCHorde* InHorde, AWCPile* InPile, AWCFx* InFx);
	void Advance(float Dt);

	static FVector BayPos(wc::Round R) { return FVector(-1500, 1080 - 360 * int(R), 0); }
	static FVector RackPos(wc::Round R) { return FVector(-285, 1080 - 360 * int(R), 0); }
	static FVector ScrapPos() { return FVector(-2150, -720, 0); }
	static FVector TurretPos() { return FVector(-98, 0, 160); }
	static FVector PilePos() { return FVector(-4260, 500, 0); }
	static FVector HopperPos() { return FVector(-3031, 727, 0); }
	static FVector CranePos() { return FVector(-3340, 1370, 0); }

	// Loose rounds in flight. When one lands it does what its purpose says.
	enum class ELand : uint8 { Nothing, HopperIn, Scrap };
	void Toss(wc::Round R, const FVector& From, const FVector& To, float Seconds, float Arc, ELand Land = ELand::Nothing, int32 Count = 1);
	void Deliver(wc::Round R, int32 Count, const FVector& From, bool bFlight);   // into its own stockpile, XP and all

	bool DryRound(wc::Round R) const { return Dry[int(R)] > 0; }
	int32 OnBelts(wc::Round R) const { return FeedItems[int(R)].Num(); }
	int32 PlayerLayer = -1;                                       // -1: dig the deepest open layer
	FString DebugLine() const;
	TFunction<void(wc::Round, int32)> OnSorted;
	UPROPERTY() TArray<FWCPost> Posts;

private:
	struct FItem { wc::Round R; float S, Off, Spin; int32 N; int32 Slot = -1; };
	struct FFlight { wc::Round R; FVector From, To; float T, Dur, Arc, Spin; ELand Land; int32 N; int32 Slot = -1; };
	struct FShell { FVector From, To; float T, Dur, Damage; int32 Slot = -1; };
	void SyncMachines(); void SyncWall(); void SyncPosts(); void SyncHeaps();
	void MoveRounds(float Dt); void RunLine(float Dt); void RunCrane(float Dt); void RunFeeds(float Dt); void RunPosts(float Dt);
	void Fire(FWCPost& P); void SetAnim(FWCPost& P, int8 A);
	void ArmGuard(FWCPost& P);
	FVector LinePoint(float S, FVector& Dir) const;
	UStaticMeshComponent* Part(const FString& Name, const FVector& At, float Yaw = 0, bool bCollide = true);
	void Hose(const TArray<FVector>& Pts, UMaterialInterface* M);
	void Sign(const FString& Text, const FVector& At, float Yaw, float Size, FColor Color);

	wc::Rules* Rules = nullptr;
	UPROPERTY() TObjectPtr<AWCHorde> Horde; UPROPERTY() TObjectPtr<AWCPile> Pile; UPROPERTY() TObjectPtr<AWCFx> Fx;
	TArray<TObjectPtr<UStaticMeshComponent>> LineParts[3];        // hopper, sorter, belt
	TArray<TObjectPtr<UStaticMeshComponent>> FeedParts[8];     // kept alive by the actor itself
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> WallParts;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> HeapComps;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> RackComps;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> RoundComps;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> MotorWeight; UPROPERTY() TObjectPtr<UStaticMeshComponent> Gate;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> BayLights;
	// The grab crane that feeds the hopper: one bite of the pile per swing.
	UPROPERTY() TObjectPtr<USceneComponent> Jib; UPROPERTY() TObjectPtr<USceneComponent> Trolley; UPROPERTY() TObjectPtr<USceneComponent> GrabTop; UPROPERTY() TObjectPtr<USceneComponent> ClawL; UPROPERTY() TObjectPtr<USceneComponent> ClawR;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Cables; UPROPERTY() TObjectPtr<UStaticMeshComponent> Load;
	TArray<wc::Round> InGrab, InHopper; float CraneT = 0, JibYaw = 0, TrolleyX = 500, Drop = .5f; bool bBitten = false; int32 Dropped = 0;
	FWCInstPool RoundPools[8];
	TArray<FTransform> HeapSpots, RackSpots; int32 HeapShown[8], RackShown[8];
	TArray<FItem> LineItems, FeedItems[8]; TArray<FFlight> Flights; TArray<FShell> Shells;
	float FeedAcc[8] = {}, Dry[8] = {}, LineAcc = 0, GrabTimer = 0, WheelAngle = 0, SyncTimer = 0; FVector GrabAt = FVector::ZeroVector; float ShotGap[8] = {};
	int32 Built[3] = {0, 0, 0}, WallShown = -1; bool FeedBuilt[8] = {}, bHeapsBuilt = false;
	FRandomStream Rng;
};
