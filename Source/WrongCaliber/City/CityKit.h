// What somebody is wearing, what it does for them, and what they are carrying home. Belongs to one player. Knows nothing about ships.
#pragma once
#include "CoreMinimal.h"

struct FCityWear { const TCHAR* Name; const TCHAR* Does; uint8 Stat; float By; };

struct FCityKit
{
	enum { Head, Torso, Arms, Hands, Legs, Feet, Belt, Slots }; enum { Scarf, Respirator, Welder, Hood, Loader, Sets };
	enum { None, Tough, Run, Wade, Carry, Pocket, Quick, Search, Quiet, Mend, Steady, Stats };
	uint8 On[Slots] = {}, Own[Slots] = {1, 1, 1, 1, 1, 1, 1};
	static const FCityWear& Of(int32 Slot, int32 Set); static const TCHAR* SlotName(int32 s); static const TCHAR* SetName(int32 s); static const TCHAR* SetDoes(int32 s); static const TCHAR* StatName(int32 s);
	bool Has(int32 Slot, int32 Set) const { return Own[Slot] >> Set & 1; } int32 Worn(int32 Set) const { int32 n = 0; for (uint8 o : On) n += o == Set; return n; } bool Whole(int32 Set) const { return Worn(Set) >= 5; } int32 Owned() const { int32 n = 0; for (uint8 o : Own) n += FMath::CountBits(uint64(o)); return n; }
	float Sum(int32 Stat) const;                          // a share: .2 is a fifth more, or a fifth less where less is better
	bool Give(int32 Slot, int32 Set);                     // true if it went straight on

	// ---- the bag
	double Steel = 0, Drives = 0; TArray<int32> Finds; int32 Dry = 0, Searches = 0;      // Finds: truck parts, numbered as the truck numbers them. Dry: searches since anything good
	double Weighs() const { return Steel + Drives * 2 + Finds.Num() * 12; } float Most() const { return 40 * (1 + Sum(Carry)); } double Room() const { return FMath::Max(0., Most() - Weighs()); } bool Empty() const { return Weighs() < .5; } void Clear() { Steel = Drives = 0; Finds.Reset(); }
};
// A bag that was dropped, or a wreck's cargo. It stays where it fell until somebody goes back for it.
struct FCityStash { FVector P = FVector::ZeroVector; double Steel = 0, Drives = 0; TArray<int32> Finds; class UStaticMeshComponent* Part = nullptr; };
