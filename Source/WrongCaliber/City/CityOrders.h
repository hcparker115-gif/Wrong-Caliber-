// The courier trades new parts for goods. Pick an order at the board, fill the crates, pull the lever, open what comes back.
#pragma once
#include "CoreMinimal.h"
#include "Rules/WCRules.h"
class AWCCity; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UTextRenderComponent; class USceneComponent;

enum class ECityOrder : uint8 { FirstLine, FullCircle, Business, Opinion, Taste, Corner, ShipA, ShipB, Mouth, Lanes, Savings, Finders, WideA, WideB, Quad, Twin, View, Works, Upstairs, Middle, Count };
struct FCityWant { wc::Round R = wc::Round::Count; double N = 0; bool bParts = false; };      // a caliber, or salvaged parts by the crate
struct FCityOrderDef { const TCHAR* Name; const TCHAR* Gets; const TCHAR* Sub; TArray<FCityWant> Wants; ECityOrder After = ECityOrder::Count; };

struct FCityOrders
{
	static constexpr double DockY = -250; static inline double DockX = -740, BoardX = -930;                          // inside the ring, on the port side
	enum EFlight : uint8 { Idle, Out, Away, Back, Landed };
	EFlight Flight = Idle; float Eta = 0; ECityOrder Sent = ECityOrder::Count;
	bool Done[int(ECityOrder::Count)] = {}; double Load[int(ECityOrder::Count)][3] = {}; int32 At = 0, Parts = 0; bool bSeen = false;

	void Setup(AWCCity* InCity, wc::Round Own); void Advance(float Dt); void Next();
	const FCityOrderDef& Def(int32 o) const { return Defs[o]; } const FCityOrderDef& Now() const { return Defs[At]; } bool Open(int32 o) const; bool AllDone() const { for (bool b : Done) if (!b) return false; return true; }
	double Need(wc::Round R) const; double Give(wc::Round R, double N); bool GiveParts(); bool WantsParts() const; bool Full() const; bool Pull(FString* Why = nullptr);
	void Touch() { bDirty = true; } void PlaceBox();
	void Landing(); void Gone(); bool OpenBox(); FString Line(int32 k) const; bool Busy() const { return Flight != Idle; }
	int32 Shipped = 0;
private:
	void Show(); void Crates(); AWCCity* City = nullptr; TArray<FCityOrderDef> Defs; bool bDirty = true; float LeverA = 0, LidA = 0;
	UStaticMeshComponent* Lever = nullptr; UStaticMeshComponent* Box = nullptr; UStaticMeshComponent* Crate[3] = {}; UStaticMeshComponent* Lid[3] = {}; UStaticMeshComponent* Cargo[3] = {}; UInstancedStaticMeshComponent* Heap[3] = {}; wc::Round HeapR[3] = {wc::Round::Count, wc::Round::Count, wc::Round::Count}; int32 HeapN[3] = {}; USceneComponent* Root = nullptr; UTextRenderComponent* Text[6] = {}; UTextRenderComponent* Tag[3] = {};
};
