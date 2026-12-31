// One person looking after a city: on foot, in the cart, behind the old water-cooled gun, planning the route or rearranging the deck.
// Moves by its own arithmetic so walking about on something that is itself driving stays perfectly still underfoot.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "City/CityCrawler.h"
#include "City/CityTruck.h"
#include "City/CityKit.h"
#include "CityFigure.h"
#include "CityPlayer.generated.h"
class UCameraComponent; class AWCCityMode; class UStaticMeshComponent; class UMaterialInstanceDynamic; class UInstancedStaticMeshComponent;

enum class ECityWhere : uint8 { Ground, Aboard, Cart, Gun, Helm, Crane };
struct FCityPick { ECityThing Kind = ECityThing::Count; wc::Round R = wc::Round::Count; int32 N = 0; int32 Built = -1; };      // Built: which one of the guns on the shelf

class UPointLightComponent;
UCLASS()
class AWCCityPlayer : public APawn
{
	GENERATED_BODY()
public:
	AWCCityPlayer(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; void SyncCursor(); void Start();
	ECityWhere Where = ECityWhere::Aboard; FVector P = FVector::ZeroVector, L = FVector::ZeroVector; float VZ = 0; bool bAir = false; float HP = 100, HurtAt = -100, Fade = 0; FVector HurtFrom = FVector::ZeroVector;
	FVector Feet() const; float Yaw() const; void Look(float YawDeg, float PitchDeg); void Hurt(float D, const FVector& From); void Home(bool bKnocked);
	FString Prompt, Note; FLinearColor PromptColor = FLinearColor::White; TSet<FKey> Ghost, GhostTap; bool bShop = false, bHush = false; void Arrive() { LastYaw = 0; } void SetShop(bool b); void Helm(float Dt); void TakeWheel(bool b); void TakeCrane(bool b); void Hoist(float Dt); float CraneBack = 1500, CraneShown = 1500; FVector CraneAt = FVector::ZeroVector; bool Rides() const { return Where == ECityWhere::Aboard || Where == ECityWhere::Gun || Where == ECityWhere::Helm || Where == ECityWhere::Crane; } float Break = 0; float HelmBack = 0, HelmShown = 0; void Splice(); void Jolt() { Kick += .8f; }

	// ---- hand weapon
	int32 Mag = 0, Pocket = 0; float Reload = 0, HitMark = 0, KillMark = 0, Spread = 0, Heat = 0; bool bHot = false; const wc::HandDef& Hand() const; int32 PocketMax() const { return int32(Hand().magazine * 6 * (1 + Wear.Sum(FCityKit::Pocket))); } wc::Round Mine() const; void Refill();
	wc::Round Box = wc::Round::Count; int32 BoxN = 0, BoxV = 0;                        // what is being carried across the deck

	// ---- the cart
	bool bDocked = true; float Dock = 0, CartV = 0, CartYaw = 0, Steer = 0; FVector CartP = FVector::ZeroVector; TArray<int32> Cargo; FCityTruck Truck; FVector2D Lean() const { return FVector2D(CartPitch, CartRoll); } void Board(); float GroundUnder(float X) const; float Gnd(const FVector& W, float Step = 54) const; void StepOut(float Off); void Stand(const FVector& At, float YawDeg, float Dt, TFunctionRef<float(const FVector&)> Z); int32 Near = -1; int32 Drums() const { int32 n = 0; for (int32 k : Cargo) n += k == 0; return n; }

	// ---- planning the route
	bool bPlan = false; FVector2D PlanAt = FVector2D::ZeroVector; float PlanYaw = 0, PlanHigh = 3600; bool bStakeOk = false; FCityStake Stake; void SetPlan(bool b);

	// ---- rearranging the deck
	bool bBuild = false; TArray<FCityPick> Kit; int32 Slot = 0; int32 Held = -1; float Turn = 0; FVector2D PutAt = FVector2D::ZeroVector; bool bPutOk = false, bTubTurn = false; FString PutWhy; void SetBuild(bool b); void ListKit(); bool Place();
	int32 Open = 0, OpenRow = 0; FCityMake Want; FString OpenWhy; void SetOpen(int32 Id); void Forge(float Dt);      // a gun of the player's own, opened up. Open is its number
	bool bPaint = false; int32 PaintRow = 0; FCityPaint PaintWas; float PaintFar = 1, PaintHeld = 0; void SetPaint(bool b); void Painting(float Dt); FCityFigure Self; float SelfYaw = 0, Mirror = 0, MirrorFar = 1; void ShowSelf(float Dt); UPointLightComponent* Lantern = nullptr; /* owned by the actor, which keeps it */ int32 Panel = 0, PanelRow = 0; float PanelFar = 1; FString PanelWhy; FCityKit Wear; FCityTruck Try; void SetPanel(int32 k); void Panels(float Dt); void YardCost(double& S, double& M, bool& bCan) const; /* Panel: 1 the truck, 2 the wardrobe, CityKit.cpp */ bool Busy() const { return Panel || Open || bPaint || bMap || bFly; } bool bFly = false, bNose = false; FRotator FlyBody; FVector FlyCam = FVector::ZeroVector; float FlyHP = 0; void SetFly(bool b); void Fly(float Dt); bool bMap = false; void SetMap(bool b); void ReadMap(float Dt);      // choosing the ship's colors
	int32 LookAt = -1;                                                        // the thing under the crosshair
	UPROPERTY() TObjectPtr<UCameraComponent> Camera; bool Aiming() const { return Aim > .5f; }
	void Walk(float Dt); int32 Rung = -1; bool bClimbUp = false, bOnRung = false; void Grab(int32 k); void Climb(float Dt);
private:
	bool Down(const FKey& K) const; bool Pressed(const FKey& K) const; void Drive(float Dt); void Gunner(float Dt); void Plan(float Dt); void Build(float Dt); void BuildUp(); int32 AimedUp(float Far) const; void Use(float Dt); void Shoot(float Dt); bool FireHand(const FVector& Dir); void ShowHands(float Dt); void BuildHand(); void ShowBox(); void ShowCart(float Dt); void SetGhost(); int32 Aimed(float Far, FVector* At = nullptr) const; int32 AimedCell(float Far) const; void BuildLine(float Dt, const FVector2D& G); float FloorAt(const FVector& Q) const; bool Hits(const FVector2D& Q, float Z) const; void Collect(float Dt);
	AWCCityMode* GM = nullptr; FRandomStream Rng; float Cool = 0, Aim = 0, Kick = 0, Slide = 0, Bob = 0, StepDist = 0, GunBusy = 0, GunUp = 1, Winch = 0, WantFov = 85, CartRoll = 0, CartPitch = 0, Spin = 0, SinceShot = 9, LoadT = 0, BoxUp = 0, RampT = 1, Act = 0; FVector2D Sway = FVector2D::ZeroVector; float LastYaw = 0; bool bLow = false; FVector DockFrom = FVector::ZeroVector; float DockYaw = 0, RolledAt = 0;
	UPROPERTY() TObjectPtr<USceneComponent> HandNode; UPROPERTY() TObjectPtr<USceneComponent> HandSlide; UPROPERTY() TObjectPtr<USceneComponent> HandMag; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> HandParts; int32 HandShown = -1;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Pail; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> PailSets; int32 PailShown = -1;
	UPROPERTY() TObjectPtr<AActor> CartActor;
	bool bBend = false; UPROPERTY() FCityThing GhostT;
public:
	int32 DragFrom = -1; UPROPERTY() TObjectPtr<USceneComponent> GhostRoot; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> GhostMat; int32 GhostKey = -1;
};
