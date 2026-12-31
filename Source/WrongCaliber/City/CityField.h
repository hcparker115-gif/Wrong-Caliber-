// The ground: a sheet of mixed ammunition that really is driven away. One cell is a square metre, one centimetre of height is one round.
// Always mixed. What changes is depth: the deeper it was buried, the heavier it is.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/WCRules.h"
#include "Async/Future.h"
#include "CityField.generated.h"
class UProceduralMeshComponent; class UInstancedStaticMeshComponent; class UStaticMeshComponent;

// A box standing on the ground that nothing drives through.
struct FCityBlock { FVector2D C, Half; float Yaw = 0, High = 900; bool bHollow = false; };       // bHollow: only an outline. What is solid inside it is in CityPlaces, for anything smaller than a ship
bool CityOverlap(const FCityBlock& A, const FCityBlock& B);
FVector2D CityTurn(const FVector2D& V, float Deg);

using FCityLot = TStaticArray<double, wc::kRounds>;       // rounds of each caliber

UCLASS()
class AWCField : public AActor
{
	GENERATED_BODY()
public:
	AWCField();
	// The whole country in square metres. Kept in tiles of 25 x 25. A tile nobody has touched is worked out when somebody asks and thrown away when they leave.
	static constexpr int32 NX = 16000, NY = 16000, Chunk = 25, CX = NX / Chunk, CY = NY / Chunk, View = 13; static constexpr double Cell = 100, X0 = -61000, Y0 = -800000;
	static constexpr double SX0 = -6000, SY0 = -10000; static constexpr int32 SI = 550, SJ = 7900;        // the first street's own corner of it
	static constexpr float Tall = 170;                                   // nothing walks through ammunition deeper than this
	using FShape = float (*)(double, double);
	void Fill(FShape InShape, const FVector2D& Eye);                     // the height of every spot before anybody came. Forgets everything that was dug
	void Advance(float Dt, const FVector& Eye); void Rest(const FVector& Eye);        // Rest: draw all of it now, for a moment when nobody is looking
	TArray<FVector2D> Anchors;                                           // whoever needs the ground under them: every ship, every player. Set each frame
	int32 Loaded() const { return Live.Num(); } int32 Kept() const { return Dug; } void Eaten(TArray<FVector2D>& Out) const { for (int32 t : Live) if (Tiles[t] && Tiles[t]->bDug) Out.Add(FVector2D(X0 + (t % CX + .5) * Chunk * Cell, Y0 + (t / CX + .5) * Chunk * Cell)); } float Slow = 0;
	bool In(int32 x, int32 y) const { return x >= 0 && y >= 0 && x < NX && y < NY; }
	static int32 IX(double X) { return FMath::FloorToInt32((X - X0) / Cell); } static int32 IY(double Y) { return FMath::FloorToInt32((Y - Y0) / Cell); }
	static FVector2D Mid(int32 x, int32 y) { return FVector2D(X0 + (x + .5) * Cell, Y0 + (y + .5) * Cell); }
	float Raw(int32 x, int32 y) const { return In(x, y) ? Need(y / Chunk * CX + x / Chunk).H[y % Chunk * Chunk + x % Chunk] : 40; }
	float HeightAt(double X, double Y) const;                            // smooth
	float DriveAt(double X, double Y) const;                             // the same, for wheels and feet: a little sunk in
	double Take(int32 x, int32 y, float Most, FCityLot* Out);            // removes from the top; Out gets what it was. Returns how much
	void Pour(int32 x, int32 y, float Much);                             // pushed aside, not lost
	void Settle(int32 x0, int32 y0, int32 x1, int32 y1);                 // steep edges slump
	bool Trace(const FVector& From, const FVector& Dir, float Range, FVector& Hit) const;     // ammo or bare ground
	int64 Total() const { return int64(Net); } double Taken = 0;         // Total: against what was here at the start
	 void Keep(FArchive& A);
	static const float Mixes[4][3][wc::kRounds]; static inline int32 Town = 0; static const float* Mix(int32 L, int32 T) { return Mixes[T][L]; } static int32 Rich(const FVector2D& P);      // Town is where the ship is: 0 outside, 1 the Boulevard. Rich is what the ground is like where you ask.
private:
	struct FTile { float H[Chunk * Chunk], Top[Chunk * Chunk]; bool bDug = false; }; mutable TArray<FTile*> Tiles; mutable TArray<int32> Live; int32 Dug = 0; double Net = 0; FShape Wild = nullptr;
	FTile& Need(int32 t) const { FTile* T = Tiles[t]; return T ? *T : Work(t); } FTile& Work(int32 t) const; FTile& Mine(int32 x, int32 y); void Forget();
	int32 LayerOf(int32 x, int32 y) const; void Touch(int32 x, int32 y); void Redraw(int32 s); void Centre(const FVector2D& Eye); void Sweep(); static int32 SlotOf(int32 tx, int32 ty) { return ty % View * View + tx % View; }
	struct FSlot { int32 Tile = -1; uint8 Dirty = 0; }; TArray<FSlot> Slots; FIntPoint Mid0 = FIntPoint(-1, -1); float Since = 0, SweepIn = 5;
	struct FClump { FVector2f At; float Yaw, Size; int8 Shown = -1; float Z = -1e9f; }; TArray<TArray<FClump>> Clumps;
	UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Sheets; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Sets;      // three per slot
	// Everything past the last tile, out to the horizon. Worked out on another thread and swapped in whole.
	struct FFar { TArray<FVector> V, N; TArray<FVector2D> UV; TArray<FLinearColor> C; TArray<int32> I; FVector2D O; FIntPoint At; }; TFuture<TSharedPtr<FFar>> FarJob; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FarSheet; UPROPERTY() TObjectPtr<UStaticMeshComponent> Floor; FIntPoint FarAt = FIntPoint(-1, -1); void Horizon(bool bWait);
	struct FAhead { TArray<int32> T; TArray<FTile*> G; }; TFuture<TSharedPtr<FAhead>> Ahead; void LookAhead(); void Stop(); static FTile* Grow(int32 t, FShape Sh);
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
};
