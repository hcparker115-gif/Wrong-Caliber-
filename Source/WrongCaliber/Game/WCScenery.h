// Ground, light, weather and set dressing. No rules live here.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WCScenery.generated.h"
class UInstancedStaticMeshComponent; class USpotLightComponent; class UPointLightComponent; class UStaticMeshComponent;

void WCSky(AActor* Owner);                                     // sun, clouds, fog and exposure, shared by both games

UCLASS()
class AWCScenery : public AActor
{
	GENERATED_BODY()
public:
	AWCScenery();
	virtual void BeginPlay() override;
	void ShowWaiting(float Share);                           // distant shapes on the hill: none at first, many once the wall is loud
	void FitWall(int32 First, int32 Count);                  // floodlights stand only where there is wall
	static FVector IssueAt() { return FVector(-1150, -900, 0); }
	void ShowIssue(bool b); void TurnIssue(int32 Chosen, float Dt);     // the three starting kits, on the bench
private:
	void Light(); void Ground(); void Props(); void Issue();
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Waiting;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Floods; UPROPERTY() TArray<TObjectPtr<USpotLightComponent>> FloodLights; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps;
	UPROPERTY() TObjectPtr<USceneComponent> Bench; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Kits; float Lift[3] = {}, Spin = 0; FVector KitAt[3];
	TArray<FTransform> WaitSpots; int32 Shown = 0;
};
