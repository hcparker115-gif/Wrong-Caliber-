// The salvage crane. It jacks itself up on its own legs, runs along the ship, slides a boom out over either side and lifts what is standing there: wrecks, and whole small buildings.
#pragma once
#include "CoreMinimal.h"
#include "City/CityField.h"
class AWCCity; class USceneComponent; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UMaterialInstanceDynamic;
enum class ECityThing : uint8; struct FWCInstPool;

// Something heavy that can be picked up. It keeps its place in this list wherever it goes.
struct FCityFind
{
	enum EState : uint8 { Street, Hooked, Aboard, Falling, Gone }; ECityThing Kind; FVector P = FVector::ZeroVector; float Yaw = 0; int32 Block = -1; EState S = Street;
	USceneComponent* Part = nullptr; USceneComponent* Lens = nullptr; float Up = 0;        // Up: how far the mesh pivot sits above its feet
};

struct FCityCrane
{
	static constexpr float Rail = 700, Rise = 400, Run = 877, Seat = 209, Sling = 100; static inline float X0 = -1300, X1 = 100, Reach = 1800, PostY = 757; static inline int32 Legs = 4; static inline FVector2D LegHalf = FVector2D(24, 12);      // the outriggers have a longer one
	static bool Liftable(ECityThing K); static float PostX(int32 i) { return X0 - 50 + 500 * i; }
	TArray<FCityFind> Finds;
	bool bOn = false, bManned = false; FVector Push = FVector::ZeroVector; float Twist = 0;                 // what the driver wants, in ship directions
	float Up = 0, X = -600, Y = 0, Drop = 0, LoadYaw = 0; FVector V = FVector::ZeroVector; FVector2D Swing = FVector2D::ZeroVector, SwingV = FVector2D::ZeroVector; int32 Load = -1, Near = -1, Squashed = 0, Lifted = 0; FString Why;

	// The bucket head: what is fitted, how far the jaws are open, what is in them, and what waits in the drop hopper.
	static constexpr double BunkMax = 4800; bool bGrab = false, bGiven = false, bAuto = false, bBite = false, bSpill = false; float Jaw = 0, JawTo = 0, SwapT = 0; int32 Bites = 0, Caught = 0, Trip = 0; double Scooped = 0; FCityLot Held{InPlace, 0.}, Bunk{InPlace, 0.}; FVector2D HoleAt = FVector2D::ZeroVector;
	double InGrab() const; double InBunk() const; double GrabMax() const; int32 Fitted() const; bool Wide() const { return Fitted() > 0; } int32 Bin() const; bool OverBin() const; bool CanSwap() const; bool Swap(); void Send(); FString Tell(bool& bWarn); void Heap(FWCInstPool* Pool, const FTransform& W); float Quick() const { return !bGrab ? 1.f : Fitted() > 1 ? 1.75f : 1.3f; }

	void Setup(AWCCity* InCity) { City = InCity; } void Build(); void Strip(); void Advance(float Dt); bool Act();                    // hook on, set down or let go
	bool Out() const { return bOn && (bManned || FMath::Abs(Y) > 560); }                                       // the ship waits for it
	FVector Tip() const { return FVector(X + Swing.X, Y + Swing.Y, Run + 25 + Rise * Ease() - Drop - Seat); }      // the bottom of the hook, on the ship
	float Floor(const FCityBlock& B) const; FString Stuck; float StuckT = 0;      // what the load is up against
	FCityBlock Under() const; float Bottom() const; bool OverDeck() const; bool CanSet(FVector2D* At = nullptr, float* Yaw = nullptr); int32 Aboard(ECityThing K) const; int32 Tiles() const; static int32 RailN() { return FMath::RoundToInt32((X1 - X0) / 100) + 3; } static float TileX(int32 i) { return i == 0 ? X0 - 50 : i == RailN() - 1 ? X1 + 50 : X0 - 100 + 100 * i; } void Scrap(int32 Thing); void Crushed(int32 Block); void Restore(int32 i, FCityFind::EState S, const FVector& P, float Yaw, bool bFlat); void Flatten(int32 i); void Relocate(int32 i, const FVector2D& P, float Yaw);
private:
	bool GrabAct(); void Bite(); void GrabStep(float Dt); FVector Errand(float Dt); void BuildGrab(TFunctionRef<USceneComponent*(USceneComponent*)> Pin); void GiveBin(); void DrawGrab(const FVector& Piv, const FQuat& Lean); float Low() const; FVector2D GrabHalf() const; float AutoT = 0, SpillIn = 0; USceneComponent* GrabPart = nullptr; USceneComponent* JawPin[2] = {}; UStaticMeshComponent* JawMesh[2] = {}; int32 JawShown = -1, HeldSlot[110], BunkSlot[130]; uint8 HeldKind[110] = {}, BunkKind[130] = {};
	float Slack = 0; float Ease() const { return FMath::SmoothStep(0.f, 1.f, Up); } bool Blocked(const FCityBlock& B, float Zb) const; bool CanFold(float At) const; void Hook(int32 i); void Fall(float Dt); void Gates(float Dt); void Draw(float Dt); void Stand(int32 i, const FVector& P, float Yaw); void Wall(int32 i); FVector Half(int32 i) const;
	AWCCity* City = nullptr; float HitIn = 0, FallV = 0, FallFrom = 0, Clank = 0, FoldIn = 0, FoldX = 0; FVector Blend = FVector::ZeroVector; float BlendYaw = 0; int32 Dropping = -1; float Gate[2] = {}; int32 GateI[2] = {-1, -1}; bool bThud = false;
	USceneComponent* Lift = nullptr; USceneComponent* Bridge = nullptr; USceneComponent* Boom = nullptr; USceneComponent* BoomTip = nullptr; TArray<USceneComponent*> Own; USceneComponent* Head = nullptr; USceneComponent* HookPart = nullptr; UInstancedStaticMeshComponent* Rails = nullptr; UStaticMeshComponent* Rope[2] = {}; UStaticMeshComponent* Chain[4] = {}; UStaticMeshComponent* Mark[4] = {}; UMaterialInstanceDynamic* MarkMat = nullptr;
};
