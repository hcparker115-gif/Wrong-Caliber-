// Upstairs: a second row of guns above the outer walk, fed by bucket lifts from the edge belt, and the street that has grown between the plots.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
#include "City/CityTower.h"
#include "Rules/WCRules.h"
#include "Game/WCAssets.h"
class AWCCity; class USceneComponent; class UStaticMeshComponent; class UInstancedStaticMeshComponent;

struct FCityUpstairs
{
	static constexpr float Walk = 330, Seat = 331, Mid = 1500, In = 1405, Out = 1595, End = 1800, GunHalf = 36, GunHigh = 190; static constexpr int32 Sections = 8, Seats = 32, Hoists = 4;      // from the art: Docs/UPSTAIRS15-KIT.md
	float T = -1; bool bOn = false; int32 Down = 0;        // how far the delivery is; finished; how many sections have landed

	void Setup(AWCCity* InCity) { City = InCity; } bool Busy() const { return T >= 0; } bool Any() const { return Down > 0 || Busy(); }
	bool Room(FString* Why) const; void Begin(); void Advance(float Dt); void Finish();      // Finish: all of it, now
	// ---- where things are. Sections 0 to 3 run forward along starboard, 4 to 7 along port
	static float Side(int32 k) { return k < 4 ? 1.f : -1.f; } static FVector2D On(int32 k, double X, double Y) { const float s = Side(k); return FVector2D(-1350 + 900 * (k % 4) + s * X, s * (Mid + Y)); }      // the art's frame to the ship's
	static FVector2D SeatAt(int32 s) { static const float X[] = {-337.5f, -200, 200, 337.5f}; return On(s / 4, X[s % 4], 25); } static float SeatYaw(int32 s) { return 90 * Side(s / 4); }
	static FVector2D HoistAt(int32 h) { return On(HoistIn(h), 200, -200); } static int32 HoistIn(int32 h) { return h < 2 ? h + 1 : h + 3; } static FVector2D FootAt(int32 k) { return On(k, 0, -80); }
	bool Stood(int32 s) const { return s >= 0 && s / 4 < Down; } int32 SeatNear(const FVector2D& Q, double Far) const; int32 GunOn(int32 Seat) const;
	// ---- standing on it, and under it
	bool OnFloor(const FVector2D& Q) const; bool Up(const FVector& L) const; bool Stops(const FVector2D& A, const FVector2D& B, float Z) const; bool Post(const FVector2D& Q, float Up) const;
	bool Blocks(const FCityBlock& B, float High, FString* Why = nullptr, bool bEdge = false) const;      // legs, lifts and headroom for something on deck
	// ---- feeding
	bool Bare(int32 Cell) const; bool Runs(int32 h) const; int32 HoistOf(int32 Seat) const; int32 Wants(wc::Round R, int32 V = 0) const; void Draw(FWCInstPool* Pools, const FTransform& W); int32 Riding() const { return Rides.Num(); }
	double Lifted = 0;
	// ---- Breakwater Row
	struct FDecor { FCityBlock B; TArray<USceneComponent*> Parts; bool bShown = true, bSoft = false; }; TArray<FDecor> Decor; int32 Letters = -1; double Rent = 0; static constexpr double RentMax = 400; int32 Shops() const; void Row(); bool AtLetters(const FVector2D& Q) const; bool Reads(const FVector& E, const FVector& D) const;
private:
	void Land(int32 k); void Build(int32 k); void Clear(); void Dig(float Dt); FVector Along(int32 h, int32 Seat, double S, bool* bEnd = nullptr) const; USceneComponent* Pin(USceneComponent* P, const FVector& At, float Yaw = 0);
	struct FRide { wc::Round R; float N; int32 Hoist, Seat; double S = 0; uint32 Seed = 0; int32 V = 0; int32 Slot[5] = {-1, -1, -1, -1, -1}; }; TArray<FRide> Rides; float Cool[Hoists] = {};
	AWCCity* City = nullptr; TArray<FCityTower::FSolid> Hard; TArray<USceneComponent*> Lifters; TArray<UStaticMeshComponent*> Fans; UInstancedStaticMeshComponent* Buckets = nullptr; double Run = 0; int32 RowKey = -1; uint32 Count = 1;
};
