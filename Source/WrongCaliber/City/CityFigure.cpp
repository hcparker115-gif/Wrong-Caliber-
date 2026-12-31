#include "CityFigure.h"
#include "CityKit.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

namespace
{
	template<class T> T* Get(const FString& N) { return LoadObject<T>(nullptr, *FString::Printf(TEXT("/Game/WC/Hero/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	// The art was numbered in the order it was drawn, the game in the order it is found.
	const int32 GSet[FCityKit::Sets] = {3, 1, 2, 4, 5};
	const TCHAR* const GWear[FCityKit::Slots][6] = {
		{TEXT(""), TEXT("Hood HardHat Lamp Goggles Respirator Filter_l Filter_r"), TEXT("Hood 02_Cowl 02_FlipShield"), TEXT("Hood 03_WatchCap 03_DustGlass 03_TeaTowel"), TEXT("Hood 04_BellHood 04_SightBowl 04_DemandValve"), TEXT("Hood 05_Kettle 05_SlitPlate 05_Brow 05_PitLamp 05_BumpRoll")},
		{TEXT(""), TEXT("Yoke Sling"), TEXT("02_Undercoat 02_KilnBib"), TEXT("03_Undercoat 03_Foreman 03_Stub"), TEXT("04_Undercoat 04_StormFlap 04_Whistle"), TEXT("05_Undercoat 05_Quilt 05_LiftingEyes")},
		{TEXT(""), TEXT("Sleeves"), TEXT("Sleeves 02_SpatterCuffs"), TEXT("03_Sleeves 03_Garters"), TEXT("Sleeves 04_DustTies"), TEXT("05_Sleeves 05_CrashWings")},
		{TEXT(""), TEXT("Glove_l Glove_r"), TEXT("Glove_l Glove_r 02_Gauntlets"), TEXT("03_Glove_l 03_Glove_r 03_Bindings"), TEXT("Glove_l Glove_r 04_Gauntlets"), TEXT("Glove_l Glove_r 05_KnuckleStay")},
		{TEXT(""), TEXT("Drill"), TEXT("02_Lining 02_SplitApron"), TEXT("03_Drill 03_ChalkPocket 03_Offcuts"), TEXT("04_Drill 04_SealBands"), TEXT("05_Drill 05_KneeSlings 05_KneePins")},
		{TEXT(""), TEXT("Boot_l Boot_r"), TEXT("Boot_l Boot_r 02_HotToes"), TEXT("Boot_l Boot_r 03_HeelIron"), TEXT("04_Boot_l 04_Boot_r 04_Bellows"), TEXT("Boot_l Boot_r 05_IronToes")},
		{TEXT(""), TEXT("Belt Pouch Cup Chain Clip Rag"), TEXT("Belt Pouch 02_Electrodes"), TEXT("Pouch 03_SmallChange 03_Belt"), TEXT("Belt 04_AirBank 04_SideCase 04_AirLine"), TEXT("Pouch 05_Belt 05_Lock 05_Clicker")}};
}
bool FCityFigure::Ready() { static const bool b = Get<USkeletalMesh>(TEXT("SK_HR_Hood")) != nullptr; return b; }
void FCityFigure::Pieces(const FCityKit& K, TArray<FString>& Out)
{
	Out.Reset(); for (int32 s = 0; s < FCityKit::Slots; ++s) { TArray<FString> P; FString(GWear[s][GSet[K.On[s]]]).ParseIntoArray(P, TEXT(" ")); Out.Append(P); }
	// Three pairs that have to know about each other: the hose needs both its ends, rubber boots swallow the trouser legs, and dust trousers without them get ordinary hems.
	const int32 Head = GSet[K.On[0]], Legs = GSet[K.On[4]], Feet = GSet[K.On[5]]; if (Head != 4) Out.Remove(TEXT("04_AirLine"));
	auto Swap = [&](const TCHAR* A, const FString& B) { for (auto& q : Out) if (q == A) { q = B; break; } };
	if (Feet == 4 && Legs != 4) { static const TCHAR* const L[] = {TEXT(""), TEXT("Drill"), TEXT("02_Lining"), TEXT("03_Drill"), TEXT(""), TEXT("05_Drill")}; Swap(L[Legs], FString::Printf(TEXT("0%d_Tucked"), Legs)); } if (Feet != 4 && Legs == 4) Swap(TEXT("04_Drill"), TEXT("03_Drill"));
}
void FCityFigure::Dress(AActor* On, const FCityKit& K)
{
	uint32 W = 1; for (int32 s = 0; s < FCityKit::Slots; ++s) W = W * 7 + K.On[s] + 1; if (W == Worn || !On || !Ready()) return; Worn = W; TArray<FString> P; Pieces(K, P); N = P.Num();
	for (int32 i = 0; i < FMath::Max(N, C.Num()); ++i)
	{
		if (i >= C.Num()) { auto* Q = NewObject<USkeletalMeshComponent>(On); Q->SetCollisionEnabled(ECollisionEnabled::NoCollision); Q->SetAbsolute(true, true, true); Q->SetupAttachment(On->GetRootComponent()); Q->VisibilityBasedAnimTickOption = i ? EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered : EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; Q->SetGenerateOverlapEvents(false); Q->RegisterComponent(); On->AddInstanceComponent(Q); if (i) Q->SetLeaderPoseComponent(C[0]); Q->SetVisibility(bShown); C.Add(Q); }
		C[i]->SetSkeletalMesh(i < N ? Get<USkeletalMesh>(TEXT("SK_HR_") + P[i]) : nullptr); C[i]->SetVisibility(bShown && i < N); if (!i) { C[i]->SetBoundsScale(3); Now.Reset(); }
	}
	for (int32 i = 1; i < N; ++i) { C[i]->SetLeaderPoseComponent(C[0], true); C[i]->bUseBoundsFromLeaderPoseComponent = true; }
}
void FCityFigure::Stand(const FTransform& At, const TCHAR* Doing, float Rate)
{
	if (!N) return; if (Now != Doing) { Now = Doing; if (auto* A = Get<UAnimSequence>(FString(TEXT("A_")) + Doing)) C[0]->PlayAnimation(A, true); } C[0]->SetPlayRate(Rate); for (int32 i = 0; i < N; ++i) { C[i]->SetWorldTransform(At); if (!bShown) C[i]->SetVisibility(true); } bShown = true;
}
void FCityFigure::Hide() { if (!bShown) return; bShown = false; for (auto* Q : C) Q->SetVisibility(false); }
float FCityFigure::Height() const { return N ? float(C[0]->GetSocketLocation(TEXT("head")).Z - C[0]->GetSocketLocation(TEXT("root")).Z) : 0; }
