#pragma once
#include "CoreMinimal.h"
struct FCityKit; class AActor; class USkeletalMeshComponent;

// A person in whatever they are wearing: up to thirty parts that follow one set of bones. Belongs to an actor, which keeps the parts.
// Nothing in here knows about the player, so that everybody else in a crew can be drawn with it as well.
struct FCityFigure
{
	void Dress(AActor* On, const FCityKit& K);                              // only does something when the clothes have changed
	void Stand(const FTransform& At, const TCHAR* Doing, float Rate = 1);     // Doing: Idle, Walk, Run, Drive, Drone, Wave ...
	void Hide(); bool Shown() const { return bShown; } int32 Parts() const { return N; } float Height() const;
	static void Pieces(const FCityKit& K, TArray<FString>& Out); static bool Ready();
private:
	TArray<USkeletalMeshComponent*> C; int32 N = 0; uint32 Worn = 0; bool bShown = false; FString Now;
};
