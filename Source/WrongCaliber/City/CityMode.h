// The moving-city game: owns the world, the city, the visitors, the screens and what to do next.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "City/CityField.h"
#include "City/CityCrawler.h"
#include "City/CityMap.h"
#include "City/CityKit.h"
#include "City/CityPosts.h"
#include "City/CityEvents.h"
#include "CityMode.generated.h"
class AWCRigs; class AWCScene; class AWCMobs; class AWCFx; class AWCCityPlayer; class SWCCityHud; class UInstancedStaticMeshComponent;

enum class ECityPage : uint8 { None, Title, Pick, Pause, Settings, Report };
// Something worth driving out for. Kind 0: fuel drum. 1 and up: gun part number Kind - 1.
USTRUCT()
struct FCityLoot { GENERATED_BODY() FVector P = FVector::ZeroVector; int32 Kind = 0; bool bGone = false; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts; };

void CityNote(const FString& S);      // a line in the log and, in unattended runs, in the check file

UCLASS()
class AWCCityWorld : public AActor
{
	GENERATED_BODY()
public:
	AWCCityWorld() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
	void Build(AWCField* Field); void Street(AWCField* Field, int32 Town); void Litter(AWCField* Field, float X, float Y, int32 Kind); static float Shape(float X, float Y); static float Shape2(float X, float Y);
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Leaf[2]; float LeafA = 0; bool Gate(float Dt, bool bOpen);      // the checkpoint opens for anything taller than its own sign
	TArray<FCityBlock> Blocks; UPROPERTY() TArray<TObjectPtr<USceneComponent>> BlockParts; void Crush(int32 i) { if (BlockParts.IsValidIndex(i) && BlockParts[i]) { BlockParts[i]->SetMobility(EComponentMobility::Movable); BlockParts[i]->SetRelativeScale3D(FVector(1.06f, 1.12f, .14f)); } } TArray<FCityFind> Finds; UPROPERTY() TArray<FCityLoot> Loot; static FVector Pump(int32 T = AWCField::Town) { return T ? FVector(118200, 2500, 0) : FVector(24500, 1250, 0); } static constexpr double TownEnd = 28000; static FVector2D BankAt() { return FVector2D(17000, 0); }
};

UCLASS()
class AWCCityMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AWCCityMode(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; virtual void EndPlay(const EEndPlayReason::Type Why) override; static AWCCityMode* Get(const UObject* W);
	UPROPERTY() TObjectPtr<AWCField> Field; UPROPERTY() TObjectPtr<AWCCity> City; UPROPERTY() TObjectPtr<AWCMobs> Mobs; UPROPERTY() TObjectPtr<AWCFx> Fx; UPROPERTY() TObjectPtr<AWCCityWorld> Land; UPROPERTY() TObjectPtr<AWCRigs> Rigs; UPROPERTY() TObjectPtr<AWCScene> Scene;

	ECityPage Page = ECityPage::Title; int32 PickHover = 1; void OpenPage(ECityPage P); void Back(); void Resume(); void Pick(int32 Cal); void Restart(); void ToTitle(); bool CineOn() const { return Page == ECityPage::Title || Page == ECityPage::Pick || Page == ECityPage::Report || bCam || (Page == ECityPage::Settings && From == ECityPage::Title); } bool Held() const { return Page != ECityPage::None && Page != ECityPage::Report; }
	FVector CineAt = FVector::ZeroVector; FRotator CineLook = FRotator::ZeroRotator; float CineFov = 70; bool bCam = false, bWatch = false;      // bWatch: the same camera, for checks, while the player carries on
	void Toast(const FString& T) { ToastText = T; ToastAge = 0; } void Announce(const FString& A, const FString& B) { Banner = A; BannerNote = B; BannerAge = 0; }
	FString ToastText, Banner, BannerNote, Goal; float ToastAge = 99, BannerAge = 99; FVector GoalAt = FVector::ZeroVector; bool bGoalMark = false; bool bWon = false; double Played = 0; int32 Kills = 0, Warned = 0;
	struct FSight { FString Name; FVector At; FColor Tint; }; TArray<FSight> Sights; int32 Cries = 0;      // what the lookout can see, for whoever is up there or at the map
	FCityPreview Way; bool bWay = false; void Draft(const FCityStake* Extra);       // the line drawn on the ground
	int32 LootNear(const FVector& P, float R) const; void TakeLoot(int32 i); void GiveBack(const TArray<int32>& Kinds, const FVector& P); void Bring(const TArray<int32>& Kinds); void AtPump(float Dt); float PumpT = 0; TArray<FCityStash> Stashes; TSet<int32> Searched; TArray<FSight> Spots; float SearchT = 0, PatchT = 0; int32 SearchAt = -1; TArray<uint8> Stores; int32 Slept = 0; float ForceT = 0, RouseIn = 0; bool Locked(float Dt, bool bE); bool Unopened(const FVector2D& P, int32& Best) const; int32 Shut(int32 Place) const; void Shelves(); void Towns(); void Learned(int32 k); void Streets(float Real); void Walkers(float Real); void Rummage(float Dt); int32 RoomSort(int32 i) const; const FCityBlock& RoomBlock(int32 i) const; int32 RoomDoor(const FVector2D& P, float Far) const; void RoomsNear(const FVector2D& P, double Far, TArray<int32>& Outs) const; void Found(int32 i); void Stow(bool bShip); void Unload(); void Drop(const FVector& P, double& S, double& D, TArray<int32>& L); void Border(float Dt); void Cross(); void Enter(); int32 Pumps = 0, Woken = 0; bool bEntered = false;
	bool Save(bool bWait = false); static void EndSave(); bool Continue(); static bool HasSave(FString* Label = nullptr); bool CanSave() const; FString SaveLabel() const; FString SaveDiff(), LastDiff; double SavedAt = -1; bool bFresh = true;       // CitySave.cpp
	bool bTold = false; FCityMap Map; FCityPosts Posts; FCityEvents Events; void Happened(float Real); void SaveSoon() { SaveIn = FMath::Min(SaveIn, 3.f); } void Posted(float Real); bool Holds(int32 k) const; void Odds(float Real); void Middle(float Real); float SurveyIn = 2; void Survey(float Dt); void Mapped(float Real);
	AWCCityPlayer* Player() const; static const TCHAR* HeatName(float H); static const TCHAR* PartName(int32 k);
private:
	void Pack(FArchive& Ar); bool bLoading = false; float SaveIn = 60; int32 SaveKey = 0; void Kept(float Real); void Bucket(float Real); void Forged(float Real); void Painted(float Real); void Country(float Real); void Road(float Real); void Haul(float Real); void Flown(float Real); void Elder(float Real); void Loot(float Real); void Pressing(float Real); void Postcards(float Real); static inline int32 Lap = 0;
	void Guide(); void DrawWay(float Dt); void Lookout(float Dt); void Bridge(float Real); void Factory(float Real); void Overhead(float Real); float SightIn = 0, DeepIn = 0, CryIn = 25; bool bCried = false; TArray<FVector> Deep; void Shots(float Real); void Clicks(float Real); void Wheel(float Real); void Legs(float Real); void Belts(float Real); void Freight(float Real); void Corners(float Real); void Spliced(float Real); void Skipped(float Real); void Lanes(float Real); void Fences(float Real); void Twins(float Real); void Savings(float Real); void Salvage(float Real); void Widened(float Real); void Towns(float Real); void Stations(float Real); void Neighbours(float Real); void Tour(float Dt); void Snap(const FString& N);
	ECityPage From = ECityPage::Title; TSharedPtr<SWCCityHud> Hud; float SpawnAcc = 0, WayIn = 0, PerfIn = 10; double PerfT = 0, PerfWorst = 0; int32 PerfN = 0; float QuitAt = 0; int32 Step = -1, StepWas = -9; float StepT = 0; double TourT = 0; bool bPics = false, bWoke = false; int32 Bot = 0; FRandomStream Rng;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> StakeParts; int32 StakesShown = -1; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Bars; TArray<float> BarData; int32 WayKey = 0;
};
