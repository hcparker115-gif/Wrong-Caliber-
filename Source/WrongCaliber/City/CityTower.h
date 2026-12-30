// A room with a view: the bridge tower and its survey mast. Comes in four lifts, stands on the control house, and is the first thing on this ship with an upstairs.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
class AWCCity; class USceneComponent; class UStaticMeshComponent; class USpotLightComponent;

struct FCityTower
{
	static constexpr float Walk = 320, Mast = 900, Helm = 786; static constexpr int32 Lifts = 4;      // heights above the deck. From the art: Docs/BRIDGE13-KIT.md
	struct FSolid { FVector C, H; };                       // local to the control house, height above the deck
	float T = -1; bool bOn = false; int32 Down = 0;        // how far the delivery is; finished; how many lifts have landed

	void Setup(AWCCity* InCity) { City = InCity; } bool Busy() const { return T >= 0; } bool Any() const { return Down > 0 || Busy(); }
	bool Room(FString* Why); void Begin(); void Advance(float Dt); const TArray<FSolid>& Solids() const { return Down > 1 ? Hard : None; }
	bool Under(const FCityBlock& B) const;                 // would the gallery be above this?
	bool OnFloor(const FVector2D& Q) const; bool Up(const FVector& L) const;      // both on the ship: a spot on the gallery; somebody standing on it
	bool Stops(const FVector2D& A, const FVector2D& B, float Z) const;      // a step from A to B, Z above the deck
	float LampYaw(int32 i) const { return Lamp[i].Yaw; }
private:
	void Land(int32 k); USceneComponent* Pin(USceneComponent* P, const FVector& At);
	struct FLamp { USceneComponent* Yoke = nullptr; float Yaw = 0, Tilt = -6; int32 Prey = -1; }; FLamp Lamp[2];
	AWCCity* City = nullptr; TArray<FSolid> Hard, None; USceneComponent* Root = nullptr; USceneComponent* Dish = nullptr; USceneComponent* Flag = nullptr; TArray<USceneComponent*> Lifters; TArray<UStaticMeshComponent*> Fans; float Clock = 0, LookIn = 0;
};
