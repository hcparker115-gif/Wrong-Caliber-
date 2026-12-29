// Tracers, muzzle flashes, dust, blood and spent brass, all simulated here in small fixed budgets. Also the sound front door.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/WCRules.h"
#include "Game/WCAssets.h"
#include "WCFx.generated.h"
class USoundAttenuation; class UInstancedStaticMeshComponent; class UPointLightComponent; class UAudioComponent;

UCLASS()
class AWCFx : public AActor
{
	GENERATED_BODY()
public:
	AWCFx();
	virtual void BeginPlay() override;
	void Advance(float Dt);
	void Tracer(const FVector& From, const FVector& To, const FLinearColor& Color, float Width = 2.5f, float Speed = 32000);
	void Beam(const FVector& From, const FVector& To, const FLinearColor& Color, float Width, float Seconds);
	void Flash(const FVector& At, const FVector& Dir, float Size, bool bLight = false);
	void Puff(const FVector& At, const FVector& Vel, float Size, float Life, const FLinearColor& Color);
	void Blood(const FVector& At, const FVector& Dir);
	void Dust(const FVector& At, float Size);
	void Explosion(const FVector& At, float Size);
	void Casing(wc::Round R, const FVector& At, const FVector& Vel, float Floor = -1);     // Floor: height it lands at, if not the yard
	// Picks one of Name_01.._NN at random. Repeats inside MinGap are dropped so forty guns stay a mix, not a wall of noise.
	void Play(const TCHAR* Name, int32 Variants, const FVector& At, float Volume = 1, float MinGap = .04f, float Radius = 6000);
	void PlayUI(const TCHAR* Name, float Volume = 1, float MinGap = .05f);
	UAudioComponent* Loop(const TCHAR* Name, const FVector& At, float Volume, float Radius);
	static float MasterVolume;

private:
	struct FTracer { FVector A, B; float T, Dur, W; FLinearColor C; bool bBeam; int32 Slot = -1; };
	struct FFlash { FVector P; FQuat Q; float T, Size; int32 Slot = -1, Slot2 = -1; };
	struct FPuff { FVector P, V; float T, Life, Size, Spin; FLinearColor C; int32 Slot = -1; };
	struct FCase { wc::Round R; FVector P, V; float T; FRotator Rot, Spin; int32 Slot = -1; float Floor = -1; };
	TArray<FTracer> Tracers; TArray<FFlash> Flashes; TArray<FPuff> Puffs; TArray<FCase> Cases;
	FWCInstPool TracerPool, FlashPool, PuffPool, CasePools[8];
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Keep;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lights; TArray<float> LightLeft; int32 NextLight = 0;
	UPROPERTY() TMap<int32, TObjectPtr<USoundAttenuation>> Falloff;
	TMap<FName, double> LastPlayed;
	USoundAttenuation* FalloffFor(float Radius);
};
