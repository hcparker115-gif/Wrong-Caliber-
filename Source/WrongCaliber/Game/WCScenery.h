// Ground, light, weather and set dressing. No rules live here.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WCScenery.generated.h"
class UInstancedStaticMeshComponent; class UDirectionalLightComponent; class USkyLightComponent; class UExponentialHeightFogComponent; class UPostProcessComponent; class UProceduralMeshComponent;

UCLASS()
class AWCScenery : public AActor
{
	GENERATED_BODY()
public:
	AWCScenery();
	virtual void BeginPlay() override;
	void ShowWaiting(int64 HordeLeft, int32 Alive);          // the queue on the hill thins out as the counter falls
private:
	void Light(); void Ground(); void Props();
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Waiting;
	TArray<FTransform> WaitSpots; int32 Shown = -1;
};
