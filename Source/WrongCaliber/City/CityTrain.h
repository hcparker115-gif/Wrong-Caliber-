// The 4:15. An engine and two wagons that hang on the stern, go out for scrap by themselves and come back when they feel like it, which is usually on time.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
class AWCCity; class USceneComponent; class UStaticMeshComponent;

struct FCityTrain
{
	enum EState : uint8 { Rest, Down, Going, Taking, Home, Lining, Hoist }; EState S = Rest; bool bOn = false; static constexpr int32 Most = 3; static constexpr float Range = 14000;
	void Setup(AWCCity* InCity); void Advance(float Dt); bool Send(FString* Why = nullptr); void Recall(); void Snap();      // Recall: come back. Snap: it is back, no questions
	bool Out() const { return S != Rest; } int32 Within() const; bool Hits(const FVector2D& World, float Z, float Grow = 24) const; FVector At() const { return Car[0].P; } FVector Tail() const { return Car[2].P; } FVector Quarry() const { return bTaken ? TakeAt : Prey.P; } bool Hauling() const { return bTaken && T > 1; } FString Says() const; int32 Aboard() const { return Cargo.Num(); } static FVector2D Lever() { return FVector2D(-2290, -966); }
	void Owed(TArray<int32>& Kinds, int32& Scrap) const;      // what is on the wagons and not yet home
	int32 Trips = 0, Fetched = 0, Winched = 0;
private:
	struct FCar { USceneComponent* Part = nullptr; FVector P = FVector::ZeroVector; float Yaw = 0, Pitch = 0; }; FCar Car[3]; USceneComponent* Davit[2] = {}; USceneComponent* Claw = nullptr; UStaticMeshComponent* Rope[2] = {}; UStaticMeshComponent* Cable = nullptr;
	struct FCargo { int32 Kind = 0; UStaticMeshComponent* Part = nullptr; bool bScrap = false; }; TArray<FCargo> Cargo;      // Kind as in FCityLoot
	struct FPrey { int32 Loot = -1, Find = -1; FVector P = FVector::ZeroVector; }; FPrey Prey; TArray<int32> NoLoot, NoFind;
	static constexpr double C = 200; static constexpr int32 W = 156, H = 156; TArray<uint8> Shut; TArray<float> Far; TArray<int32> From; TArray<FVector2D> Way; int32 Leg = 0; TArray<FVector2D> Trail;
	FVector2D O = FVector2D::ZeroVector; int32 Cell(const FVector2D& P) const; FVector2D Mid(int32 i) const; void Map(); void Flood(const FVector2D& A); int32 Near(const FVector2D& P, double R) const; bool Clear(const FVector2D& A, const FVector2D& B) const; bool Path(int32 To); bool Pick(); void Roll(const FVector2D& To, float Dt, float Top); void Place(int32 i, const FVector& P, float Yaw, float Pitch = 0); void Follow(float Dt); void Unload(); void Take(float Dt); static FVector Berth(int32 i); void Ropes(bool bShow);
	AWCCity* City = nullptr; float T = 0, V = 0, Think = 0, Still = 0, Bite = 0, Lean = 0, Calls = 0; FVector2D Was = FVector2D::ZeroVector; FVector Fr[3]; float FrYaw[3] = {}; FVector TakeAt = FVector::ZeroVector; bool bTaken = false;
};
