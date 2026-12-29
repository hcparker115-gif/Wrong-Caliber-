#include "Game/WCGameMode.h"
#include "Game/WCFx.h"
#include "Game/WCHorde.h"
#include "Game/WCHud.h"
#include "Game/WCPile.h"
#include "Game/WCPlayer.h"
#include "Game/WCScenery.h"
#include "Game/WCYard.h"
#include "WrongCaliber.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PawnMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMemory.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UnrealClient.h"

using namespace wc;
static_assert(std::is_trivially_copyable_v<State>, "State is saved as plain bytes");
static constexpr int32 GSaveVersion = 2;
static const TCHAR* GSlot = TEXT("Shift1");

AWCGameMode::AWCGameMode() { PrimaryActorTick.bCanEverTick = true; DefaultPawnClass = AWCPlayer::StaticClass(); }
AWCGameMode* AWCGameMode::Get(const UObject* W) { return W && W->GetWorld() ? W->GetWorld()->GetAuthGameMode<AWCGameMode>() : nullptr; }

void AWCGameMode::BeginPlay()
{
	Super::BeginPlay();
	const TCHAR* Cmd = FCommandLine::Get();
	int32 Seed = int32(FDateTime::Now().GetTicks() & 0x7fffffff); FParse::Value(Cmd, TEXT("wcseed="), Seed); Rng.Initialize(Seed);
	bBot = FParse::Param(Cmd, TEXT("wcbot")); FParse::Value(Cmd, TEXT("wcshots="), ShotEvery); FParse::Value(Cmd, TEXT("wcquit="), QuitAt); FParse::Value(Cmd, TEXT("wcstress="), StressTest);
	float Speed = 1; if (FParse::Value(Cmd, TEXT("wcspeed="), Speed)) UGameplayStatics::SetGlobalTimeDilation(this, Speed);
	GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Volume"), AWCFx::MasterVolume, GGameUserSettingsIni);
	if (FParse::Param(Cmd, TEXT("nosound"))) AWCFx::MasterVolume = 0;

	if (FParse::Param(Cmd, TEXT("wcghost"))) GhostStep = 0;
	Rules.GrantStart(); LoadLines(); BuildShop();
	UWorld* W = GetWorld();
	Fx = W->SpawnActor<AWCFx>(); Pile = W->SpawnActor<AWCPile>(AWCYard::PilePos(), FRotator::ZeroRotator); Horde = W->SpawnActor<AWCHorde>(); Scenery = W->SpawnActor<AWCScenery>(); Yard = W->SpawnActor<AWCYard>();
	const bool bFresh = bBot || StressTest || FParse::Param(Cmd, TEXT("wcfresh")); int32 Give = 0; FParse::Value(Cmd, TEXT("wcgive="), Give);
	if (!bFresh) if (auto* S = Cast<UWCSave>(UGameplayStatics::LoadGameFromSlot(GSlot, 0))) if (S->Version == GSaveVersion && S->State.Num() == sizeof(State))
	{
		State St; FMemory::Memcpy(&St, S->State.GetData(), sizeof(State)); Rules.Restore(St); Pile->Load(S->Pile);
	}
	if (Give)                                        // a well-stocked yard for screenshots and load tests
	{
		State St = Rules.Get(); St.money = 5000 * Give; St.xp = Give > 4 ? 70000 : 2500 * Give * Give; St.time = 240 * Give;
		for (int32 r = 0; r < 7; ++r) { St.bay[r] = 500 * Give; St.front[r] = kFrontCap[r]; St.feed[r] = Give >= 3 && r < 6; }
		St.guns = {FMath::Min(8, 2 * Give), FMath::Min(6, Give), FMath::Min(4, Give), Give >= 2 ? 3 : 0, Give >= 3 ? 2 : 0, Give >= 4 ? 1 : 0, 0}; St.machines = {Give, Give, Give};
		St.wallTier = FMath::Clamp(Give / 2, 0, 2); St.wallMax = St.wall = kWallHp[St.wallTier]; St.dug[0] = 9000; St.nextSurge = St.time + 200; Rules.Restore(St);
	}
	int32 Left = 0; if (FParse::Value(Cmd, TEXT("wcleft="), Left)) { State St = Rules.Get(); St.kills = kHorde - Left; Rules.Restore(St); }
	KnownXp = Rules.Get().xp; KnownLayer = Rules.DeepestLayer(); for (int32 g = 0; g < kGuns; ++g) KnownGun[g] = Rules.Unlocked(Gun(g));
	Yard->Setup(&Rules, Horde, Pile, Fx);
	Yard->OnSorted = [this](Round R, int32 N) { RoundsSorted += N; XpFlash = GetWorld()->GetTimeSeconds(); if (R != Round::Junk) Fx->PlayUI(TEXT("XP_Tick"), .12f, .09f); else Say(TEXT("scrap"), 240); };
	Horde->OnKill = [this](const FVector& At, bool bBrute) { Rules.Kill(kKillPay * (bBrute ? kBrutePay : 1)); if (bBrute) Fx->PlayUI(TEXT("Unlock_Chime"), .22f, .3f); MoneyFlash = GetWorld()->GetTimeSeconds(); Fx->PlayUI(TEXT("Money_Tick"), .10f, .08f); if (FMath::FRand() < .25f) Fx->Play(TEXT("Zombie_Moan"), 12, At, .5f, .3f, 5000); };
	for (int32 i = 0; i < 14; ++i) Horde->Spawn(float(Rules.ZombieHealth()), 100);
	Horde->Warm(3800);
	if (StressTest) { for (int32 i = 0; i < StressTest; ++i) Horde->Spawn(1e6f, 90); Horde->Warm(600); }

	Wind = Fx->Loop(TEXT("Wind_Outdoor"), FVector::ZeroVector, .35f, 0); Fx->Loop(TEXT("Horde_Distant"), FVector(6000, 0, 900), .6f, 14000);
	if (GEngine && GEngine->GameViewport && !FParse::Param(Cmd, TEXT("wcnohud"))) { SAssignNew(Hud, SWCHud).Game(this); GEngine->GameViewport->AddViewportWidgetContent(Hud.ToSharedRef(), 10); }
	Banner = TEXT("WRONG CALIBER"); BannerNote = Rules.Get().time > 5 ? TEXT("Shift resumed") : TEXT("Dig. Sort. Feed the wall."); BannerAge = 0;
	Say(TEXT("start"), 0); ShotIn = 6;
}

void AWCGameMode::EndPlay(const EEndPlayReason::Type Why)
{
	if (!bBot && !StressTest && Why != EEndPlayReason::LevelTransition) SaveNow();
	if (Hud && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Hud.ToSharedRef());
	Hud.Reset(); Super::EndPlay(Why);
}

void AWCGameMode::SaveNow()
{
	if (bWon || !Pile) return;
	static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("wcfresh")) && !FParse::Param(FCommandLine::Get(), TEXT("wcsave")); if (bTest) return;      // test runs leave the player's shift alone
	auto* S = Cast<UWCSave>(UGameplayStatics::CreateSaveGameObject(UWCSave::StaticClass())); S->Version = GSaveVersion;
	S->State.SetNumUninitialized(sizeof(State)); FMemory::Memcpy(S->State.GetData(), &Rules.Get(), sizeof(State)); Pile->Save(S->Pile);
	UGameplayStatics::SaveGameToSlot(S, GSlot, 0);
}
void AWCGameMode::StartOver()
{
	UGameplayStatics::DeleteGameInSlot(GSlot, 0); UGameplayStatics::SetGamePaused(this, false);
	UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)));
}

void AWCGameMode::LoadLines()
{
	FString Text; TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/lines.json")))) return;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return;
	for (const TCHAR* C : {TEXT("start"), TEXT("waveStart"), TEXT("waveClear"), TEXT("jam"), TEXT("breach"), TEXT("lowWall"), TEXT("idle"), TEXT("buyUpgrade"), TEXT("manGun"), TEXT("firstHopper"), TEXT("firstSorter"), TEXT("scrap"), TEXT("win")})
	{
		const TArray<TSharedPtr<FJsonValue>>* A; if (Root->TryGetArrayField(FStringView(C), A)) for (auto& V : *A) Lines.FindOrAdd(C).Add(V->AsString());
	}
}
void AWCGameMode::Say(const FString& C, float MinGap)
{
	const double Now = GetWorld()->GetTimeSeconds(); auto* L = Lines.Find(C); if (!L || L->IsEmpty()) return;
	if (double* T = LastSaid.Find(C)) if (Now - *T < MinGap) return;
	int32& Last = LastLine.FindOrAdd(C, -1); int32 k = Rng.RandRange(0, L->Num() - 1); if (k == Last) k = (k + 1) % L->Num(); Last = k;
	Caption = (*L)[k]; CaptionAge = 0; LastSaid.Add(C, Now); LastAny = Now; if (Fx) Fx->PlayUI(TEXT("PA_Chime"), .25f, 3);
}

// ---------------------------------------------------------------- requisitions
static FString Money(double V) { return TEXT("$") + FText::AsNumber(int64(FMath::CeilToDouble(V))).ToString(); }
static FString Num(int64 V) { return FText::AsNumber(V).ToString(); }
static FString U8(const char* S) { return FString(UTF8_TO_TCHAR(S)); }

void AWCGameMode::BuildShop()
{
	Shop.Reset(); auto Yes = [] { return true; };
	for (int32 g = 0; g < kGuns - 1; ++g)
	{
		const Gun G = Gun(g); const Round R = kGunDefs[g].round;
		Shop.Add({0, [=, this] { return FString::Printf(TEXT("%s  x%d"), *U8(kGunDefs[g].name), Rules.Get().guns[g]); }, [=] { return FString::Printf(TEXT("Fires %s only"), *U8(kRoundDefs[int(R)].name)); },
			[=, this] { return !Rules.Unlocked(G) ? Num(kGunDefs[g].unlockXp) + TEXT(" XP") : IsGuard(G) && Rules.Guards() >= kGuardSlots ? FString(TEXT("Wall is full")) : Money(Rules.GunCost(G)); },
			[=, this] { return Rules.Unlocked(G) && Rules.Get().money >= Rules.GunCost(G) && !(IsGuard(G) && Rules.Guards() >= kGuardSlots) && !(G == Gun::MachineGun && Rules.Mounts() >= kMountSlots); }, Yes, [=, this] { return Rules.BuyGun(G); }});
	}
	for (int32 g = 0; g < kGuns; ++g)
	{
		const Gun G = Gun(g);
		Shop.Add({1, [=, this] { return FString::Printf(TEXT("%s mark %d"), *U8(kGunDefs[g].name), FMath::Min(3, Rules.Get().gunTier[g] + 2)); },
			[=, this] { const int32 T = FMath::Min(2, Rules.Get().gunTier[g] + 1); return FString::Printf(TEXT("Damage x%.1f, fire rate x%.2f"), kTierDamage[T], kTierRate[T]); },
			[=, this] { return Rules.Get().gunTier[g] >= 2 ? FString(TEXT("Fully fitted")) : Rules.Get().xp < Rules.TierXp(G) ? Num(Rules.TierXp(G)) + TEXT(" XP") : Money(Rules.TierCost(G)); },
			[=, this] { return Rules.Get().gunTier[g] < 2 && Rules.Get().xp >= Rules.TierXp(G) && Rules.Get().money >= Rules.TierCost(G); }, [=, this] { return Rules.Get().guns[g] > 0 || G == Gun::MachineGun; }, [=, this] { return Rules.BuyTier(G); }});
	}
	static const TCHAR* MNote[] = {TEXT("Pulls rounds off the pile by itself"), TEXT("Sends each round to its own bay"), TEXT("Joins the hopper to the sorter")};
	for (int32 m = 0; m < kMachines; ++m)
		Shop.Add({2, [=, this] { return FString::Printf(TEXT("%s  %.0f/s"), *U8(kMachineDefs[m].name), Rules.Get().machines[m] * kMachineDefs[m].perSec); },
			[=, this]
			{
				const auto& M = Rules.Get().machines; const bool bSlow = M[m] == FMath::Min3(M[0], M[1], M[2]) && FMath::Max3(M[0], M[1], M[2]) > M[m];
				return bSlow ? FString(M[m] ? TEXT("This is what is holding the line up") : TEXT("The line cannot run without this")) : FString(MNote[m]);
			},
			[=, this] { return Money(Rules.MachineCost(Machine(m))); }, [=, this] { return Rules.Get().money >= Rules.MachineCost(Machine(m)); }, Yes, [=, this] { return Rules.BuyMachine(Machine(m)); }});
	for (int32 r = 0; r < 6; ++r)
	{
		const Round R = Round(r);
		Shop.Add({2, [=] { return U8(kRoundDefs[r].name) + TEXT(" feed belt"); }, [] { return FString(TEXT("Bay to wall, no carrying")); }, [=, this] { return Rules.Get().feed[r] ? FString(TEXT("Running")) : Money(kFeedCost[r]); },
			[=, this] { return !Rules.Get().feed[r] && Rules.Get().money >= kFeedCost[r]; }, [=, this] { return Rules.RoundInUse(R); }, [=, this] { return Rules.BuyFeed(R); }});
	}
	static const TCHAR* WNote[] = {TEXT(""), TEXT("Concrete, with wire in front"), TEXT("Riveted steel and spikes")};
	Shop.Add({3, [this] { return FString::Printf(TEXT("Wall grade %d"), FMath::Min(3, Rules.Get().wallTier + 2)); }, [this] { return FString(WNote[FMath::Min(2, Rules.Get().wallTier + 1)]); },
		[this] { const int32 T = Rules.Get().wallTier + 1; return T > 2 ? FString(TEXT("Best available")) : Rules.Get().xp < kWallXp[T] ? Num(kWallXp[T]) + TEXT(" XP") : Money(kWallCost[T]); },
		[this] { const int32 T = Rules.Get().wallTier + 1; return T <= 2 && Rules.Get().xp >= kWallXp[T] && Rules.Get().money >= kWallCost[T]; }, Yes, [this] { return Rules.BuyWall(); }});
	static const TCHAR* PNote[] = {TEXT("Carry 15 more per trip"), TEXT("Your turret hits 25% harder"), TEXT("Your turret fires 15% faster"), TEXT("Your turret runs 30% cooler"), TEXT("Patches the wall, 5 a second")};
	for (int32 p = 0; p < kPerks; ++p)
		Shop.Add({3, [=, this] { return FString::Printf(TEXT("%s  %d/%d"), *U8(kPerkDefs[p].name), Rules.Get().perks[p], kPerkMax); }, [=] { return FString(PNote[p]); },
			[=, this] { return Rules.Get().perks[p] >= kPerkMax ? FString(TEXT("Complete")) : Money(Rules.PerkCost(Perk(p))); },
			[=, this] { return Rules.Get().perks[p] < kPerkMax && Rules.Get().money >= Rules.PerkCost(Perk(p)); }, Yes, [=, this] { return Rules.BuyPerk(Perk(p)); }});
}

bool AWCGameMode::Buy(int32 i)
{
	if (!Shop.IsValidIndex(i)) return false;
	const auto M = Rules.Get().machines; const bool Ok = Shop[i].Buy() == Result::Ok; if (Ok) Rules.Learn(Lesson::Buy); Fx->PlayUI(Ok ? TEXT("Purchase_Clunk") : TEXT("Error_Buzz"), Ok ? .5f : .25f);
	if (Ok) { if (!M[0] && Rules.Get().machines[0]) Say(TEXT("firstHopper"), 0); else if (!M[1] && Rules.Get().machines[1]) Say(TEXT("firstSorter"), 0); else Say(TEXT("buyUpgrade"), 45); }
	return Ok;
}

// ---------------------------------------------------------------- the shift
void AWCGameMode::Announce()
{
	const State& S = Rules.Get();
	for (int32 g = 0; g < kGuns; ++g) if (!KnownGun[g] && Rules.Unlocked(Gun(g)))
	{
		KnownGun[g] = true; Banner = U8(kGunDefs[g].name).ToUpper() + TEXT(" APPROVED"); BannerNote = g == int(Gun::Railgun) ? TEXT("One crate of slugs, already on the rack. Turret slot 4.") : TEXT("Now in requisitions (Tab)");
		BannerAge = 0; Fx->PlayUI(TEXT("Unlock_Chime"), .5f);
	}
	if (Rules.DeepestLayer() > KnownLayer)
	{
		KnownLayer = Rules.DeepestLayer(); Banner = FString::Printf(TEXT("LAYER %d REACHED"), KnownLayer + 1); BannerNote = KnownLayer == 1 ? TEXT("12 gauge and 7.62 down here") : TEXT(".50 cal and 40mm down here");
		BannerAge = 0; Fx->PlayUI(TEXT("Unlock_Chime"), .5f);
	}
	if (Rules.SurgeWarning() && !bWarned) { bWarned = true; Say(TEXT("waveStart"), 20); Fx->PlayUI(TEXT("Surge_Siren"), .3f); }
	if (Rules.Surging() && !bWasSurging) { Banner = TEXT("SURGE"); BannerNote = TEXT("Everyone at once, for 45 seconds"); BannerAge = 0; }
	if (!Rules.Surging() && bWasSurging) { Say(TEXT("waveClear"), 20); bWarned = false; }
	bWasSurging = Rules.Surging();
	const bool bLow = S.wall < S.wallMax * .3; if (bLow && !bLowWall) Say(TEXT("lowWall"), 50); bLowWall = bLow;
	if (GetWorld()->GetTimeSeconds() - LastAny > 75) Say(TEXT("idle"), 60);
}

void AWCGameMode::Tick(float Dt)
{
	Super::Tick(Dt); if (!Yard) return;
	const double Real = FApp::GetDeltaTime(); CaptionAge += float(Real); BannerAge += float(Real);
	// Long frames and sped-up test runs are cut into short steps so nothing walks through the wall.
	const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Dt / .05f), 1, 8); const float H = Dt / Steps; const double Clock = GetWorld()->GetTimeSeconds() - Dt;
	for (int32 i = 0; i < Steps; ++i)
	{
		if (!bWon) Rules.Step(H);
		SpawnAcc += float(Rules.Pressure()) * H;
		while (SpawnAcc >= 1) { SpawnAcc -= 1; if (!StressTest && Horde->Alive() < Rules.AliveCap() && Horde->Alive() < Rules.HordeLeft()) { const bool B = Rules.Get().time > kBruteFrom && ++Spawned % kBruteEvery == 0; Horde->Spawn(float(Rules.ZombieHealth() * (B ? kBruteHp : 1)), (105 + float(FMath::Min(30., Rules.Get().time / 60))) * (B ? .7f : Rules.Surging() ? 1.25f : 1.f), B); } }
		Horde->Advance(H, Clock + H * (i + 1), i == Steps - 1);
		if (Horde->WallHits > 0 && !bWon && !StressTest)
		{
			Fx->Play(TEXT("Wall_Hit"), 3, FVector(60, Rng.FRandRange(-1500.f, 1500.f), 120), .4f, .25f, 4000);
			if (Rules.HitWall(Horde->WallHits * 3)) { Horde->Clear(4200); Say(TEXT("breach"), 0); Banner = TEXT("WALL BREACHED"); BannerNote = TEXT("The repair came out of your cash box"); BannerAge = 0; Fx->PlayUI(TEXT("Wall_Breach"), .8f); }
		}
		else if (Horde->AtWall() < 3) Rules.Repair(4 * H);
		Yard->Advance(H);
	}
	Pile->Advance(Dt, Rules); Fx->Advance(Dt); Scenery->ShowWaiting(Rules.HordeLeft(), Horde->Alive()); Announce(); Guide();
	if (Rules.HordeLeft() <= 0 && !bWon) { bWon = true; Say(TEXT("win"), 0); Fx->PlayUI(TEXT("Unlock_Chime"), .7f); UGameplayStatics::DeleteGameInSlot(GSlot, 0); if (auto* P = Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(this, 0))) if (!bBot) { P->SetMenu(true); int32 T = 0; if (FParse::Value(FCommandLine::Get(), TEXT("wcleft="), T)) { UGameplayStatics::SetGamePaused(this, false); WinShotIn = 2; } } }
	if (bBot && bWon && QuitAt > 0) QuitAt = .1f;
	if (bBot) Bot(Dt); else if ((SaveIn -= Dt) <= 0) { SaveIn = 45; if (!StressTest) SaveNow(); }
	if (GhostStep >= 0) Ghost(Dt);
	Shots(float(Real));
}

// ---------------------------------------------------------------- automated checks
void AWCGameMode::Shots(float Real)
{
	static float ProfileIn = FParse::Param(FCommandLine::Get(), TEXT("wcprofile")) ? 24.f : 1e9f; if ((ProfileIn -= Real) <= 0) { ProfileIn = 1e9f; if (GEngine) GEngine->Exec(GetWorld(), TEXT("ProfileGPU")); }
	if (WinShotIn > 0 && (WinShotIn -= Real) <= 0) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Shots/win.png"), true, false);
	PerfTime += Real; PerfWorst = FMath::Max(PerfWorst, double(Real)); ++PerfFrames;
	if ((PerfIn -= Real) <= 0)
	{
		PerfIn = 10; const FPlatformMemoryStats M = FPlatformMemory::GetStats(); const State& S = Rules.Get();
		UE_LOG(LogWC, Display, TEXT("PERF %.1f fps avg, worst %.1f ms, mem %.0f MB | t %.1f min left %lld money %.0f xp %lld layer %d machines %d/%d/%d breaches %lld wall %.0f ease %.2f | %s | %s"), PerfFrames / PerfTime, PerfWorst * 1000, M.UsedPhysical / 1048576., S.time / 60, (long long)Rules.HordeLeft(), S.money, (long long)S.xp, Rules.DeepestLayer() + 1, S.machines[0], S.machines[1], S.machines[2], (long long)S.breaches, S.wall, S.ease, *Horde->DebugLine(), *Yard->DebugLine());
		PerfTime = 0; PerfFrames = 0; PerfWorst = 0;
	}
	auto* P = Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(this, 0)); auto* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (ShotEvery > 0 && P && PC && (ShotIn -= Real) <= 0)
	{
		// A fixed tour of the places that have to look right.
		struct FView { FVector At; FRotator Look; int32 Mode = 0; };       // 1-4: at the turret with that gun, 5: the shop
		static const FView V[] = {{FVector(-2950, -900, 160), FRotator(2, 148, 0)}, {FVector(-2500, 1500, 230), FRotator(-9, -62, 0)}, {FVector(-2250, -900, 220), FRotator(-6, 32, 0)}, {FVector(-1050, 180, 170), FRotator(3, 0, 0)}, {FVector(-260, -760, 330), FRotator(-12, 62, 0)},
			{FVector(-190, 700, 330), FRotator(-2, -22, 0)}, {FVector(900, -1100, 330), FRotator(-6, 150, 0)}, {FVector(-3300, -1500, 900), FRotator(-14, 24, 0)}, {FVector(1500, 500, 260), FRotator(-3, -20, 0)}};
		static const FView V2[] = {{FVector(-2650, 1900, 330), FRotator(4, -152, 0)}, {FVector(-3000, -250, 170), FRotator(-14, 146, 0)}, {FVector(-2700, 1100, 260), FRotator(-4, -140, 0)}, {FVector(20, 420, 330), FRotator(-24, -28, 0)}, {FVector(420, -500, 190), FRotator(0, 20, 0)},
			{FVector(-144, 0, 250), FRotator(-9, 4, 0), 1}, {FVector(-144, 0, 250), FRotator(-9, -14, 0), 2}, {FVector(-144, 0, 250), FRotator(-6, 14, 0), 3}, {FVector(-144, 0, 250), FRotator(-6, 0, 0), 4}, {FVector(-1050, 180, 170), FRotator(3, 0, 0), 5}, {FVector(-1050, 180, 170), FRotator(3, 0, 0), 6}};
		static const bool bTwo = FParse::Param(FCommandLine::Get(), TEXT("wctour2")); static const bool bThree = FParse::Param(FCommandLine::Get(), TEXT("wctour3"));
		static const FView V3[] = {{FVector(-1500, -1250, 170), FRotator(-6, -50, 0)}, {FVector(-1150, -1300, 170), FRotator(-8, -20, 0)}, {FVector(-450, -1150, 170), FRotator(-8, -140, 0)}, {FVector(-1750, -1050, 170), FRotator(-10, 150, 0)}, {FVector(-900, -1100, 170), FRotator(-6, 175, 0)}, {FVector(-2500, -700, 170), FRotator(-6, -20, 0)}, {FVector(-700, -900, 560), FRotator(-28, -120, 0)}};
		const FView* Tour = bThree ? V3 : bTwo ? V2 : V;
		const int32 N = bThree ? UE_ARRAY_COUNT(V3) : bTwo ? UE_ARRAY_COUNT(V2) : UE_ARRAY_COUNT(V), k = ShotIndex % (N + 1);
		if (ShotIndex > 0) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("Shots/shot_%02d.png"), ShotIndex - 1), true, false);
		ShotIn = ShotEvery; ++ShotIndex; NextView = k < N ? k : -1; if (NextView >= 0) { NextAt = Tour[k].At; NextLook = Tour[k].Look; NextMode = Tour[k].Mode; } else NextMode = 0; bMoveView = true;
	}
	else if (bMoveView && P && PC && ShotIn < ShotEvery - .15f)
	{
		bMoveView = false;                                       // one beat later, so the picture above is of the old view
		if (NextMode != 6 && P->bMenuOpen) P->SetMenu(false); P->SetShop(NextMode == 5); if (NextMode == 6) { P->SetMenu(true); UGameplayStatics::SetGamePaused(this, false); }
		if (NextView >= 0 && NextMode >= 1 && NextMode <= 4) { P->SetTurret(Gun(int(Gun::MachineGun) + NextMode - 1)); P->ManTurret(true); PC->SetControlRotation(NextLook); }
		else if (NextView >= 0) { P->ManTurret(false); P->SetActorEnableCollision(false); P->DisableForShots(); P->SetActorLocation(NextAt - FVector(0, 0, 76)); PC->SetControlRotation(NextLook); }
		else P->ManTurret(true);
	}
	if (NextMode >= 1 && NextMode <= 4 && P && PC && !bMoveView) P->FireTurret(NextLook.Vector());
	if (QuitAt > 0 && GetWorld()->GetRealTimeSeconds() > QuitAt) { UE_LOG(LogWC, Display, TEXT("WC RUN COMPLETE")); FPlatformMisc::RequestExit(false); QuitAt = 0; }
}

void AWCGameMode::Ghost(float Dt)
{
	// Works through a first shift by pressing real keys, and reports each step. Proves the routes, prompts and controls.
	auto* P = Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(this, 0)); auto* PC = UGameplayStatics::GetPlayerController(this, 0); if (!P || !PC) return;
	GhostTime += Dt; const State& S = Rules.Get(); const FVector Me = P->GetActorLocation(); P->Ghost.Reset();
	auto Next = [&](const FString& What, bool bOk) { static const bool bPics = FParse::Param(FCommandLine::Get(), TEXT("wcpics")); if (bPics) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("Shots/shot_%02d.png"), GhostStep), true, false); UE_LOG(LogWC, Display, TEXT("GHOST %s %s (%.1f s) at %s bucket %d xp %lld front556 %lld prompt '%s'"), bOk ? TEXT("ok  ") : TEXT("FAIL"), *What, GhostTime, *Me.ToCompactString(), P->InBucket(), (long long)S.xp, (long long)S.front[0], *P->Prompt); ++GhostStep; GhostTime = 0; };
	auto Walk = [&](const FVector& To, float Near, const TCHAR* What) { const FVector D = To - Me; PC->SetControlRotation(FRotator(0, D.Rotation().Yaw, 0)); if (D.Size2D() < Near) Next(What, true); else if (GhostTime > 14) Next(What, false); else P->Ghost.Add(EKeys::W); };
	const FVector Bay = AWCYard::BayPos(Round::R556), Pile3 = AWCYard::PilePos() + FVector(1120, -500, 0);
	switch (GhostStep)
	{
	case 0: if (GhostTime > 2) Next(TEXT("spawned"), Me.Z > 60 && Me.Z < 130); break;
	case 1: Walk(Pile3 + FVector(-60, 0, 0), 240, TEXT("walked to the pile")); break;
	case 2: PC->SetControlRotation(((AWCYard::PilePos() + FVector(700, -300, 40)) - P->Camera->GetComponentLocation()).Rotation()); if (P->bCanDig) P->Ghost.Add(EKeys::LeftMouseButton); else P->Ghost.Add(EKeys::W); if (P->InBucket() >= Rules.BucketSize()) Next(TEXT("filled the bucket"), true); else if (GhostTime > 12) Next(TEXT("filled the bucket"), false); break;
	case 3: Walk(FVector(-1750, 1080, 0), 60, TEXT("walked to the 5.56 bay")); break;
	case 4: if (GhostTime > 1.5f) Next(TEXT("5.56 poured itself in"), P->Bucket[0] == 0 && S.xp > 0); break;
	case 5: Walk(FVector(-1750, 720, 0), 60, TEXT("walked to the 9mm bay")); break;
	case 6: if (GhostTime > 1.5f) Next(TEXT("9mm poured itself in"), P->Bucket[1] == 0); break;
	case 7: Walk(FVector(-1750, 0, 0), 60, TEXT("walked to the 7.62 bay")); break;
	case 8: Walk(AWCYard::ScrapPos() + FVector(160, 60, 0), 90, TEXT("walked to scrap")); break;
	case 9: if (GhostTime > 1.5f) Next(TEXT("bucket is empty"), P->InBucket() == 0); break;
	case 10: Walk(FVector(-1750, -900, 0), 90, TEXT("round the end")); break;
	case 11: Walk(FVector(-1750, 900, 0), 60, TEXT("back along the bays")); break;
	case 12: Walk(FVector(-1290, 900, 0), 60, TEXT("through the gap between bays")); break;
	case 13: Walk(FVector(-1290, 1000, 0), 40, TEXT("to the front of the 5.56 bay")); break;
	case 14: P->Ghost.Add(EKeys::E); if (P->InBucket() >= Rules.BucketSize()) Next(TEXT("took 5.56"), P->bCarrying); else if (GhostTime > 5) Next(TEXT("took 5.56"), false); break;
	case 15: Walk(FVector(-400, 940, 0), 60, TEXT("walked to the rack")); break;
	case 16: if (GhostTime > 2) Next(TEXT("rack loaded"), P->InBucket() == 0); break;
	case 17: Walk(FVector(-1250, 900, 0), 60, TEXT("back out of the lane")); break;
	case 18: Walk(FVector(-640, 1400, 0), 60, TEXT("to the ramp")); break;
	case 19: Walk(FVector(-100, 1400, 0), 50, TEXT("up the ramp")); break;
	case 20: Walk(FVector(-130, 120, 0), 60, TEXT("along the walkway")); break;
	case 21: if (GhostTime > .25f && GhostTime - Dt <= .25f) P->GhostTap.Add(EKeys::E); if (GhostTime > .5f) Next(TEXT("manned the turret"), P->bOnTurret); break;
	case 22: { const int32 T = Horde->FindTarget(FVector2D(-98, 0), 9000, 2500, .3f); if (T >= 0) PC->SetControlRotation((Horde->Chest(T) - P->Camera->GetComponentLocation()).Rotation()); if (GhostTime < .1f) GhostWas.X = double(S.kills); P->Ghost.Add(EKeys::LeftMouseButton); if (GhostTime > 8) Next(FString::Printf(TEXT("fired, %d kills"), int32(S.kills - GhostWas.X)), S.kills > GhostWas.X); break; }
	case 23: if (GhostTime > .25f && GhostTime - Dt <= .25f) P->GhostTap.Add(EKeys::E); if (GhostTime > .5f) Next(TEXT("stepped away"), !P->bOnTurret); break;
	case 24: if (GhostTime > .25f && GhostTime - Dt <= .25f) P->GhostTap.Add(EKeys::Tab); if (GhostTime > 1) Next(TEXT("opened requisitions"), P->bShopOpen); break;
	case 25: if (GhostTime > 4) { Next(TEXT("read requisitions"), true); P->SetShop(false); } break;
	default: if (GhostStep == 26) { Next(TEXT("END"), true); QuitAt = .1f; } break;
	}
}

void AWCGameMode::Guide()
{
	// One suggestion at a time. Steps are ticked off by doing them, in any order.
	auto* P = Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return; const State& S = Rules.Get();
	if (P->InBucket() >= 12) Rules.Learn(Lesson::Scoop); if (S.xp >= 12) Rules.Learn(Lesson::Sort); if (P->bOnTurret) Rules.Learn(Lesson::Turret);
	if (Rules.LineRate() > 0) Rules.Learn(Lesson::Line); for (bool b : S.feed) if (b) Rules.Learn(Lesson::Feed);
	int32 k = 0; while (k < int32(Lesson::Count) && Rules.Learned(Lesson(k))) ++k;
	bGoalMark = false; auto Mark = [&](const FVector& At) { GoalAt = At; bGoalMark = true; };
	switch (Lesson(k))
	{
	case Lesson::Scoop: Goal = TEXT("Scoop rounds out of the pile"); Mark(AWCYard::PilePos() + FVector(560, -240, 160)); break;
	case Lesson::Sort: Goal = TEXT("Carry them past the bays. Each bay takes its own."); Mark(AWCYard::BayPos(Round::R556) + FVector(0, 0, 260)); break;
	case Lesson::Rack: if (P->bCarrying && P->InBucket() > 0) { Round R = Round::R556; for (int32 r = 0; r < 7; ++r) if (P->Bucket[r]) R = Round(r); Goal = TEXT("Walk them to the matching rack at the wall"); Mark(AWCYard::RackPos(R) + FVector(0, 0, 170)); }
		else if (P->InBucket() > 0) { Goal = TEXT("Empty the bucket along the bays. Junk goes to scrap."); Mark(P->Bucket[int(Round::Junk)] == P->InBucket() ? AWCYard::ScrapPos() + FVector(0, 0, 170) : AWCYard::BayPos(P->Bucket[1] ? Round::R9mm : P->Bucket[0] ? Round::R556 : Round::R762) + FVector(0, 0, 260)); }
		else { Goal = TEXT("Take 5.56 from its bay. Hold E."); Mark(AWCYard::BayPos(Round::R556) + FVector(0, 0, 260)); } break;
	case Lesson::Turret: Goal = TEXT("Man the turret on the wall"); Mark(AWCYard::TurretPos() + FVector(0, 0, 190)); break;
	case Lesson::Buy: Goal = TEXT("Press Tab and spend something"); break;
	case Lesson::Line: { const TCHAR* Need = !S.machines[0] ? TEXT("a hopper") : !S.machines[1] ? TEXT("a sorter") : TEXT("a belt"); Goal = FString::Printf(TEXT("Buy %s. The line needs all three."), Need); break; }
	case Lesson::Feed: Goal = TEXT("Buy a feed belt so the guns load themselves"); break;
	default: { const int64 n = Rules.RoundsToNextLayer(); Goal = n > 0 ? FString::Printf(TEXT("%s more rounds to reach the layer below"), *Num(n)) : FString(); }
	}
}

void AWCGameMode::Bot(float Dt)
{
	// Plays like a person with ordinary hands: about two rounds a second carried, a purchase now and then, some time on the turret.
	auto* P = Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return; const State& S = Rules.Get();
	const bool bTurret = (Horde->AtWall() > 4 || Rules.Surging()) && S.front[int(kGunDefs[int(P->Turret)].round)] > 0;
	if (bTurret)
	{
		if (!ShotEvery) P->ManTurret(true);
		Gun Best = Gun::MachineGun; for (int32 g = 3; g < kGuns; ++g) if (Rules.TurretAllowed(Gun(g)) && S.front[int(kGunDefs[g].round)] > 5) Best = Gun(g);
		if (Best != P->Turret) P->SetTurret(Best);
		const int32 T = Horde->FindTarget(FVector2D(-98, 0), 6000, 1800, .3f);
		if (T >= 0) { const FVector D = (Horde->Chest(T) - P->EyeOfTurret()).GetSafeNormal(); if (!ShotEvery && P->GetController()) P->GetController()->SetControlRotation(D.Rotation()); P->BotCool(Dt); if (Rng.FRand() < .75f) P->FireTurret(D); }
	}
	else
	{
		if (!ShotEvery) P->ManTurret(false);
		BotCarry += Dt * (2.f + Rules.BucketSize() * .02f);
		while (BotCarry >= 1)
		{
			BotCarry -= 1; int32 Low = -1; for (int32 r = 0; r < 7; ++r) if (!S.feed[r] && Rules.RoundInUse(Round(r)) && S.bay[r] > 20 && S.front[r] < kFrontCap[r] / 4) { Low = r; break; }
			if (Low >= 0) { Rules.Stock(Round(Low), Rules.Draw(Round(Low), 2)); continue; }
			if (BotDigIn-- <= 0) { BotDigIn = 30; BotDig = Pile->FindDigSpot(Rules, Rng, Rules.DeepestLayer()); }
			Round R; if (Rules.Dig(FMath::Min(Pile->LayerAt(BotDig), Rules.DeepestLayer()), Rng.FRand(), R) == Result::Ok) { Pile->Dig(BotDig, 1, Rules); Yard->Deliver(R, 1, AWCYard::BayPos(R) + FVector(-150, 0, 120), true); } else BotDigIn = 0;
		}
	}
	if ((BotThink -= Dt) > 0) return; BotThink = 2.5f;
	// Slowest machine first, then feed belts, then whatever it fancies.
	const int32 Slow = S.machines[0] <= S.machines[1] && S.machines[0] <= S.machines[2] ? 0 : S.machines[1] <= S.machines[2] ? 1 : 2;
	if (S.machines[Slow] < 8 && S.money >= Rules.MachineCost(Machine(Slow)) && Rng.FRand() < .6f) { Rules.BuyMachine(Machine(Slow)); return; }
	if (S.machines[Slow] < 1 && S.guns[0] > 2) return;
	for (int32 r = 0; r < 6; ++r) if (!S.feed[r] && Rules.RoundInUse(Round(r)) && S.money >= kFeedCost[r] && S.bay[r] > 60) { Rules.BuyFeed(Round(r)); return; }
	int32 Pick = -1; float Best = 2;
	for (int32 i = 0; i < Shop.Num(); ++i) if (Shop[i].Column != 2 && Shop[i].Shown() && Shop[i].Can()) { const float C = Rng.FRand(); if (C < Best) { Best = C; Pick = i; } }
	if (Pick >= 0) Shop[Pick].Buy();
}
