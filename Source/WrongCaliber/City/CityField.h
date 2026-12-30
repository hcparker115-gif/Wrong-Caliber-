// The ground: a sheet of mixed ammunition that really is driven away. One cell is a square metre, one centimetre of height is one round.
// Always mixed. What changes is depth: the deeper it was buried, the heavier it is.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/WCRules.h"
#include "CityField.generated.h"
class UProceduralMeshComponent; class UInstancedStaticMeshComponent;

// A box standing on the ground that nothing drives through.
struct FCityBlock { FVector2D C, Half; float Yaw = 0, High = 900; };
bool CityOverlap(const FCityBlock& A, const FCityBlock& B);
FVector2D CityTurn(const FVector2D& V, float Deg);

using FCityLot = TStaticArray<double, wc::kRounds>;       // rounds of each caliber

UCLASS()
class AWCField : public AActor
{
	GENERATED_BODY()
public:
	AWCField();
	static constexpr int32 NX = 400, NY = 200, Chunk = 25, CX = NX / Chunk, CY = NY / Chunk; static constexpr float Cell = 100, X0 = -6000, Y0 = -10000;
	static constexpr float Tall = 170;                                   // nothing walks through ammunition deeper than this
	void Fill(TFunctionRef<float(float, float)> Shape);                  // height wanted at each spot, in world centimetres
	void Advance(float Dt, const FVector& Eye);
	bool In(int32 x, int32 y) const { return x >= 0 && y >= 0 && x < NX && y < NY; }
	static int32 IX(double X) { return FMath::FloorToInt32((X - X0) / Cell); } static int32 IY(double Y) { return FMath::FloorToInt32((Y - Y0) / Cell); }
	static FVector2D Mid(int32 x, int32 y) { return FVector2D(X0 + (x + .5f) * Cell, Y0 + (y + .5f) * Cell); }
	float Raw(int32 x, int32 y) const { return In(x, y) ? H[y * NX + x] : 40; }
	float HeightAt(double X, double Y) const;                            // smooth
	float DriveAt(double X, double Y) const;                             // the same, for wheels and feet: a little sunk in
	double Take(int32 x, int32 y, float Most, FCityLot* Out);            // removes from the top; Out gets what it was. Returns how much
	void Pour(int32 x, int32 y, float Much);                             // pushed aside, not lost
	void Settle(int32 x0, int32 y0, int32 x1, int32 y1);                 // steep edges slump
	bool Trace(const FVector& From, const FVector& Dir, float Range, FVector& Hit) const;     // ammo or bare ground
	int64 Total() const; double Taken = 0; void Keep(FArchive& A);
	static const float Mixes[2][3][wc::kRounds]; static inline int32 Town = 0; static const float* Mix(int32 L) { return Mixes[Town][L]; }      // 0 the first street, 1 the Boulevard
private:
	int32 LayerOf(int32 i) const; void Touch(int32 x, int32 y); void Redraw(int32 c);
	TArray<float> H, Top; TArray<uint8> Dirty; float Since = 0;
	struct FClump { FVector2f At; float Yaw, Size; int8 Shown = -1; float Z = -1e9f; }; TArray<TArray<FClump>> Clumps;
	UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Sheets; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Sets;      // three per chunk
};
