// One worker: a weapon in one hand, a bucket in the other, and a planning view of the yard.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Rules/WCRules.h"
#include "WCPlayer.generated.h"
class UCameraComponent; class AWCGameMode; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UMaterialInstanceDynamic;

UCLASS()
class AWCPlayer : public ACharacter
{
	GENERATED_BODY()
public:
	AWCPlayer();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	void Fresh();                                                  // back to an empty bucket and a full magazine, for a new or loaded shift
	void DisableForShots();
	void SyncCursor();                                             // mouse pointer on for screens and planning, off for play

	// ---- on foot
	std::array<int32, wc::kRounds> Bucket{};
	int32 InBucket() const { int32 n = 0; for (int32 v : Bucket) n += v; return n; }
	bool bSortedLoad = false;                                      // the bucket holds rounds taken from a bay, which never earn twice
	bool bCanDig = false, bShopOpen = false, bOnGun = false, bNearStore = false;
	FString Prompt; FLinearColor PromptColor = FLinearColor::White; TSet<FKey> Ghost, GhostTap;        // keys held or tapped by the scripted test player
	int32 Scoop(const FVector& At, int32 Want);
	void SetShop(bool b); void ManGun(bool bOn);

	// ---- the weapon in hand
	int32 Mag = 0, Pocket = 0; float Reload = 0, HitMark = 0, KillMark = 0, Heat = 0, Spread = 0; bool bHot = false; float GunUp = 0;
	int32 PocketMax() const; bool FireHand(const FVector& Dir); bool FireEmplacement(const FVector& Dir);
	int32 EmpBox = 0;                                              // shots left in the emplacement's own box

	// ---- planning: the yard from above
	bool bPlan = false; wc::Kind Tool = wc::Kind::None; int32 ToolDir = 0, Held = -1, Hover = -1, HoverWall = -1; wc::Round ToolRound = wc::Round::Count; bool bToolFlip = false;
	FString PlanNote; bool bPlanOk = false; int32 PlanCount = 0; FVector2D PlanAt = FVector2D(-1700, 200); float PlanHigh = 2100;
	void SetPlan(bool b); void SetTool(wc::Kind K); void CancelTool(); void PickUp(int32 Id); void PackHover();
	// What a click here would do. Shared by the mouse, the carried-item ghost and the tests.
	void AimPlan(const FVector& Ground, bool bCommit);
	void BeltPath(FIntPoint A, FIntPoint B, TArray<FIntVector>& Out) const;

	static float Sensitivity, Fov; static bool bInvert;
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;

private:
	void OnFoot(float Dt); void AtGun(float Dt); void Plan(float Dt); void ShowHands(float Dt); void ShowBucket(); void BuildHand(); void DrawGhost(const TArray<FIntVector>& Cells, bool bOk);
	bool Down(const FKey& K) const; bool Pressed(const FKey& K) const; bool Wall(const FVector& From, const FVector& Dir, FVector& Hit) const;
	void Tracer(const FVector& From, const FVector& To, wc::Round R, float W);
	AWCGameMode* GM = nullptr; FRandomStream Rng;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Pail; UPROPERTY() TObjectPtr<UStaticMeshComponent> Bail; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> PailRounds;
	UPROPERTY() TObjectPtr<USceneComponent> Hand; UPROPERTY() TObjectPtr<USceneComponent> HandSlide; UPROPERTY() TObjectPtr<USceneComponent> HandMag; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> HandParts; int32 HandShown = -1;
	UPROPERTY() TObjectPtr<USceneComponent> GhostRoot; UPROPERTY() TArray<TObjectPtr<USceneComponent>> GhostParts; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> CellsOk; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> CellsBad; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> CellsHint; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Grid; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> GhostMat; int32 GhostKey = -1;
	bool bDrag = false, bElbow = false, bGunDown = false; FIntPoint DragFrom = FIntPoint::ZeroValue;
	float DigAcc = 0, MoveAcc = 0, Cool = 0, StepDist = 0, Bob = 0, Kick = 0, SinceShot = 9, ScoopPose = 0, PailUp = 0, Aimed = 0, GunBusy = 0, PocketTick = 0, WantFov = 85, Slide = 0; int32 PailShown = -1; FVector2D Sway = FVector2D::ZeroVector;
};
