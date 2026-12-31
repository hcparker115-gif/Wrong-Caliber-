// Visitors to a city that will not stay put: they cross the ammunition, climb the sides, and head for the control house.
// Plain arrays, no actor each. Drawn as instances whose walk is played by the material, like the old horde.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CityMobs.generated.h"
class AWCCity; class AWCField; class UInstancedStaticMeshComponent;

struct FCityHit { FVector Point; bool bHead = false, bKilled = false; int32 I = -1; };

UCLASS()
class AWCMobs : public AActor
{
	GENERATED_BODY()
public:
	AWCMobs();
	virtual void BeginPlay() override;
	void Setup(AWCCity* InCity, AWCField* InField);
	void Advance(float Dt, double WorldTime);
	void Draw(const FVector& Eye = FVector(0, 0, -1e6));

	static constexpr int32 Max = 720, Variants = 4, Kits_ = 2, Looks = 12, Sorts = Variants + Kits_ + Looks, Each = Max / Variants, Few = 72, GX = 180, GY = 180; static constexpr float Cell = 200, Body = 30;
	enum EState : uint8 { Free, Walk, Climb, Deck, HitWall, HitHouse, HitPlayer, Thrown, Dying };

	bool Live(int32 i) const { return i >= 0 && i < Max && M[i].S >= Walk && M[i].S <= HitPlayer; } int32 Alive() const { return NumAlive; } int32 Aboard() const { return NumAboard; }
	bool Awake(int32 i) const { return Live(i) && !M[i].bSleep; }
	FVector Chest(int32 i) const { return M[i].P + FVector(0, 0, 118 * M[i].Scale); } FVector At(int32 i) const { return M[i].P; }
	int32 Find(const FVector& Eye, float Range, float Seed, TFunctionRef<bool(const FVector&)> Clear) const;
	int32 HitRay(const FVector& From, const FVector& Dir, int32 MaxHits, float Dmg, TArray<FCityHit>& Out, float Extra); int32 CountRay(const FVector& Eye, const FVector& Dir, float Extra, float Range) const;
	int32 HitArea(const FVector& At, float Radius, float Dmg, int32 MaxHits); int32 Nearest(const FVector& P, float Radius, const TArray<int32>& Skip) const; bool Damage(int32 i, float Dmg, const FVector& From);
	// what treated rounds do to them. Punch goes through whatever they are wearing and leaves it in pieces
	bool Punch(int32 i, float Dmg, const FVector& From); void Slow(int32 i, float Sec, float To); void Tag(int32 i, float Sec, int32 Open); void Shove(int32 i, const FVector2D& Way, float Far); void LetGo(int32 i); void Lure(const FVector& P, float Sec, int32 Most = 8); bool OnFoot(int32 i) const { return Live(i) && M[i].S == Walk; } void PutBack(int32 i, const FVector2D& P); int32 Kit(int32 i) const { return Live(i) ? M[i].Kit : 0; } float Plate(int32 i) const { return Live(i) ? M[i].Plate : 0; } bool Tagged(int32 i) const { return Live(i) && M[i].TagT > Now; } bool Lured(int32 i) const { return Live(i) && M[i].LureT > Now; } float Kits = 0; bool Wear(int32 i, int32 Kit);
	void Evict(float Radius);                                     // everyone aboard leaves by air
	void Splice();                                                // whoever is on deck moves with their half of it
	void Forget() { bDeckOld = true; for (auto& m : M) if (m.S == HitWall) { m.S = m.L.Z < 415 ? Climb : Deck; m.Prey = -1; } }        // the deck was rearranged

	bool Spawn(const FVector2D& P, bool bRise, bool bSleep = false); void Sleepers(TArray<FVector2D>& Out) const; bool SpawnFar(const FVector& Eye, const FVector& Look); bool SpawnBy(const FVector2D& P);      // SpawnBy: a small thing for a ship whose crew is out
	bool Herd(const FVector2D& P, const FVector2D& Way, float Speed); int32 Herding() const { int32 n = 0; for (auto& m : M) n += m.S == Walk && m.bSleep && !m.Drift.IsNearlyZero(); return n; }      // passing through, minding their own business until somebody makes a noise
	void Pose(int32 Look, const FVector2D& P);                      // one of a kind, half asleep, facing the camera
	bool Out() const; FVector2D Focus() const;                     // the danger follows the player once they are well away from the ship
	 void Clear();
	void Wake(const FVector2D& P, float R); bool Open(const FVector2D& P) const { const int32 c = CellAt(P); return c < 0 || !Shut.IsValidIndex(c) || !Shut[c]; }
	void Rewall(const FVector2D& P);                              // a building came or went
	bool Reach(const FVector2D& P) const { const int32 c = CellAt(P); return c < 0 || Far[c] < 60000; }      // further than the map goes: nobody knows, so yes

	FVector PlayerAt = FVector::ZeroVector; int32 PlayerWhere = 0;       // 0 out of play, 1 on the ground or in the cart, 2 on deck
	TFunction<void(float, const FVector&)> OnBite; TFunction<void(const FVector&)> OnKill; float Tough = 1, Hush = 1; bool bPressure = true; int32 Crushed = 0;
private:
	struct FMob { FVector P = FVector(0, 0, -5000), L = FVector::ZeroVector, Go = FVector::ZeroVector; float Yaw = 0, Speed = 0, HP = 0, Phase = 0, Scale = 1, Since = 0, Next = 0, Rise = 0; int32 Prey = -1; EState S = Free; FVector2D Drift = FVector2D::ZeroVector; bool bSleep = false, bSide = false; uint8 Kit = 0; int8 Open = 0, Rack = -1; int16 Slot = -1; float Stride = 65.2f; float Plate = 0, SlowT = 0, SlowTo = 1, TagT = 0, LureT = 0; };      // Kit: 1 riot gear, 2 swollen. Rack, Slot: which body it has and its place among those, if it is not one of the four everybody has. Stride: how fast that body walks at rate 1
	TArray<FMob> M; TArray<int32> Idle; int32 NumAlive = 0, NumAboard = 0; double Now = 0; FRandomStream Rng;
	int32 CellAt(const FVector2D& P) const { const int32 x = FMath::FloorToInt32((P.X - O.X) / Cell), y = FMath::FloorToInt32((P.Y - O.Y) / Cell); return x < 0 || y < 0 || x >= GX || y >= GY ? -1 : y * GX + x; } FVector2D CellMid(int32 x, int32 y) const { return O + FVector2D((x + .5) * Cell, (y + .5) * Cell); } FVector2D O = FVector2D(1e9, 0); void Aim(bool bNow); void Walls(); void Vanish(int32 i); void Map(); void DeckMap(); void OnGround(FMob& m, int32 i, float Dt); void OnDeck(FMob& m, int32 i, float Dt); void Fall(int32 i, bool bPay); void Crowd(float Dt); FVector2D Route(const FVector2D& From, const FVector2D& To) const;
	TArray<uint8> Solid, Shut; TArray<float> Lift; float Gnd(const FVector2D& P, double Z) const; TArray<uint16> Far; float MapIn = 0; TArray<float> DeckFar; TArray<int16> DeckWall; bool bDeckOld = true; static constexpr int32 DX = 96, DY = 64;
	UPROPERTY() TObjectPtr<AWCCity> City; UPROPERTY() TObjectPtr<AWCField> Field; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Near; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Away; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Face; bool bFace[32] = {};
	TArray<FTransform> Xf[Sorts], Last[Sorts]; TArray<float> Custom[Sorts]; bool bWas[Sorts] = {}; TArray<int32> Rail[Kits_ + Looks]; static constexpr int32 Room(int32 v) { return v < Variants + Kits_ ? Each : Few; } void Hire(FMob& m, bool bRun); FVector LureAt = FVector::ZeroVector; float Pace(const FMob& m) const { return Now < m.SlowT ? m.SlowTo : 1; } void Undress(FMob& m) { if (m.Slot >= 0) Rail[m.Rack].Add(m.Slot); m.Slot = -1; m.Rack = -1; m.Stride = 65.2f; }
};
