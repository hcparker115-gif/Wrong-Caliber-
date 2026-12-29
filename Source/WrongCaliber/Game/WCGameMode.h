// Owns the one authoritative copy of the rules and runs the shift. Screens read; players ask.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/SaveGame.h"
#include "Rules/WCRules.h"
#include "WCGameMode.generated.h"
class AWCHorde; class AWCPile; class AWCYard; class AWCFx; class AWCScenery; class AWCPlayer; class SWCHud; class UAudioComponent;

UCLASS()
class UWCSave : public USaveGame
{
	GENERATED_BODY()
public:
	UPROPERTY() int32 Version = 0;
	UPROPERTY() TArray<uint8> State;
	UPROPERTY() TArray<float> Pile;
};

// One line in the requisitions screen. Everything is asked of the rules at the moment it is drawn.
struct FWCShopItem
{
	int32 Column = 0;
	TFunction<FString()> Name, Note, Price;          // Price also says why not: "14,000 XP", "Fully fitted"
	TFunction<bool()> Can, Shown;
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
	TArray<FWCShopItem> Shop;
	bool Buy(int32 Item);
	void Say(const FString& Category, float MinGap = 6);         // public address, captions only
	void SaveNow(); void StartOver();
	bool ShiftOver() const { return bWon; }

	FString Caption; float CaptionAge = 100; double XpFlash = 0, MoneyFlash = 0; FString Banner, BannerNote; float BannerAge = 100;
	int64 RoundsSorted = 0;
	bool bBot = false;

private:
	void BuildShop(); void LoadLines(); void Bot(float Dt); void Ghost(float Dt); void Shots(float Dt); void Announce(); void Guide();
public:
	FString Goal; FVector GoalAt = FVector::ZeroVector; bool bGoalMark = false;     // what the guide suggests next
private:
	TMap<FString, TArray<FString>> Lines; TMap<FString, int32> LastLine; TMap<FString, double> LastSaid; double LastAny = -100;
	float SpawnAcc = 0, SaveIn = 45, MoneyTick = 0; int32 LastSurge = 0; bool bWon = false, bWarned = false, bWasSurging = false, bLowWall = false; int64 KnownXp = 0; int32 KnownLayer = 0; bool KnownGun[wc::kGuns] = {};
	FRandomStream Rng; float BotThink = 0, BotCarry = 0, ShotEvery = 0, ShotIn = 0, QuitAt = 0; float WinShotIn = 0; int32 Spawned = 0, NextMode = 0, ShotIndex = 0, StressTest = 0; double PerfTime = 0, PerfWorst = 0; int32 PerfFrames = 0; float PerfIn = 10; int32 GhostStep = -1; float GhostTime = 0; FVector GhostWas = FVector::ZeroVector;
	FVector BotDig = FVector::ZeroVector; int32 BotDigIn = 0, NextView = -1; FVector NextAt = FVector::ZeroVector; FRotator NextLook = FRotator::ZeroRotator; bool bMoveView = false;
	TSharedPtr<SWCHud> Hud;
	UPROPERTY() TObjectPtr<UAudioComponent> Wind;
};
