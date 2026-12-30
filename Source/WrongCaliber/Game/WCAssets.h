// Finds imported art by name. Missing art is logged once and simply not drawn, so the game always runs.
#pragma once
#include "CoreMinimal.h"
#include "Rules/WCRules.h"
#include <initializer_list>
class UStaticMesh; class USkeletalMesh; class UAnimSequence; class USoundBase; class UMaterialInterface;
class UInstancedStaticMeshComponent; class USceneComponent; class AActor; class UStaticMeshComponent;

namespace WCA
{
	extern double LoadMs; extern int32 LoadN; extern FString LoadWho;
	UStaticMesh* Mesh(const FString& Name);
	FString Best(std::initializer_list<const TCHAR*> Names);      // the first of these that has been imported
	UStaticMeshComponent* AddBox(AActor* Owner, USceneComponent* Parent, const FVector& At, const FRotator& Turn, const FVector& Size, const TCHAR* Mat, bool bShow, bool bCollide);
	USkeletalMesh* Skel(const FString& Name);
	UAnimSequence* Anim(const FString& Name);
	USoundBase* Sound(const FString& Name);
	UMaterialInterface* Mat(const FString& Name);
	const TCHAR* RoundId(wc::Round R);         // "556", "9mm" ... as used in asset names
	FLinearColor RoundColor(wc::Round R);
	FText RoundName(wc::Round R);
	UStaticMeshComponent* AddMesh(AActor* Owner, USceneComponent* Parent, const FString& Name, const FTransform& Local, bool bCollide = false, bool bMovable = true);
	UInstancedStaticMeshComponent* AddInstanced(AActor* Owner, USceneComponent* Parent, UStaticMesh* Mesh, bool bCollide = false, bool bShadow = true);
}

// A changing set of instances. Each item keeps one slot for life and the renderer is told where it was last frame, so motion stays sharp.
// Items not added again before End() give their slot back. Free slots shrink to nothing instead of being removed, which is far cheaper.
struct FWCInstPool
{
	UInstancedStaticMeshComponent* Comp = nullptr;
	int32 CustomN = 0;                                 // optional per-instance numbers for the material
	void Begin() { ++Stamp; }
	void Add(int32& Slot, const FTransform& T, std::initializer_list<float> Data = {});
	void End();
private:
	TArray<FTransform> Now, Prev; TArray<uint32> Seen; TArray<int32> Free; TArray<float> Custom; uint32 Stamp = 1; int32 Live = 0; bool bWasLive = false;
};
