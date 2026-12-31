// The neighbours. Two other vehicles on the road, never more: the guild rig trades, the pirate rig asks for a toll and means it.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "City/CityCrawler.h"
#include "CityRigs.generated.h"
class UInstancedStaticMeshComponent;

enum class ERigMood : uint8 { Off, Parked, Coming, Trading, Toll, Fight, Leaving, Gone, Wreck };

USTRUCT()
struct FCityRig
{
	GENERATED_BODY()
	ERigMood Mood = ERigMood::Off; FVector2D P = FVector2D::ZeroVector, Goal = FVector2D::ZeroVector, Home = FVector2D::ZeroVector, WallAt = FVector2D(1e9, 0); float Yaw = 0, WallYaw = 0, V = 0, Z = 0, Pitch = 0, Roll = 0, HP = 1, T = 0, GoalIn = 0; double Tread[2] = {}; bool bDrawn = false; int32 Wall = -1;
	float Aim[2] = {0, 180}, Tilt[2] = {}, Cool[2] = {}; int32 Prey[2] = {-1, -1};
	UPROPERTY() TObjectPtr<USceneComponent> Root; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Links; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Wheels; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Turrets; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Barrels; UPROPERTY() TObjectPtr<UStaticMeshComponent> Hulk;
	FCityBlock Box(float Grow = 0) const { return {P, FVector2D(750 + Grow, 400 + Grow), Yaw, Mood == ERigMood::Wreck ? 295.f : 640.f}; } bool Here() const { return Mood != ERigMood::Off; } bool Lives() const { return Here() && Mood != ERigMood::Wreck; }
};

UCLASS()
class AWCRigs : public AActor
{
	GENERATED_BODY()
public:
	AWCRigs(); static constexpr int32 Guild = 0, Pirate = 1, Offers = 5; static constexpr float MaxHP = 14000, Near = 1500;
	void Setup(AWCCity* InCity, AWCField* InField, AWCMobs* InMobs, AWCFx* InFx); void Arrive(bool bEarly); bool Roam(int32 i); bool bRoam[2] = {}; FVector2D Berth = FVector2D::ZeroVector;      // Roam: somebody comes down the road, wherever you are
	 void Restore(int32 i); void Advance(float Dt);
	UPROPERTY() TArray<FCityRig> R; bool bPaper = false, bMet = false; int32 Offer = 0, Left[Offers] = {3, 2, 1, 3, 1}, Deals = 0; double Paid[Offers] = {};

	int32 Look(const FVector& From, const FVector& Dir, float Range, double* Far = nullptr) const;      // which rig is under the crosshair
	float Gap(int32 i) const;                                         // clear air between it and the ship
	FString OfferText() const; bool CanDeal(FString* Why = nullptr) const; bool Deal(); void NextOffer();
	wc::Round TollIn() const; double TollSize() const; bool Pay(); void Refuse(); void Summon(); void Crushed(int32 Wall);
	bool Foe(float Seed, FVector& At) const; int32 FoeWall() const { return R[Pirate].Wall; } void Shot(int32 i, float Dmg, const FVector& At);
	TFunction<void(const FVector2D&, float)> OnWreck;
private:
	struct FShell { float T; FVector From, To; }; TArray<FShell> Shells; FBox2D Zone; bool bZone = false; float Grumble = 0; FRandomStream Rng;
	void Build(int32 i); void Roll(FCityRig& Q, float Dt, float Speed); void Guns(int32 i, float Dt); void Draw(FCityRig& Q); void Wallop(FCityRig& Q); bool Clear(const FCityRig& Q, const FVector2D& To) const; void Choose(FCityRig& Q); void Chew(FCityRig& Q, float X0, float X1); void Sink(FCityRig& Q, float Dt); void Die(FCityRig& Q); FVector Mount(const FCityRig& Q, int32 k) const; void Say(const TCHAR* A, const TCHAR* B);
	UPROPERTY() TObjectPtr<AWCCity> City; UPROPERTY() TObjectPtr<AWCField> Field; UPROPERTY() TObjectPtr<AWCMobs> Mobs; UPROPERTY() TObjectPtr<AWCFx> Fx;
};
