// Belts the player lays, on a one-metre grid. Rounds travel in handfuls: every handful on screen is really there and arrives somewhere.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
#include "Game/WCAssets.h"
class AWCCity; class UTextRenderComponent; class UInstancedStaticMeshComponent; class UStaticMeshComponent; class UMaterialInstanceDynamic; class UMaterialInterface;

struct FLineLot { float S = 0; wc::Round R = wc::Round::Count; float N = 0; uint32 Seed = 0; int32 Slot[7] = {-1, -1, -1, -1, -1, -1, -1}; uint8 V = 0; };      // V: what the press did to it, or for junk, which sort of salvage
struct FLineCell
{
	enum EKind : uint8 { None, Belt, Edge }; EKind K = None; int8 In = 0, Out = 0; TArray<FLineLot> Lots, Inner; TArray<FLineLot>& Lane(int32 k) { return k ? Inner : Lots; }                  // front one first. Inner is the edge belt's second lane
	bool bPicker = false; wc::Round Pick = wc::Round::R9mm; int8 Side = 1; float Cool = 0, Head = 0; int32 Picked = 0; float Stall = 0, Stall2 = 0; bool bStuck = false;
	bool Turns() const { return In != Out; } float Bend(float Off) const { return (In + 1 & 3) == Out ? 50 - Off : 50 + Off; } float Len(float Off = 0) const { return Turns() ? Bend(Off) * PI / 2 : 100.f; }
};

struct FCityLine
{
	static constexpr int32 NX = 48, NY = 31, Cells = NX * NY; static constexpr float Gap = 25, Speed = 100, Lot = 20, Tread = 44;
	TArray<FLineCell> C; FCityLine() { C.SetNum(Cells); } int32 Version = 0; int32 EdgeKind = 0; bool bOwn = false, bTwin = false; int32 LaneOf[8] = {}; float Off(const FLineCell& Q, int32 k) const { return bTwin && Q.K == FLineCell::Edge ? (k ? 22.f : -22.f) : 0.f; } void Double();                    // 0 none, 1 starboard lane, 2 all the way round
	void Setup(AWCCity* InCity); void Advance(float Dt); void Draw(FWCInstPool* Pools, const FTransform& World, float Dt);

	static int32 At(const FVector2D& P) { const int32 x = FMath::FloorToInt32((P.X + 2400) / 100), y = FMath::FloorToInt32((P.Y + 1550) / 100); return x < 0 || y < 0 || x >= NX || y >= NY ? -1 : y * NX + x; }
	static FVector2D Mid(int32 i) { return FVector2D(-2350 + 100 * (i % NX), -1500 + 100 * (i / NX)); }
	static FVector2D Dir(int32 d) { static const FVector2D D[] = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}}; return D[d & 3]; }
	static int32 Next(int32 i, int32 d) { const int32 x = i % NX + (d == 0) - (d == 2), y = i / NX + (d == 1) - (d == 3); return x < 0 || y < 0 || x >= NX || y >= NY ? -1 : y * NX + x; }
	static int32 Outlet(int32 k);       // where the depot lets mixed rounds out, one on each side
	bool Is(int32 i) const { return i >= 0 && i < Cells && C[i].K != FLineCell::None; } float Top(const FVector2D& P) const { const int32 i = At(P); return Is(i) ? Tread + 3 : 0; }

	// ---- laying. A path runs one way, then the other; where it meets a belt it joins it.
	TArray<int32> Path(int32 From, int32 To, bool bYFirst) const; bool Can(const TArray<int32>& P, FString* Why = nullptr, bool bEdge = false) const; int32 Cost(const TArray<int32>& P) const; void Lay(const TArray<int32>& P, int32 Single, bool bEdge = false); int32 TakeRun(int32 i); bool Take(int32 i, bool* bPicker = nullptr);
	bool OnThing(int32 i) const; bool Live() const { for (int32 k = 0; k < 2; ++k) if (const int32 i = Outlet(k); Is(i) && C[i].K == FLineCell::Belt && !C[i].bStuck) return true; return false; }
	bool CanPick(int32 i, FString* Why = nullptr) const; void PutPicker(int32 i, wc::Round R, int32 Side); void SetEdge(int32 Kind); void Join(); void Splice(); bool Skirt(int32 i);
	void Ghost(const TArray<int32>& P, int32 Single, bool bOk, UMaterialInstanceDynamic* M); void NoGhost();

	// ---- the rim
	bool Pour(int32 i, wc::Round R, float N, int32 V = 0); int32 EdgeNear(const FVector2D& Gun, FVector2D* From = nullptr, float* Yaw = nullptr) const; float Tap(int32 i, wc::Round R, int32 V = 0); int32 OnEdge(wc::Round R, int32 V = 0) const { return Riding[int(R)][V]; }
	double Moved = 0; int32 Pickers() const { int32 n = 0; for (auto& c : C) n += c.bPicker; return n; } int32 Belts() const { int32 n = 0; for (auto& c : C) n += c.K == FLineCell::Belt; return n; }
	FVector Spot(const FLineCell& Q, int32 i, float S, FVector2D* Way = nullptr, float Off = 0) const;
private:
	bool Enter(int32 i, int32 From, FLineLot& L, int32 k); bool Send(int32 i, int32 d, FLineLot& L, int32 k = 0); void Show();
	AWCCity* City = nullptr; int32 Shown = -1, Riding[8][4] = {}; uint32 Count = 1; FRandomStream Rng{41};
	enum { Straight, StraightTop, Left, LeftTop, Right, RightTop, End, Side, SideTop, Corner, CornerTop, Post, Heads, Lens, Twin, TwinA, TwinB, TwinR, TwinRA, TwinRB, TwinL, TwinLA, TwinLB, Kinds }; UInstancedStaticMeshComponent* Set[Kinds] = {}; UInstancedStaticMeshComponent* Pale[3] = {}; TArray<FTransform> HeadT; TArray<int32> HeadI; TArray<UTextRenderComponent*> Names;
};
