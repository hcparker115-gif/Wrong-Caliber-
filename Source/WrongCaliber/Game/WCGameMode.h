// Owns the one authoritative copy of the rules and runs the shift. Screens read; players ask.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/SaveGame.h"
#include "Rules/WCRules.h"
#include "WCGameMode.generated.h"
class AWCHorde; class AWCPile; class AWCYard; class AWCFx; class AWCScenery; class AWCPlayer; class SWCHud;

UCLASS()
class UWCSave : public USaveGame
{
	GENERATED_BODY()
public:
	UPROPERTY() int32 Version = 0;
	UPROPERTY() TArray<uint8> State;
	UPROPERTY() TArray<float> Pile;
};

enum class EWCPage : uint8 { None, Title, Choose, Pause, Settings, Report };

// One line in the requisitions screen: upgrades only. Anything with a footprint is bought by placing it.
struct FWCShopItem
{
	int32 Column = 0;
	TFunction<FString()> Name, Note, Price;          // Price also says why not: "14,000 XP", "Fitted"
	TFunction<bool()> Can, Shown, Done;
	TFunction<wc::Result()> Buy;
};

UCLASS()
class AWCGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AWCGameMode();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
	static AWCGameMode* Get(const UObject* World);

	wc::Rules Rules;
	UPROPERTY() TObjectPtr<AWCHorde> Horde; UPROPERTY() TObjectPtr<AWCPile> Pile; UPROPERTY() TObjectPtr<AWCYard> Yard; UPROPERTY() TObjectPtr<AWCFx> Fx; UPROPERTY() TObjectPtr<AWCScenery> Scenery;

	// ---- screens
	EWCPage Page = EWCPage::None; int32 PickHover = -1;
	void OpenPage(EWCPage P); void Back(); void Resume(); void NewShift(); void Pick(int32 Caliber); void ClockIn(); void ToTitle(); void SaveNow(); bool MaySave() const;
	bool HasSave() const { return bHasSave; }
	bool CineOn() const { return bTour || (bCine && Page != EWCPage::None); }
	FVector CineAt = FVector::ZeroVector; FRotator CineLook = FRotator::ZeroRotator; float CineFov = 70;

	TArray<FWCShopItem> Shop; bool Buy(int32 Item); bool AnyToBuy() const;
	void Say(const FString& Category, float MinGap = 6);         // depot notices, on screen only
	void Toast(const FString& T) { ToastText = T; ToastAge = 0; }
	void Announce(const FString& Big, const FString& Small) { Banner = Big; BannerNote = Small; BannerAge = 0; }
	static const TCHAR* HeatName(int32 Level); static const TCHAR* HeatNote(int32 Level);

	FString Caption, ToastText, Banner, BannerNote; float CaptionAge = 100, ToastAge = 100, BannerAge = 100; double XpFlash = -10, MoneyFlash = -10, HeatFlash = -10;
	FString Goal; FVector GoalAt = FVector::ZeroVector; bool bGoalMark = false;     // what to do next
	bool bBot = false;

private:
	void BuildShop(); void LoadLines(); void Watch(); void Guide(); void Listen(); void MarkGround(); void SpawnOne(float FromX = 0); float PickY(); void Stock(int32 Give); AWCPlayer* Player() const;
	void Bot(float Dt); void Ghost(float Dt); void Shots(float Dt);
	TMap<FString, TArray<FString>> Lines; TMap<FString, int32> LastLine; TMap<FString, double> LastSaid; double LastAny = -100;
	void Remember(); std::array<int32, wc::kRounds> KeptBucket{}; bool bKeptSorted = false, bLoaded = false, bDemo = false; int32 KeptMag = -1, KeptPocket = 0, KeptBox = 0;
	bool bHasSave = false, bCine = false, bTour = false, bDone = false, bLowWall = false; EWCPage SettingsFrom = EWCPage::Title; int32 BuildStep = -1;
	float SpawnAcc = 0, SaveIn = 45, SlowTick = 0, Turning = 0; int32 Spawned = 0, KnownLayer = 0; bool KnownKind[wc::kKinds] = {}; int32 KnownWall = -1; TArray<bool> Fixed;
	FRandomStream Rng; float BotThink = 0, BotCarry = 0, ShotEvery = 0, ShotIn = 0, QuitAt = 0; int32 NextMode = 0, ShotIndex = 0, StressTest = 0; double PerfTime = 0, PerfWorst = 0; int32 PerfFrames = 0; float PerfIn = 10; int32 GhostStep = -1; float GhostTime = 0; double GhostWas = 0;
	FVector BotDig = FVector::ZeroVector; int32 BotDigIn = 0; bool bMoveView = false;
	TSharedPtr<SWCHud> Hud;
};
