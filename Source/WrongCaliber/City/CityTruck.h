// The truck in the garage. Put together from named parts, so that one day somebody can choose them. No part of it knows whose truck it is.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
class AWCCity; class USceneComponent; class UStaticMeshComponent;

struct FTruckPart { const TCHAR* Mesh; const TCHAR* Name; float A, B, Mass, Steel, Cash; bool bFound; const TCHAR* Does; };       // what A and B mean depends on the shelf it is from. bFound: nobody sells it

struct FCityTruck
{
	uint8 Frame = 0, Cab = 0, Motor = 0, Bed = 0, Wheel = 0, Blade = 0;
	enum { Shelves = 6 }; enum EExtra : uint8 { Winch, Lamps, Roof, Cans, Snorkel, Skirts, Buffer, Plates, Gun, Extras };
	static const FTruckPart More[Extras]; static const FTruckPart& Part(int32 Shelf, int32 i); static int32 Kinds(int32 Shelf); static const TCHAR* ShelfName(int32 Shelf); uint8& On(int32 Shelf) { uint8* Q[] = {&Frame, &Cab, &Motor, &Bed, &Wheel, &Blade}; return *Q[Shelf]; } uint8 On(int32 Shelf) const { return const_cast<FCityTruck*>(this)->On(Shelf); }
	uint8 Own[Shelves] = {1, 1, 1, 1, 1, 1}; uint16 OwnX = 0, Fit = 0; bool Has(int32 Shelf, int32 i) const { return Own[Shelf] >> i & 1; } bool HasX(int32 x) const { return OwnX >> x & 1; } bool Got(EExtra x) const { return Fit >> x & 1; }
	// A find is a number: shelf times eight and the part, or 64 and the extra. 128 and up are for the ship, and only the drawn towns have them.
	static const FTruckPart Rare[15]; static const FTruckPart& Find(int32 k) { return k >= 128 ? Rare[FMath::Min(k - 128, 14)] : k >= 64 ? More[k - 64] : Part(k / 8, k % 8); } bool Knows(int32 k) const { return k >= 128 ? false : k >= 64 ? HasX(k - 64) : Has(k / 8, k % 8); } void Learn(int32 k) { if (k >= 128) return; if (k >= 64) OwnX |= 1 << (k - 64); else Own[k / 8] |= 1 << (k % 8); }
	float HP = 100; bool bWreck = false; double Steel = 0, Drives = 0; TArray<int32> Finds; double Weighs() const { return Steel + Drives * 2 + Finds.Num() * 12; } float HoldMax() const { return Beds[Bed].B + (Got(Roof) ? 80 : 0); } int32 CrateMax() const { return Got(Roof) ? 3 : 2; } int32 DrumMax() const { return Got(Cans) ? 2 : 1; }
	float Mass() const; float Guard() const; float Soft() const { return FMath::Min(1.f, Tyres[Wheel].A + (Got(Snorkel) ? .16f : 0.f)); } float Climbs() const { return 150 + (Got(Winch) ? 50 : 0) + (Wheel == 4 ? 70 : 0); }
	float ShotIn = 0, GunYaw = 0; int32 GunMag = 0; double Shots = 0; void Shoot(float Dt, class AWCCityMode* GM, const FTransform& At, bool bHold);       // the little gun on the roof looks after itself, on 7.62 out of the tray
	static const FTruckPart Frames[3], Cabs[3], Motors[3], Beds[4], Tyres[5], Blades[2];
	static constexpr float Reach = 256, Tail = 246, HalfW = 107, Gauge = 87, WheelR = 36, Up = 62;
	float FrontX() const { return 111; } float BackX() const { return Frame == 0 ? -124.f : Frame == 1 ? -144.f : -195.f; } float Base() const { return FrontX() - BackX(); }
	float Top() const; float Fast() const { return Top() * 1.75f; } float Pull() const { return Motors[Motor].B; } float Turn() const { return Frames[Frame].B * Tyres[Wheel].B; }
	double Most() const { return Beds[Bed].A; } double In() const { double n = 0; for (double v : Load) n += v; return n; } float Bite() const { return Blades[Blade].A; }

	FCityLot Load{InPlace, 0.}; bool bLow = false; float Arm = 0, Tip = 0, Scraped = 0; double Dug = 0; int32 Digs = 0;       // Arm: 0 carried high, 1 on the ground
	void Build(AActor* Owner, USceneComponent* Root); double Scrape(AWCField* F, const FVector& P, float Yaw, float Went);     // digs what is under the blade; returns rounds taken
	double Empty(AWCCity* C, float Dt); void Spill(AWCField* F, const FVector2D& P); void Show(float Dt, float Steer, float Spin, int32 Drums, int32 Crates, bool bTip);
	FVector Lip() const { return FVector(228, 0, 60 + 34 * (1 - Arm)); } FVector Heap() const { return FVector(-118, 0, 112); } FVector Seat() const { return FVector(72, -31, 163.5); }
private:
	AActor* Mine = nullptr; USceneComponent *BedPin = nullptr, *BladePin = nullptr; TArray<USceneComponent*> Hubs; TArray<UStaticMeshComponent*> Parts, Goods, Mound; UStaticMeshComponent* Column = nullptr; USceneComponent *GunPin = nullptr, *GunTip = nullptr; uint32 Built = 0; USceneComponent* Hang = nullptr;
	uint32 Key() const { return 1u + Frame + Cab * 4u + Motor * 16u + Bed * 64u + Wheel * 512u + Blade * 4096u + (uint32(Fit) << 14); } void Rebuild();
};
