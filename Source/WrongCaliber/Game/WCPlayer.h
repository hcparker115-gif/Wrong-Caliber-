#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Rules/WCRules.h"
#include "Game/WCYard.h"
#include "WCPlayer.generated.h"
class UCameraComponent; class AWCGameMode; class UStaticMeshComponent; class UInstancedStaticMeshComponent;

UCLASS()
class AWCPlayer : public ACharacter
{
	GENERATED_BODY()
public:
	AWCPlayer();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	std::array<int32, wc::kRounds> Bucket{};
	int32 InBucket() const { int32 n = 0; for (int32 v : Bucket) n += v; return n; }
	bool bCarrying = false;                       // rounds were taken from a bay for the wall, so bays leave them alone
	bool bOnTurret = false, bShopOpen = false, bMenuOpen = false, bCanDig = false;
	wc::Gun Turret = wc::Gun::MachineGun; float Heat = 0; bool bHot = false; float HitMark = 0, KillMark = 0;
	FString Prompt; TSet<FKey> Ghost, GhostTap;        // keys held or tapped by the scripted test player
	float Sensitivity = 1;
	void SetTurret(wc::Gun G); void ManTurret(bool bOn); void SetShop(bool b); void SetMenu(bool b);
	// Requests, used by both the keys and the test bot.
	int32 Scoop(const FVector& At, int32 Want);
	int32 PourInto(wc::Round Bay, int32 Want);
	int32 TakeFrom(wc::Round Bay, int32 Want);
	int32 LoadRack(wc::Round R, int32 Want);
	bool FireTurret(const FVector& Dir);
	float FireGap() const;
	FVector EyeOfTurret() const;
	void BotCool(float Dt) { ShotCool = FMath::Max(0.f, ShotCool - Dt); }
	void DisableForShots();
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
private:
	void OnFoot(float Dt); void AtTurret(float Dt); void ShowBucket(float Dt);
	bool Down(const FKey& K) const; bool Pressed(const FKey& K) const;
	AWCGameMode* GM = nullptr;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Pail; UPROPERTY() TObjectPtr<UStaticMeshComponent> Bail; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> PailRounds; UPROPERTY() FWCGunRig Rig;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Hands; int32 LooseShots = 0;
	float DigAcc = 0, MoveAcc = 0, ShotCool = 0, StepDist = 0, Bob = 0, Kick = 0, ScoopPose = 0; int32 PailShown = -1; int8 HoldMode = 0; bool bScoopWas = false; float WantFov = 85;
	FRandomStream Rng;
};
