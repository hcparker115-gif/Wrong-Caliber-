#include "Game/WCGameMode.h"
#include "Game/WCFx.h"
#include "Game/WCHorde.h"
#include "Game/WCHud.h"
#include "Game/WCPile.h"
#include "Game/WCPlayer.h"
#include "Game/WCScenery.h"
#include "Game/WCYard.h"
#include "Rules/WCAutoYard.h"
#include "WrongCaliber.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

using namespace wc;
static_assert(std::is_trivially_copyable_v<State>, "State is saved as plain bytes");
static constexpr int32 GSaveVersion = 4;
static constexpr int32 GBruteEvery = 24; static constexpr double GBruteHp = 7, GBrutePay = 5, GBruteFrom = 500, GBlow = 3;
static int32 GGhostKeep = -1;                                     // the scripted player survives the level being reopened
static const FString& Slot() { static const FString S = [] { FString V = TEXT("Shift3"); FParse::Value(FCommandLine::Get(), TEXT("wcslot="), V); return V; }(); return S; }      // -wcslot= keeps tests out of the player's save
static void LogState(const TCHAR* What, const State& S) { int64 In = 0; for (int32 i = 0; i < S.nThings; ++i) if (S.things[i].kind == Kind::Bay || S.things[i].kind == Kind::Hopper) In += S.things[i].n; UE_LOG(LogWC, Display, TEXT("SAVECHECK %s sorted %lld dug %lld things %d stored %lld money %.0f xp %lld wall %d time %.0f phase %d"), What, (long long)S.sorted, (long long)(S.dug[0] + S.dug[1] + S.dug[2]), S.nThings, (long long)In, S.money, (long long)S.xp, S.wallN, S.time, int32(S.phase)); }

AWCGameMode::AWCGameMode() { PrimaryActorTick.bCanEverTick = true; DefaultPawnClass = AWCPlayer::StaticClass(); }
AWCGameMode* AWCGameMode::Get(const UObject* W) { return W && W->GetWorld() ? W->GetWorld()->GetAuthGameMode<AWCGameMode>() : nullptr; }
AWCPlayer* AWCGameMode::Player() const { return Cast<AWCPlayer>(UGameplayStatics::GetPlayerPawn(this, 0)); }

void AWCGameMode::BeginPlay()
{
	Super::BeginPlay();
	const TCHAR* Cmd = FCommandLine::Get(); auto Flag = [&](const TCHAR* F) { return FParse::Param(Cmd, F); };
	int32 Seed = int32(FDateTime::Now().GetTicks() & 0x7fffffff); FParse::Value(Cmd, TEXT("wcseed="), Seed); Rng.Initialize(Seed);
	bBot = Flag(TEXT("wcbot")); FParse::Value(Cmd, TEXT("wcshots="), ShotEvery); FParse::Value(Cmd, TEXT("wcquit="), QuitAt); FParse::Value(Cmd, TEXT("wcstress="), StressTest);
	float Speed = 1; if (FParse::Value(Cmd, TEXT("wcspeed="), Speed)) UGameplayStatics::SetGlobalTimeDilation(this, Speed);
	GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Volume"), AWCFx::MasterVolume, GGameUserSettingsIni);
	if (Flag(TEXT("nosound"))) AWCFx::MasterVolume = 0;
	LoadLines(); BuildShop(); UWorld* W = GetWorld();
	Fx = W->SpawnActor<AWCFx>(); Pile = W->SpawnActor<AWCPile>(AWCYard::PilePos(), FRotator::ZeroRotator); Horde = W->SpawnActor<AWCHorde>(); Scenery = W->SpawnActor<AWCScenery>(); Yard = W->SpawnActor<AWCYard>();

	int32 Give = 0, Cal = 1; FParse::Value(Cmd, TEXT("wcgive="), Give); FParse::Value(Cmd, TEXT("wccal="), Cal);
	const bool bStraightIn = bBot || StressTest || Give || Flag(TEXT("wcfresh")); static bool bGhostRan = false; if (Flag(TEXT("wcghost")) && !bGhostRan) { GhostStep = 0; bGhostRan = true; } if (GGhostKeep >= 0) { GhostStep = GGhostKeep; GGhostKeep = -1; }
	auto* Kept = Cast<UWCSave>(UGameplayStatics::LoadGameFromSlot(Slot(), 0)); bHasSave = Kept && Kept->Version == GSaveVersion && Kept->State.Num() == sizeof(State);
	const bool bNew = UGameplayStatics::HasOption(OptionsString, TEXT("fresh"));
	if (!bStraightIn && !bNew && bHasSave) { State St; FMemory::Memcpy(&St, Kept->State.GetData(), sizeof(State)); bLoaded = true; Rules.Restore(St); Pile->Load(Kept->Pile); LogState(TEXT("loaded"), St); }

	// Squares nobody can build on, because something is standing there.
	Fixed.Init(false, GX * GY); TArray<UStaticMeshComponent*> All; Scenery->GetComponents(All);
	for (auto* C : All) if (C->GetCollisionEnabled() != ECollisionEnabled::NoCollision && C->GetStaticMesh())
	{
		const FBox B = C->Bounds.GetBox(); if (B.Min.Z > 150 || B.GetSize().GetMax() > 1500) continue;
		for (int32 y = 0; y < GY; ++y) for (int32 x = 0; x < GX; ++x) { const double X = kX0 + x * kCell, Y = kY0 + y * kCell; if (B.Min.X + 12 < X + kCell && B.Max.X - 12 > X && B.Min.Y + 12 < Y + kCell && B.Max.Y - 12 > Y) Fixed[y * GX + x] = true; }
	}
	MarkGround(); bDemo = !bStraightIn && !bNew && !bHasSave; if (bDemo) Stock(4);      // with no shift to go back to, the title shows a yard at work
	if (bStraightIn) { if (Give) Stock(Give); else { AutoSetup(Rules, Cal); if (StressTest) Stock(6); } }
	KnownLayer = Rules.DeepestLayer(); for (int32 k = 0; k < kKinds; ++k) KnownKind[k] = Rules.Unlocked(Kind(k));
	Yard->Setup(&Rules, Horde, Pile, Fx);
	Horde->OnKill = [this](const FVector& At, bool bBrute) { Rules.Kill(Rules.KillPay() * (bBrute ? GBrutePay : 1)); MoneyFlash = GetWorld()->GetTimeSeconds(); Fx->PlayUI(TEXT("Money_Tick"), .10f, .5f); if (bBrute) Fx->PlayUI(TEXT("Unlock_Chime"), .18f, 1); };
	if (StressTest) { Horde->WallMinY = -2350; Horde->WallMaxY = 2350; for (int32 i = 0; i < StressTest; ++i) Horde->Spawn(1e6f, 90, false, Rng.FRandRange(-2200.f, 2200.f)); Horde->Warm(600); }
	if (GEngine && GEngine->GameViewport && !Flag(TEXT("wcnohud"))) { SAssignNew(Hud, SWCHud).Game(this); GEngine->GameViewport->AddViewportWidgetContent(Hud.ToSharedRef(), 10); }
	if (auto* P = Player()) { P->Fresh(); const State& St = Rules.Get(); if (bLoaded && St.handMag >= 0) { P->Mag = St.handMag; P->Pocket = St.handPocket; P->EmpBox = St.gunBox; } }
	if (bLoaded && Rules.Get().phase == Phase::Work) { const int32 N = FMath::Min(Rules.Get().crowd, AWCHorde::MaxSlots - 200); Horde->WallMinY = float(SectionY(Rules.Get().wallA)) - 190; Horde->WallMaxY = float(SectionY(Rules.Get().wallA + Rules.Get().wallN - 1)) + 190; for (int32 i = 0; i < N; ++i) SpawnOne(); Horde->Warm(1800); }      // they waited
	if (bStraightIn || (Flag(TEXT("wcresume")) && bHasSave)) Resume(); else OpenPage(bNew ? EWCPage::Choose : EWCPage::Title);
	ShotIn = 6;
}

void AWCGameMode::EndPlay(const EEndPlayReason::Type Why)
{
	if (Why != EEndPlayReason::LevelTransition) SaveNow();
	if (Hud && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Hud.ToSharedRef());
	Hud.Reset(); Super::EndPlay(Why);
}

// ---------------------------------------------------------------- screens
void AWCGameMode::OpenPage(EWCPage P)
{
	if (P == EWCPage::Settings) SettingsFrom = Page;
	const bool bKeepView = P == EWCPage::Settings || (P == EWCPage::Pause); Page = P; if (!bKeepView) bCine = true; if (P == EWCPage::Pause) bCine = false;
	if (P == EWCPage::Title) { CineAt = FVector(-1960, -1080, 150); CineLook = FRotator(1.5f, 58, 0); CineFov = 62; }
	if (P == EWCPage::Choose) { const FVector At = AWCScenery::IssueAt(); CineAt = At + FVector(-300, 0, 214); CineLook = FRotator(-21, 0, 0); CineFov = 68; PickHover = 1; }
	if (P == EWCPage::Report) { CineAt = FVector(-2300, -900, 420); CineLook = FRotator(-13, 152, 0); CineFov = 74; }
	Scenery->ShowIssue(P == EWCPage::Choose);
	if (auto* Pl = Player()) { Pl->SetShop(false); Pl->SyncCursor(); }
	UGameplayStatics::SetGamePaused(this, P == EWCPage::Pause || (P == EWCPage::Settings && SettingsFrom == EWCPage::Pause));
}
void AWCGameMode::Resume()
{
	Page = EWCPage::None; bCine = false; Scenery->ShowIssue(false); UGameplayStatics::SetGamePaused(this, false); auto* P = Player(); if (!P) return;
	if (Rules.Get().phase == Phase::Build) P->SetPlan(true);
	P->SyncCursor();
}
void AWCGameMode::Back()
{
	switch (Page)
	{
	case EWCPage::Settings: GConfig->Flush(false, GGameUserSettingsIni); OpenPage(SettingsFrom); break; case EWCPage::Pause: Resume(); break;
	case EWCPage::Choose: if (bHasSave) ToTitle(); else OpenPage(EWCPage::Title); break; default: break;
	}
}
// A clean level is the surest way to a clean yard. The old save stays until the new shift is under way.
void AWCGameMode::NewShift() { if (Rules.Get().phase == Phase::Choose && Rules.Dug() == 0) OpenPage(EWCPage::Choose); else { GGhostKeep = GhostStep; UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)), true, TEXT("fresh")); } }
void AWCGameMode::ToTitle() { SaveNow(); UGameplayStatics::SetGamePaused(this, false); UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this))); }
void AWCGameMode::Pick(int32 Cal)
{
	Rules.Begin(Cal); MarkGround(); BuildStep = -1; auto* P = Player(); if (P) { P->Fresh(); P->SetActorLocation(FVector(-1000, 100, 95)); P->PlanAt = FVector2D(-560, 200); P->PlanHigh = 1950; } Resume(); Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}
void AWCGameMode::ClockIn()
{
	if (!Rules.ReadyToWork()) return; Rules.StartWork(); auto* P = Player(); if (!P) return; P->Fresh(); P->SetActorLocation(FVector(-950, 100, 95)); if (P->GetController()) P->GetController()->SetControlRotation(FRotator(-3, 172, 0));
	KnownLayer = 0; for (int32 k = 0; k < kKinds; ++k) KnownKind[k] = Rules.Unlocked(Kind(k));
	P->SyncCursor(); SpawnOne(3300); Announce(TEXT("CLOCKED IN"), TEXT("Sort everything. Stay alive while you do it.")); Say(TEXT("start"), 0); Fx->PlayUI(TEXT("Unlock_Chime"), .35f); SaveNow();
}

// Test runs and the yard behind the title leave the player's own shift alone.
bool AWCGameMode::MaySave() const
{
	static const bool bTest = [] { const TCHAR* C = FCommandLine::Get(); int32 G = 0; return (FParse::Param(C, TEXT("wcfresh")) || FParse::Param(C, TEXT("wcghost")) || FParse::Value(C, TEXT("wcgive="), G)) && !FParse::Param(C, TEXT("wcsave")); }();
	return !bTest && !bBot && !StressTest && !bTour && !bDemo;
}
void AWCGameMode::SaveNow()
{
	const Phase Ph = Rules.Get().phase; if (!Pile || !Yard || !MaySave() || (Ph != Phase::Work && Ph != Phase::Build)) return;
	std::array<int, kRounds> Fresh{}, Kept{}; Yard->InGrabs(Fresh); Remember(); for (int32 r = 0; r < kRounds; ++r) (bKeptSorted ? Kept : Fresh)[r] += KeptBucket[r];      // the player may already be gone when the window is closed
	State St = Rules.Settled(Fresh, Kept); St.crowd = Horde->Alive(); St.handMag = KeptMag; St.handPocket = KeptPocket; St.gunBox = KeptBox; auto* S = Cast<UWCSave>(UGameplayStatics::CreateSaveGameObject(UWCSave::StaticClass())); S->Version = GSaveVersion;
	S->State.SetNumUninitialized(sizeof(State)); FMemory::Memcpy(S->State.GetData(), &St, sizeof(State)); Pile->Save(S->Pile); bHasSave = UGameplayStatics::SaveGameToSlot(S, Slot(), 0); LogState(TEXT("saved"), St);
}

void AWCGameMode::Remember() { if (auto* P = Player()) { KeptBucket = P->Bucket; bKeptSorted = P->bSortedLoad; KeptMag = P->Mag; KeptPocket = P->Pocket; KeptBox = P->EmpBox; } }

void AWCGameMode::LoadLines()
{
	FString Text; TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/lines.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return;
	for (const TCHAR* C : {TEXT("start"), TEXT("jam"), TEXT("breach"), TEXT("lowWall"), TEXT("idle"), TEXT("buyUpgrade"), TEXT("manGun"), TEXT("firstHopper"), TEXT("firstSorter"), TEXT("scrap"), TEXT("win")})
	{
		const TArray<TSharedPtr<FJsonValue>>* A; if (Root->TryGetArrayField(FStringView(C), A)) for (auto& V : *A) Lines.FindOrAdd(C).Add(V->AsString());
	}
}
void AWCGameMode::Say(const FString& C, float MinGap)
{
	const double Now = GetWorld()->GetTimeSeconds(); auto* L = Lines.Find(C); if (!L || L->IsEmpty()) return;
	if (double* T = LastSaid.Find(C)) if (Now - *T < MinGap) return;
	int32& Last = LastLine.FindOrAdd(C, -1); int32 k = Rng.RandRange(0, L->Num() - 1); if (k == Last) k = (k + 1) % L->Num(); Last = k;
	Caption = (*L)[k]; CaptionAge = 0; LastSaid.Add(C, Now); LastAny = Now;
}
const TCHAR* AWCGameMode::HeatName(int32 L) { static const TCHAR* N[] = {TEXT("QUIET"), TEXT("NOTICED"), TEXT("TALKED ABOUT"), TEXT("BUSY"), TEXT("CROWDED"), TEXT("CONGESTED"), TEXT("STANDING ROOM ONLY")}; return N[FMath::Clamp(L, 0, 6)]; }
const TCHAR* AWCGameMode::HeatNote(int32 L) { static const TCHAR* N[] = {TEXT("Normal staffing."), TEXT("Enquiries received."), TEXT("Word has got round."), TEXT("Please use both lanes."), TEXT("They are bringing friends."), TEXT("No further parking."), TEXT("Every one of them heard that.")}; return N[FMath::Clamp(L, 0, 6)]; }

// ---------------------------------------------------------------- requisitions
static FString Money(double V) { return TEXT("$") + FText::AsNumber(int64(FMath::CeilToDouble(V))).ToString(); }
static FString Num(int64 V) { return FText::AsNumber(V).ToString(); }
static FString U8(const char* S) { return FString(UTF8_TO_TCHAR(S)); }

void AWCGameMode::BuildShop()
{
	Shop.Reset(); auto Yes = [] { return true; };
	// Two ladders, shown whole, so the end is visible from the beginning.
	for (int32 t = 0; t < kHandTiers; ++t)
	{
		auto D = [this, t]() -> const HandDef& { return kHandDefs[Rules.Get().start][t]; };
		Shop.Add({0, [=] { return U8(D().name); }, [=] { return FString::Printf(TEXT("%s, %d in the magazine, %.0f a second"), D().automatic ? TEXT("Automatic") : TEXT("Single shot"), D().magazine, D().shotsPerSec); },
			[=, this] { const int32 H = Rules.Get().handTier; return t < H ? FString(TEXT("Handed in")) : t == H ? FString(TEXT("In your hand")) : Rules.Get().xp < D().xp ? Num(D().xp) + TEXT(" XP") : Money(D().cost); },
			[=, this] { return t == Rules.Get().handTier + 1 && Rules.Get().xp >= D().xp && Rules.Get().money >= D().cost; }, Yes, [=, this] { return t <= Rules.Get().handTier; }, [=, this] { return t == Rules.Get().handTier + 1 ? Rules.BuyHand() : Result::Locked; }});
	}
	for (int32 t = 0; t < kEmplacements; ++t)
	{
		static const TCHAR* Notes[] = {TEXT("Rolls along the wall. Bring your own water"), TEXT("Lighter, faster, hotter"), TEXT("Two hands, one opinion"), TEXT("Six barrels, all of them busy"), TEXT("One slug at a time. One is usually enough")};
		const EmplacementDef& D = kEmplacementDefs[t];
		Shop.Add({1, [&D] { return U8(D.name) + TEXT("  ") + U8(D.year); }, [&D, t] { return FString::Printf(TEXT("%s only. %s"), *U8(kRoundDefs[int(D.round)].name), Notes[t]); },
			[=, this, &D] { const int32 H = Rules.Get().emplacement; return t < H ? FString(TEXT("In a museum")) : t == H ? FString(TEXT("On the wall")) : Rules.Get().xp < D.xp ? Num(D.xp) + TEXT(" XP") : Money(D.cost); },
			[=, this, &D] { return t == Rules.Get().emplacement + 1 && Rules.Get().xp >= D.xp && Rules.Get().money >= D.cost; }, Yes, [=, this] { return t <= Rules.Get().emplacement; }, [=, this] { return t == Rules.Get().emplacement + 1 ? Rules.BuyEmplacement() : Result::Locked; }});
	}
	for (int32 g = 0; g < kTurretKinds; ++g)
	{
		const Kind K = Kind(int(Kind::T556) + g);
		Shop.Add({2, [=, this] { return FString::Printf(TEXT("%s, mark %d"), *U8(kKindDefs[int(K)].name), FMath::Min(3, Rules.Get().tier[g] + 2)); }, [=, this] { const int32 T = FMath::Min(2, Rules.Get().tier[g] + 1); return FString::Printf(TEXT("All of them. Damage x%.1f, rate x%.2f"), kTierDamage[T], kTierRate[T]); },
			[=, this] { return Rules.Get().tier[g] >= 2 ? FString(TEXT("Fitted")) : Rules.Get().xp < Rules.TierXp(K) ? Num(Rules.TierXp(K)) + TEXT(" XP") : Money(Rules.TierCost(K)); },
			[=, this] { return Rules.Get().tier[g] < 2 && Rules.Get().xp >= Rules.TierXp(K) && Rules.Get().money >= Rules.TierCost(K); }, [=, this] { return Rules.Get().owned[int(K)] > 0; }, [=, this] { return Rules.Get().tier[g] >= 2; }, [=, this] { return Rules.BuyTier(K); }});
	}
	static const TCHAR* WNote[] = {TEXT(""), TEXT("Concrete, with wire in front"), TEXT("Riveted steel and spikes")};
	Shop.Add({2, [this] { return FString::Printf(TEXT("Wall, grade %d"), FMath::Min(3, Rules.Get().wallTier + 2)); }, [this] { return FString(WNote[FMath::Min(2, Rules.Get().wallTier + 1)]); },
		[this] { const int32 T = Rules.Get().wallTier + 1; return T > 2 ? FString(TEXT("Fitted")) : Rules.Get().xp < kWallXp[T] ? Num(kWallXp[T]) + TEXT(" XP") : Money(kWallCost[T]); },
		[this] { const int32 T = Rules.Get().wallTier + 1; return T <= 2 && Rules.Get().xp >= kWallXp[T] && Rules.Get().money >= kWallCost[T]; }, Yes, [this] { return Rules.Get().wallTier >= 2; }, [this] { return Rules.BuyWall(); }});
	for (int32 p = 0; p < kPerks; ++p)
		Shop.Add({3, [=, this] { return FString::Printf(TEXT("%s  %d/%d"), *U8(kPerkDefs[p].name), Rules.Get().perks[p], kPerkDefs[p].max); }, [=] { return U8(kPerkDefs[p].note); },
			[=, this] { return Rules.Get().perks[p] >= kPerkDefs[p].max ? FString(TEXT("Fitted")) : Money(Rules.PerkCost(Perk(p))); }, [=, this] { return Rules.Get().perks[p] < kPerkDefs[p].max && Rules.Get().money >= Rules.PerkCost(Perk(p)); }, Yes, [=, this] { return Rules.Get().perks[p] >= kPerkDefs[p].max; }, [=, this] { return Rules.BuyPerk(Perk(p)); }});
}
bool AWCGameMode::AnyToBuy() const { for (auto& I : Shop) if (I.Shown() && I.Can()) return true; return false; }
bool AWCGameMode::Buy(int32 i)
{
	if (!Shop.IsValidIndex(i)) return false;
	const int32 Gun = Rules.Get().emplacement; const bool Ok = Shop[i].Buy() == Result::Ok; if (Ok) Rules.Learn(Lesson::Buy); Fx->PlayUI(Ok ? TEXT("Purchase_Clunk") : TEXT("Error_Buzz"), Ok ? .5f : .2f);
	if (Ok) { if (Rules.Get().emplacement != Gun) { const auto& D = kEmplacementDefs[Rules.Get().emplacement]; Announce(U8(D.name).ToUpper(), Gun < 0 ? TEXT("On the wall. Climb a ramp, press E, roll it with A and D.") : FString::Printf(TEXT("%s. Feed it %s."), *U8(D.year), *U8(kRoundDefs[int(D.round)].name))); if (auto* P = Player()) P->EmpBox = 0; } else Say(TEXT("buyUpgrade"), 60); }
	return Ok;
}

// ---------------------------------------------------------------- the shift
void AWCGameMode::MarkGround()
{
	for (int32 y = 0; y < GY; ++y) for (int32 x = 0; x < GX; ++x) Rules.SetBlocked(x, y, Fixed[y * GX + x] || Pile->HeightAt(FVector(CellX(x), CellY(y), 0)) > 24);
}
float AWCGameMode::PickY()
{
	// Seven in ten go where it is loud. The rest just wander.
	const State& S = Rules.Get(); const int32 A = S.wallA, N = FMath::Max(1, S.wallN); int32 k = A + Rng.RandRange(0, N - 1); float Sum = 0; for (int32 i = A; i < A + N; ++i) Sum += S.heat[i];
	if (Sum > .5f && Rng.FRand() < .7f) { float u = Rng.FRand() * Sum; for (int32 i = A; i < A + N; ++i) if ((u -= S.heat[i]) <= 0) { k = i; break; } }
	return float(SectionY(k)) + Rng.FRandRange(-190.f, 190.f);
}
void AWCGameMode::SpawnOne(float FromX)
{
	const State& S = Rules.Get(); const bool B = S.felt > GBruteFrom && ++Spawned % GBruteEvery == 0; const float Pace = 95 + FMath::Min(45.f, float(S.time) / 40);
	Horde->Spawn(float(Rules.ZombieHealth() * (B ? GBruteHp : 1)), Pace * (B ? .7f : Rules.Rushing() ? 1.25f : 1.f), B, PickY(), FromX > 0 ? FromX : AWCHorde::SpawnX);
}

void AWCGameMode::Listen()
{
	// What the rules have to report since last time.
	auto* P = Player();
	for (const auto& E : Rules.events) switch (E.type)
	{
	case Rules::Event::Sorted: Yard->Sorted(E.round, E.a, E.b); XpFlash = GetWorld()->GetTimeSeconds(); break;
	case Rules::Event::Removed: if (P && P->Held >= 0) P->CancelTool(); break;
	case Rules::Event::Loose: { Yard->LooseN += E.a; static double Last = -100; const double Now = GetWorld()->GetTimeSeconds(); if (Now - Last > 90 || Now < Last) { Last = Now; Toast(FString::Printf(TEXT("%s reached the scrap bin. It went back on the pile."), *WCA::RoundName(E.round).ToString())); } break; }
	case Rules::Event::HeatUp: HeatFlash = GetWorld()->GetTimeSeconds(); Fx->PlayUI(TEXT("Purchase_Clunk"), .35f); break;
	}
	Rules.events.clear();
}

void AWCGameMode::Watch()
{
	const State& S = Rules.Get(); if (S.phase != Phase::Work) return;
	for (int32 k = 0; k < kKinds; ++k) if (!KnownKind[k] && Rules.Unlocked(Kind(k))) { KnownKind[k] = true; if (Kind(k) != Kind::Wall) { Announce(U8(kKindDefs[k].name).ToUpper() + TEXT(" APPROVED"), TEXT("Place it from the build view (B)")); Fx->PlayUI(TEXT("Unlock_Chime"), .35f); } }
	if (Rules.DeepestLayer() > KnownLayer) { KnownLayer = Rules.DeepestLayer(); Announce(FString::Printf(TEXT("LAYER %d REACHED"), KnownLayer + 1), KnownLayer == 1 ? TEXT("7.62 from here down. It will need a bay.") : TEXT(".50 cal, 40mm and something that hums")); Fx->PlayUI(TEXT("Unlock_Chime"), .35f); }
	const bool bLow = Rules.WallLow() < .3; if (bLow && !bLowWall) Say(TEXT("lowWall"), 50); bLowWall = bLow;
	for (int32 i = 0; i < S.nThings; ++i) if (IsLane(S.things[i].kind) && Rules.StuckWhy(i) == 2) { Say(TEXT("jam"), 90); break; }
	if (GetWorld()->GetTimeSeconds() - LastAny > 110) Say(TEXT("idle"), 100);
}

void AWCGameMode::Tick(float Dt)
{
	Super::Tick(Dt); if (!Yard) return; auto* P = Player();
	const double Real = FApp::GetDeltaTime(); CaptionAge += float(Real); BannerAge += float(Real); ToastAge += float(Real); const State& S = Rules.Get();
	// Long frames and sped-up test runs are cut into short steps so nothing walks through the wall.
	const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Dt / .05f), 1, 8); const float H = Dt / Steps; const double Clock = GetWorld()->GetTimeSeconds() - Dt;
	if (S.wallN && !StressTest) { Horde->WallMinY = float(SectionY(S.wallA)) - 190; Horde->WallMaxY = float(SectionY(S.wallA + S.wallN - 1)) + 190; }
	const bool bHeld = Page == EWCPage::Title || Page == EWCPage::Choose || (Page == EWCPage::Settings && SettingsFrom == EWCPage::Title);      // nothing happens behind the title but light
	for (int32 i = 0; i < Steps; ++i)
	{
		if (!bHeld)
		{
			Rules.Step(H); SpawnAcc += float(Rules.Pressure()) * H; while (SpawnAcc >= 1) { SpawnAcc -= 1; if (!StressTest && Horde->Alive() < Rules.AliveCap()) SpawnOne(); }
			Horde->Advance(H, Clock + H * (i + 1), i == Steps - 1); double Hits = 0;
			for (int32 k = 0; k < kSections; ++k) if (Horde->SectionHits[k] > 0 && !StressTest)
			{
				Hits += Horde->SectionHits[k]; Fx->Play(TEXT("Wall_Hit"), 3, FVector(60, SectionY(k), 120), .35f, .3f, 3500);
				if (Rules.HitWall(k, Horde->SectionHits[k] * GBlow)) { Horde->Clear(4200); Say(TEXT("breach"), 0); Announce(TEXT("WALL BREACHED"), TEXT("The repair came out of your cash box")); Fx->PlayUI(TEXT("Wall_Breach"), .6f); break; }
			}
			Yard->Advance(H);
		}
	}
	if (bHeld && bDemo && Page != EWCPage::Choose && Rules.Unsorted() > 3000) { for (int32 i = 0; i < Steps; ++i) { Rules.Step(H); Yard->Advance(H); } } else if (bHeld) Yard->Advance(Page == EWCPage::Title ? .0001f : H);
	if ((SlowTick -= Dt) <= 0) { SlowTick = 2; Pile->Reconcile(Rules); MarkGround(); Horde->Follow([this] { return PickY(); }, .18f); Watch(); }
	if (const int32 Key = S.wallA * 100 + S.wallN; Key != KnownWall) { KnownWall = Key; Scenery->FitWall(S.wallA, S.wallN); }
	Listen(); Pile->Advance(Dt, Rules); Fx->Advance(Dt); Scenery->ShowWaiting(FMath::Clamp((float(Rules.Pressure()) - 2.f) / 9, 0.f, 1.f)); Guide();
	if (Page == EWCPage::Choose) Scenery->TurnIssue(PickHover, float(Real));
	if (S.phase == Phase::Done && !bDone) { bDone = true; Say(TEXT("win"), 0); Fx->PlayUI(TEXT("Unlock_Chime"), .6f); Announce(TEXT("PILE CLEARED"), TEXT("The floor has been located.")); if (MaySave()) { UGameplayStatics::DeleteGameInSlot(Slot(), 0); bHasSave = false; } Turning = 5; Horde->Clear(6000); }
	if (Turning > 0 && (Turning -= Dt) <= 0) { if (P) { P->ManGun(false); P->SetPlan(false); } if (!bBot) OpenPage(EWCPage::Report); }
	if (bBot) { Bot(Dt); if (bDone && QuitAt > 0 && Turning <= 0) QuitAt = .1f; } else if ((SaveIn -= Dt) <= 0) { SaveIn = 45; SaveNow(); }
	Remember(); if (GhostStep >= 0) Ghost(Dt);
	Shots(float(Real));
}

void AWCGameMode::Guide()
{
	// One thing at a time. Steps are ticked off by doing them, in any order.
	bGoalMark = false; Goal.Reset(); auto* P = Player(); const State& S = Rules.Get(); if (!P || Page != EWCPage::None) return;
	if (S.phase == Phase::Build)
	{
		const Kind Gun = HandTurret(S.start); const int32 Step = S.wallN < 3 ? 0 : S.spare[int(Gun)] ? 1 : S.spare[int(Kind::Hopper)] ? 2 : 3;
		if (Step != BuildStep && P->Held < 0) { BuildStep = Step; P->SetTool(Step == 0 ? Kind::Wall : Step == 1 ? Gun : Step == 2 ? Kind::Hopper : Kind::None); }
		Goal = Step == 0 ? FString::Printf(TEXT("Stand the wall. %d of 3 sections."), S.wallN) : Step == 1 ? FString(TEXT("Put your turret on the wall")) : Step == 2 ? FString(TEXT("Place your hopper. It feeds turrets within six metres.")) : FString(TEXT("Move anything you like, then clock in")); return;
	}
	if (S.phase != Phase::Work) return;
	if (P->InBucket() >= 12) Rules.Learn(Lesson::Scoop); if (S.sorted >= 12) Rules.Learn(Lesson::Sort); for (int32 i = 0; i < S.nThings && !Rules.Learned(Lesson::Feed); ++i) if (S.things[i].kind == Kind::Hopper && Rules.Fed(i)) Rules.Learn(Lesson::Feed);
	int32 k = 0; while (k < int32(Lesson::Count) && Rules.Learned(Lesson(k))) ++k;
	auto Mark = [&](const FVector& At) { GoalAt = At; bGoalMark = !P->bPlan; }; auto Over = [&](int32 i, float Z) { return Yard->Where(S.things[i]) + FVector(0, 0, Z); };
	// Something in play has nowhere to go: that comes first.
	if (k > int32(Lesson::Sort)) for (int32 r = 0; r < 7; ++r) if (Rules.LayerOpen(kRoundDefs[r].layer) && Rules.FindBay(Round(r)) < 0 && (kRoundDefs[r].layer > 0 || P->Bucket[r])) { Goal = FString::Printf(TEXT("Place a bay for %s  [B]"), *WCA::RoundName(Round(r)).ToString()); return; }
	if (Yard->DiggerIdle() && Rules.PileLeft() > 0) { Goal = TEXT("The digger has eaten everything in reach. Move it closer to the pile  [B]"); for (int32 i = 0; i < S.nThings; ++i) if (S.things[i].kind == Kind::Digger) { Mark(Over(i, 420)); break; } return; }
	Round Which = Round::Count; if (k > int32(Lesson::Hopper) && Yard->IdleTurrets(&Which) > 0 && Which != Round::Count) { Goal = FString::Printf(TEXT("A turret is out of %s"), *WCA::RoundName(Which).ToString()); if (const int32 h = FindKind(Rules, Kind::Hopper); h >= 0) for (int32 i = 0; i < S.nThings; ++i) if (S.things[i].kind == Kind::Hopper && S.things[i].round == Which) { Mark(Over(i, 230)); break; } return; }
	switch (Lesson(k))
	{
	case Lesson::Scoop: Goal = TEXT("Scoop rounds out of the pile"); Mark(AWCYard::PilePos() + FVector(900, -150, 120)); break;
	case Lesson::Sort: { Goal = TEXT("Walk past the bays. Each takes its own caliber."); for (int32 r = 0; r < kRounds; ++r) if (P->Bucket[r]) { const int32 b = Round(r) == Round::Junk ? FindKind(Rules, Kind::Scrap) : Rules.FindBay(Round(r)); if (b >= 0) { Mark(Over(b, 260)); break; } } break; }
	case Lesson::Hopper: { const Round M = Round(S.start); if (P->bSortedLoad && P->InBucket() > 0) { Goal = TEXT("Carry it to the hopper behind your turret"); if (const int32 h = FindKind(Rules, Kind::Hopper); h >= 0) Mark(Over(h, 230)); } else { Goal = P->InBucket() ? FString(TEXT("Empty the bucket along the bays. Junk goes in the scrap bin.")) : FString::Printf(TEXT("Hold E at the %s bay to load up for the hopper"), *WCA::RoundName(M).ToString()); if (const int32 b = P->InBucket() ? FindKind(Rules, Kind::Scrap) : Rules.FindBay(M); b >= 0) Mark(Over(b, 260)); } break; }
	case Lesson::Buy: Goal = TEXT("Press Tab and spend something"); break;
	case Lesson::Digger: Goal = Rules.Unlocked(Kind::Digger) ? S.money < Rules.Cost(Kind::Digger) ? FString::Printf(TEXT("Save %s for a digger"), *Money(Rules.Cost(Kind::Digger))) : FString(TEXT("Place a digger beside the pile  [B]")) : FString::Printf(TEXT("Sort %s more XP worth to unlock the digger"), *Num(kKindDefs[int(Kind::Digger)].xp - S.xp)); break;
	case Lesson::Belt: Goal = TEXT("Drag a conveyor from the digger past your bays  [B]"); break;
	case Lesson::Gate: Goal = TEXT("Drop a sorting gate on the belt beside a bay  [B]"); break;
	case Lesson::Feed: Goal = TEXT("Run a belt from a bay to a hopper and stop carrying"); break;
	default:
		if (Rules.Unsorted() < 200) { Goal = FString::Printf(TEXT("Last %s: %s in the pile, %s on belts, %d in your bucket"), *Num(Rules.Unsorted()), *Num(Rules.PileLeft()), *Num(Rules.OnBelts()), P->bSortedLoad ? 0 : P->InBucket()); if (Rules.PileLeft() > 0) { const FVector At = Pile->FindDigSpot(Rules, Rng, 2); static FVector Kept; if (!At.IsZero() && (Kept.IsZero() || !Pile->CanDig(Kept, Rules))) Kept = At; if (!Kept.IsZero()) Mark(Kept + FVector(0, 0, 60)); } }
		else if (const int64 n = Rules.RoundsToNextLayer(); n > 0) Goal = FString::Printf(TEXT("%s more rounds to reach the layer below"), *Num(n));
	}
}
