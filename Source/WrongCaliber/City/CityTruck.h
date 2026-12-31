// The truck in the garage. Put together from named parts, so that one day somebody can choose them. No part of it knows whose truck it is.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
class AWCCity; class USceneComponent; class UStaticMeshComponent;

struct FTruckPart { const TCHAR* Mesh; const TCHAR* Name; float A, B; };       // what A and B mean depends on the shelf it is from

struct FCityTruck
{
	uint8 Frame = 0, Cab = 0, Motor = 0, Bed = 0, Wheel = 0, Blade = 0;
	static const FTruckPart Frames[3], Cabs[3], Motors[3], Beds[4], Tyres[5], Blades[2];
	static constexpr float Reach = 256, Tail = 246, HalfW = 107, Gauge = 87, WheelR = 36, Up = 62;
	float FrontX() const { return 111; } float BackX() const { return Frame == 0 ? -124.f : Frame == 1 ? -144.f : -195.f; } float Base() const { return FrontX() - BackX(); }
	float Top() const { return Frames[Frame].A * Motors[Motor].A; } float Fast() const { return Top() * 1.75f; } float Pull() const { return Motors[Motor].B; } float Turn() const { return Frames[Frame].B; }
	double Most() const { return Beds[Bed].A; } double In() const { double n = 0; for (double v : Load) n += v; return n; } float Bite() const { return Blades[Blade].A; }

	FCityLot Load{InPlace, 0.}; bool bLow = false; float Arm = 0, Tip = 0, Scraped = 0; double Dug = 0; int32 Digs = 0;       // Arm: 0 carried high, 1 on the ground
	void Build(AActor* Owner, USceneComponent* Root); double Scrape(AWCField* F, const FVector& P, float Yaw, float Went);     // digs what is under the blade; returns rounds taken
	double Empty(AWCCity* C, float Dt); void Spill(AWCField* F, const FVector2D& P); void Show(float Dt, float Steer, float Spin, int32 Drums, int32 Crates, bool bTip);
	FVector Lip() const { return FVector(228, 0, 60 + 34 * (1 - Arm)); } FVector Heap() const { return FVector(-118, 0, 112); } FVector Seat() const { return FVector(72, -31, 163.5); }
private:
	AActor* Mine = nullptr; USceneComponent *BedPin = nullptr, *BladePin = nullptr; TArray<USceneComponent*> Hubs; TArray<UStaticMeshComponent*> Parts, Goods, Mound; UStaticMeshComponent* Column = nullptr; uint32 Built = 0; USceneComponent* Hang = nullptr;
	uint32 Key() const { return 1u + Frame + Cab * 4u + Motor * 16u + Bed * 64u + Wheel * 512u + Blade * 4096u; } void Rebuild();
};
