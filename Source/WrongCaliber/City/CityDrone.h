// The Gantry: one lifting drone that lives in a cradle on deck. It knows how to fly, land and find its own way home. Whoever holds the handset says where.
#pragma once
#include "CoreMinimal.h"
#include "Rules/WCRules.h"
class AWCCity; class AActor; class USceneComponent; class UStaticMeshComponent; class UTextRenderComponent; class UMaterialInstanceDynamic;

enum class EDroneHead : uint8 { Grab, Survey, Ammo, Count };

struct FCityDrone
{
	enum EState : uint8 { None, Parked, Starting, Flying, Homing, Landing, Packed } S = None;        // None: nobody has unpacked one. Packed: the cradle is in the kit
	static constexpr float Endure = 170, Refill = 60, Range = 120000, Stand = 8, Climb = 1500; static constexpr int32 Crate = 400;
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector, Push = FVector::ZeroVector; float Yaw = 0, Want = 0, Charge = 1, Rpm = 0, Gear = 1, T = 0; EDroneHead Head = EDroneHead::Grab; int32 Carry = -1; int32 Rounds = 0; wc::Round Kind = wc::Round::Count; float Under = 0;      // Under: what is below it
	bool Out() const { return S == Starting || S == Flying || S == Homing || S == Landing; } bool Flown() const { return S == Starting || S == Flying; } bool Loaded() const { return Carry >= 0 || Rounds > 0; } float High() const { return float(P.Z) - Under; } static const TCHAR* Name(EDroneHead H);
	void Begin(AWCCity* C); int32 Cradle() const; void Give(); bool Start(FString& Why); void Home() { if (S == Flying) S = Homing; else if (S == Starting) S = Landing; } void Swap(); void Advance(float Dt); FVector Pad() const; float PadYaw() const; float Floor(const FVector& Q, bool bHome) const;
	double Turned[4] = {};                                               // how far each rotor has gone round, for whoever wants to check
private:
	AWCCity* City = nullptr; AActor* Body = nullptr; USceneComponent *Root = nullptr, *Drum = nullptr, *Tool = nullptr, *Pan = nullptr; TArray<USceneComponent*> Ducts, Legs, Fans; TArray<UStaticMeshComponent*> Heads[3], Goods; TArray<USceneComponent*> Jaws; TArray<UTextRenderComponent*> Labels; FVector Was = FVector::ZeroVector; FVector2D Lean = FVector2D::ZeroVector; int32 LabelShown = -2; UMaterialInstanceDynamic* Smear = nullptr; float Grip = 0, Hum = 0, Dust = 0;
	void Make(); void Move(float Dt, const FVector& Go, float Top); void Show(float Dt);
};
