#include "Game/WCAssets.h"
#include "WrongCaliber.h"
#include "Animation/AnimSequence.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"

namespace WCA
{
	double LoadMs = 0; int32 LoadN = 0; FString LoadWho;      // what the last frame had to fetch from disk
	template <class T> static T* Find(const TCHAR* Folder, const FString& Name)
	{
		static TMap<FString, TWeakObjectPtr<T>> Seen; static TSet<FString> Missing;
		if (Missing.Contains(Name)) return nullptr;
		if (auto* W = Seen.Find(Name)) if (T* Obj = W->Get()) return Obj;
		const FString Path = FString::Printf(TEXT("/Game/WC/%s/%s.%s"), Folder, *Name, *Name);
		const double T0 = FPlatformTime::Seconds(); T* Obj = LoadObject<T>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet); if (const double Ms = (FPlatformTime::Seconds() - T0) * 1000; Ms > .2) { LoadMs += Ms; ++LoadN; if (Ms > 8) LoadWho += FString::Printf(TEXT(" %s %.0f"), *Name, Ms); }
		if (Obj) Seen.Add(Name, Obj); else { Missing.Add(Name); UE_LOG(LogWC, Warning, TEXT("Missing asset %s"), *Path); }
		return Obj;
	}
	UStaticMesh* Mesh(const FString& Name) { return Find<UStaticMesh>(TEXT("Meshes"), TEXT("SM_") + Name); }
	FString Best(std::initializer_list<const TCHAR*> Names) { for (auto* N : Names) if (Mesh(N)) return N; return *Names.begin(); }
	UStaticMeshComponent* AddBox(AActor* Owner, USceneComponent* Parent, const FVector& At, const FRotator& Turn, const FVector& Size, const TCHAR* M, bool bShow, bool bCollide)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Owner); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"))); C->SetupAttachment(Parent); C->SetRelativeTransform(FTransform(Turn, At, Size / 100));
		if (bCollide) C->SetCollisionProfileName(TEXT("BlockAll")); else C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		if (auto* X = Mat(M)) C->SetMaterial(0, X);
		C->SetVisibility(bShow); C->RegisterComponent(); Owner->AddInstanceComponent(C); return C;
	}
	USkeletalMesh* Skel(const FString& Name) { return Find<USkeletalMesh>(TEXT("Characters"), TEXT("SK_") + Name); }
	UAnimSequence* Anim(const FString& Name) { return Find<UAnimSequence>(TEXT("Characters"), TEXT("A_") + Name); }
	USoundBase* Sound(const FString& Name) { return Find<USoundBase>(TEXT("Audio"), Name); }
	UMaterialInterface* Mat(const FString& Name) { return Find<UMaterialInterface>(TEXT("Materials"), Name); }

	const TCHAR* RoundId(wc::Round R)
	{
		static const TCHAR* Ids[] = {TEXT("556"), TEXT("9mm"), TEXT("12ga"), TEXT("762"), TEXT("50"), TEXT("40mm"), TEXT("Rail"), TEXT("Junk")};
		return Ids[int(R)];
	}
	FLinearColor RoundColor(wc::Round R)
	{
		static const FLinearColor C[] = {FLinearColor(.45f,.8f,.35f), FLinearColor(.95f,.8f,.35f), FLinearColor(.9f,.2f,.12f), FLinearColor(.3f,.6f,.95f),
			FLinearColor(1.f,.45f,.1f), FLinearColor(.75f,.7f,.6f), FLinearColor(.3f,.95f,.95f), FLinearColor(.45f,.42f,.4f)};
		return C[int(R)];
	}
	FText RoundName(wc::Round R) { return FText::FromString(UTF8_TO_TCHAR(wc::kRoundDefs[int(R)].name)); }

	UStaticMeshComponent* AddMesh(AActor* Owner, USceneComponent* Parent, const FString& Name, const FTransform& Local, bool bCollide, bool bMovable)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Owner);
		C->SetMobility(bMovable ? EComponentMobility::Movable : EComponentMobility::Static);
		C->SetStaticMesh(Mesh(Name));
		// Hung on something that moves: screen traces light it well enough, and leaving it out saves rebuilding the lighting volumes every frame.
		if (Parent != Owner->GetRootComponent()) { C->bAffectDistanceFieldLighting = false; C->bAffectDynamicIndirectLighting = false; }
		C->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
		if (bCollide) C->SetCollisionProfileName(TEXT("BlockAll"));
		C->SetupAttachment(Parent);
		C->SetRelativeTransform(Local);
		C->RegisterComponent();
		Owner->AddInstanceComponent(C);
		return C;
	}
	UInstancedStaticMeshComponent* AddInstanced(AActor* Owner, USceneComponent* Parent, UStaticMesh* M, bool bCollide, bool bShadow)
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(Owner);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->bAffectDistanceFieldLighting = false; C->bAffectDynamicIndirectLighting = false;
		C->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
		if (bCollide) C->SetCollisionProfileName(TEXT("BlockAll"));
		C->SetCastShadow(bShadow);
		C->SetHasPerInstancePrevTransforms(true);
		C->SetupAttachment(Parent);
		C->RegisterComponent();
		Owner->AddInstanceComponent(C);
		return C;
	}
}

static const FTransform GHidden(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector);
void FWCInstPool::Add(int32& Slot, const FTransform& T, std::initializer_list<float> Data)
{
	if (!Comp) return;
	const bool bNew = Slot < 0;
	if (bNew)
	{
		if (Free.IsEmpty())
		{
			const int32 Old = Now.Num(), Grow = 64; TArray<FTransform> H; H.Init(GHidden, Grow);
			Now.Append(H); Prev.Append(H); Seen.AddZeroed(Grow); Custom.AddZeroed(Grow * CustomN); Comp->AddInstances(H, false, true, false);
			for (int32 i = Grow - 1; i >= 0; --i) Free.Add(Old + i);
		}
		Slot = Free.Pop(EAllowShrinking::No); ++Live;
	}
	Prev[Slot] = bNew ? T : Now[Slot]; Now[Slot] = T; Seen[Slot] = Stamp;
	int32 k = Slot * CustomN; for (float D : Data) Custom[k++] = D;
}
void FWCInstPool::End()
{
	if (!Comp || (Live == 0 && !bWasLive)) return;
	bWasLive = Live > 0;
	for (int32 i = 0; i < Now.Num(); ++i) if (Seen[i] && Seen[i] != Stamp) { Seen[i] = 0; Now[i] = Prev[i] = GHidden; Free.Add(i); --Live; }
	if (CustomN) for (int32 i = 0; i < Now.Num(); ++i) if (Seen[i]) Comp->SetCustomData(i, MakeArrayView(&Custom[i * CustomN], CustomN), false);
	Comp->BatchUpdateInstancesTransforms(0, Now, Prev, true, true, false);
}
