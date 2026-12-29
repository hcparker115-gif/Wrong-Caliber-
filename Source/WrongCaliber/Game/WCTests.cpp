// Automated checks: a scripted player who presses real keys, a bot that plays whole shifts, and picture tours. Only runs when asked on the command line.
#include "Game/WCFx.h"
#include "Game/WCGameMode.h"
#include "Game/WCHorde.h"
#include "Game/WCPile.h"
#include "Game/WCPlayer.h"
#include "Game/WCYard.h"
#include "Rules/WCAutoYard.h"
#include "WrongCaliber.h"
#include "Camera/CameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMemory.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
using namespace wc;
static void Snap(const FString& Name) { FString Set = TEXT("a"); FParse::Value(FCommandLine::Get(), TEXT("wcset="), Set); FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Shots2") / Set / Name + TEXT(".png"), true, false); }

void AWCGameMode::Stock(int32 Give)
{
	// A yard that has been running for a while. Give 1 is a few minutes in, 8 is near the end.
	int32 Cal = 1; FParse::Value(FCommandLine::Get(), TEXT("wccal="), Cal); if (Rules.Get().phase == Phase::Choose) AutoSetup(Rules, Cal);
	auto U = [this] { return double(Rng.FRand()); }; State St = Rules.Get(); St.money = 1e7; St.xp = 1e6; St.learned = 0xffff; St.time = 200 * Give; if (Give >= 3) St.dug[0] = 2600; if (Give >= 5) { St.dug[0] = 4200; St.dug[1] = 3600; } if (Give >= 8) St.dug = {4990, 6980, 7600};
	St.sorted = St.dug[0] + St.dug[1] + St.dug[2]; for (int32 r = 0; r < kRounds; ++r) St.byRound[r] = St.sorted / kRounds; Rules.Restore(St);
	for (int32 q = 3; q < 7; ++q) if (Rules.LayerOpen(kRoundDefs[q].layer)) AutoBay(Rules, Round(q));
	if (Give >= 2) { AutoTrunk(Rules); for (int32 i = 0; i < Rules.Get().nThings; ++i) if (Rules.Get().things[i].kind == Kind::Bay) AutoGate(Rules, i); }
	St = Rules.Get(); for (int32 i = 0; i < St.nThings; ++i) if (St.things[i].kind == Kind::Bay) St.things[i].n = 150 * Give; Rules.Restore(St);
	for (int32 i = 0; i < Give * 2; ++i) AutoTurret(Rules, Kind(int(Kind::T556) + (Give < 3 ? i % 3 : Give < 5 ? i % 4 : i % 6)), U);
	St = Rules.Get(); St.tier.fill(FMath::Clamp(Give / 3, 0, 2)); St.handTier = FMath::Clamp(Give / 2, 0, 3); St.emplacement = FMath::Clamp(Give - 3, -1, 4); FParse::Value(FCommandLine::Get(), TEXT("wchand="), St.handTier); FParse::Value(FCommandLine::Get(), TEXT("wcgun="), St.emplacement);
	St.emplacementY = SectionY(St.wallA) + 200. * (St.wallN - 1); St.wallTier = FMath::Clamp(Give / 3, 0, 2); St.hp.fill(kWallHp[St.wallTier]); St.perks = {FMath::Min(Give, 8), FMath::Min(Give / 2, 6), FMath::Min(Give / 2, 4), 1, Give / 2, 0}; St.money = 700 * Give; St.xp = Give >= 6 ? 80000 : 900 * Give * Give;
	for (int32 i = 0; i < St.nThings; ++i) if (St.things[i].kind == Kind::Hopper) St.things[i].n = 200; Rules.Restore(St);
	for (int32 i = 0; i < Give * Give * 3; ++i) { Horde->WallMinY = float(SectionY(St.wallA)); Horde->WallMaxY = float(SectionY(St.wallA + St.wallN - 1)); SpawnOne(Rng.FRandRange(1500.f, 8000.f)); }
}

void AWCGameMode::Shots(float Real)
{
	static float ProfileIn = FParse::Param(FCommandLine::Get(), TEXT("wcprofile")) ? 24.f : 1e9f; if ((ProfileIn -= Real) <= 0) { ProfileIn = 1e9f; if (GEngine) GEngine->Exec(GetWorld(), TEXT("ProfileGPU")); }
	PerfTime += Real; PerfWorst = FMath::Max(PerfWorst, double(Real)); ++PerfFrames;
	if ((PerfIn -= Real) <= 0)
	{
		PerfIn = 10; const FPlatformMemoryStats M = FPlatformMemory::GetStats(); const State& S = Rules.Get(); int32 T = 0, J = 0; for (int32 i = 0; i < S.nThings; ++i) { T += IsTurret(S.things[i].kind); J += IsLane(S.things[i].kind) && (Rules.StuckWhy(i) == 1 || Rules.StuckWhy(i) == 2); }
		UE_LOG(LogWC, Display, TEXT("PERF %.1f fps avg, worst %.1f ms, mem %.0f MB | t %.1f min phase %d unsorted %lld money %.0f xp %lld layer %d turrets %d wall %d hand %d gun %d heat %d jam %d breaches %lld low %.2f ease %.2f press %.2f | %s | %s"), PerfFrames / PerfTime, PerfWorst * 1000, M.UsedPhysical / 1048576., S.time / 60, int32(S.phase), (long long)Rules.Unsorted(), S.money, (long long)S.xp, Rules.DeepestLayer() + 1, T, S.wallN, S.handTier, S.emplacement, S.heatLevel, J, (long long)S.breaches, Rules.WallLow(), S.ease, Rules.Pressure(), *Horde->DebugLine(), *Yard->DebugLine());
		PerfTime = 0; PerfFrames = 0; PerfWorst = 0;
	}
	auto* P = Player(); auto* PC = UGameplayStatics::GetPlayerController(this, 0);
	// Mode 0 free camera, 1 title, 2 kit choice, 3 plan view, 4 requisitions, 5 at the heavy gun firing, 6 gun in hand, 7 aiming and firing, 8 report, 9 settings, 10 bucket at the pile, 11 plan view with a digger in hand, 12 pause
	struct FView { FVector At; FRotator Look; int32 Mode = 0; };
	static const FView A[] = {{FVector(-2500, 1500, 230), FRotator(-9, -62, 0)}, {FVector(-2250, -900, 220), FRotator(-6, 32, 0)}, {FVector(-1050, 180, 170), FRotator(3, 0, 0)}, {FVector(-330, -760, 330), FRotator(-12, 62, 0)}, {FVector(-930, 950, 330), FRotator(-20, 196, 0)}, {FVector(-3300, -1500, 900), FRotator(-14, 24, 0)}, {FVector(1500, 500, 260), FRotator(-3, -20, 0)},
		{FVector::ZeroVector, FRotator(-3, 0, 0), 5}, {FVector(-700, -80, 95), FRotator(2, 20, 0), 6}, {FVector(-120, -60, 255), FRotator(-3, 3, 0), 7}, {FVector(-3060, 200, 95), FRotator(-18, 170, 0), 10}, {FVector::ZeroVector, FRotator::ZeroRotator, 3}};
	static const FView B[] = {{FVector::ZeroVector, FRotator::ZeroRotator, 1}, {FVector::ZeroVector, FRotator::ZeroRotator, 9}, {FVector::ZeroVector, FRotator::ZeroRotator, 2}, {FVector::ZeroVector, FRotator::ZeroRotator, 3}, {FVector::ZeroVector, FRotator::ZeroRotator, 11}, {FVector::ZeroVector, FRotator::ZeroRotator, 4}, {FVector::ZeroVector, FRotator::ZeroRotator, 12}, {FVector::ZeroVector, FRotator::ZeroRotator, 8}};
	static const bool bTwo = FParse::Param(FCommandLine::Get(), TEXT("wctour2")); const FView* Tour = bTwo ? B : A; const int32 N = bTwo ? UE_ARRAY_COUNT(B) : UE_ARRAY_COUNT(A); static int32 k = 0;
	if (ShotEvery > 0 && P && PC && (ShotIn -= Real) <= 0)
	{
		if (ShotIndex > 0) Snap(FString::Printf(TEXT("shot_%02d"), ShotIndex - 1)); k = ShotIndex % N; if (ShotIndex >= N && QuitAt > 0) { QuitAt = FMath::Min(QuitAt, float(GetWorld()->GetRealTimeSeconds()) + 1); ShotEvery = 0; }
		ShotIn = ShotEvery; ++ShotIndex; bMoveView = true;
	}
	else if (bMoveView && P && PC && ShotIn < ShotEvery - .15f)
	{
		bMoveView = false; const FView& V = Tour[k]; NextMode = V.Mode; bTour = false; P->ManGun(false); P->SetPlan(false); if (Page != EWCPage::None) Resume(); P->SetShop(false); P->Ghost.Reset(); P->DisableForShots();       // one beat later, so the picture above is of the old view
		auto Stand = [&] { P->SetActorEnableCollision(false); P->SetActorLocation(V.At); PC->SetControlRotation(V.Look); };
		switch (V.Mode)
		{
		case 0: CineAt = V.At; CineLook = V.Look; CineFov = 80; bTour = true; break; case 1: OpenPage(EWCPage::Title); break; case 2: OpenPage(EWCPage::Choose); break; case 9: OpenPage(EWCPage::Settings); break; case 8: OpenPage(EWCPage::Report); break;
		case 12: OpenPage(EWCPage::Pause); UGameplayStatics::SetGamePaused(this, false); break;
		case 3: P->PlanAt = FVector2D(-1500, 300); P->PlanHigh = 2300; P->SetPlan(true); break; case 11: P->PlanAt = FVector2D(-2600, 300); P->PlanHigh = 1700; P->SetPlan(true); P->SetTool(Kind::Digger); break;
		case 4: P->SetShop(true); break; case 5: P->ManGun(true); PC->SetControlRotation(V.Look); P->Ghost.Add(EKeys::LeftMouseButton); break; case 6: Stand(); break; case 7: Stand(); P->Ghost.Add(EKeys::RightMouseButton); P->Ghost.Add(EKeys::LeftMouseButton); break;
		case 10: Stand(); P->Scoop(AWCYard::PilePos() + FVector(700, -100, 0), 24); break;
		}
	}
	if (NextMode == 11 && P && P->bPlan) P->AimPlan(FVector(-2850, 450, 0), false);
	if (QuitAt > 0 && GetWorld()->GetRealTimeSeconds() > QuitAt) { UE_LOG(LogWC, Display, TEXT("WC RUN COMPLETE")); FPlatformMisc::RequestExit(false); QuitAt = 0; }
}

void AWCGameMode::Ghost(float Dt)
{
	// Works through a first shift from the title screen by pressing real keys and clicking real places, and reports each step.
	auto* P = Player(); auto* PC = UGameplayStatics::GetPlayerController(this, 0); if (!P || !PC) return;
	GhostTime += Dt; const State& S = Rules.Get(); const FVector Me = P->GetActorLocation(); P->Ghost.Reset();
	static const bool bPics = FParse::Param(FCommandLine::Get(), TEXT("wcpics")); static int32 Cal = 1; if (GhostStep == 0) FParse::Value(FCommandLine::Get(), TEXT("wccal="), Cal);
	auto Next = [&](const FString& What, bool bOk) { if (bPics) Snap(FString::Printf(TEXT("ghost_%02d"), GhostStep)); UE_LOG(LogWC, Display, TEXT("GHOST %02d %s %s (%.1f s) at %s bucket %d sorted %lld xp %lld money %.0f prompt '%s' goal '%s'"), GhostStep, bOk ? TEXT("ok  ") : TEXT("FAIL"), *What, GhostTime, *Me.ToCompactString(), P->InBucket(), (long long)S.sorted, (long long)S.xp, S.money, *P->Prompt, *Goal); ++GhostStep; GhostTime = 0; };
	auto Walk = [&](const FVector& To, float Near, const TCHAR* What) { const FVector D = To - Me; PC->SetControlRotation(FRotator(0, D.Rotation().Yaw, 0)); if (D.Size2D() < Near) Next(What, true); else if (GhostTime > 14) Next(What, false); else P->Ghost.Add(EKeys::W); };
	auto Once = [&](float At) { return GhostTime > At && GhostTime - Dt <= At; }; auto Tap = [&](const FKey& K) { if (Once(.3f)) P->GhostTap.Add(K); };
	const double WallY = SectionY(6); const Kind Gun = HandTurret(Cal);
	switch (GhostStep)
	{
	case 0: if (GhostTime > 2) Next(TEXT("title is up"), Page == EWCPage::Title && !bHasSave); break;
	case 1: if (Once(.2f)) NewShift(); if (GhostTime > 1.5f) Next(TEXT("kit choice"), Page == EWCPage::Choose); break;
	case 2: if (Once(.2f)) Pick(Cal); if (GhostTime > 1.5f) Next(TEXT("planning opens with the wall in hand"), P->bPlan && P->Tool == Kind::Wall); break;
	case 3: if (Once(.2f)) P->AimPlan(FVector(0, SectionY(5), 100), true); if (Once(.5f)) P->AimPlan(FVector(0, SectionY(9), 100), true); if (Once(.8f)) P->AimPlan(FVector(0, SectionY(6), 100), true); if (Once(1.1f)) P->AimPlan(FVector(0, SectionY(7), 100), true); if (GhostTime > 2) Next(TEXT("three sections, the detached one refused"), S.wallN == 3 && S.wallA == 5 && P->Tool == Gun); break;
	case 4: if (Once(.2f)) P->AimPlan(FVector(16, MountY(3), 276), true); if (Once(.6f)) P->AimPlan(FVector(16, MountY(13), 276), true); if (GhostTime > 1.2f) Next(TEXT("turret on the wall, not in the air"), Rules.Mount(13) >= 0 && P->Tool == Kind::Hopper); break;
	case 5: if (Once(.2f)) P->AimPlan(FVector(-700, 300, 0), true); if (GhostTime > 1.2f) Next(TEXT("hopper down"), Rules.ReadyToWork()); break;
	case 6: if (Once(.2f)) P->PickUp(FindKind(Rules, Kind::Hopper)); if (Once(.5f)) P->AimPlan(FVector(-800, 0, 0), true); if (GhostTime > 1) { const int32 h = FindKind(Rules, Kind::Hopper); Next(TEXT("hopper moved"), h >= 0 && FMath::Abs(Yard->Where(S.things[h]).Y) < 120 && Rules.ReadyToWork()); } break;
	case 7: if (Once(.2f)) ClockIn(); if (GhostTime > 1.5f) Next(TEXT("clocked in, on foot"), S.phase == Phase::Work && !P->bPlan && Me.Z > 60 && Me.Z < 130 && Horde->Alive() == 1); break;
	case 8: Walk(AWCYard::PilePos() + FVector(1120, -200, 0), 160, TEXT("walked to the pile")); break;
	case 9: PC->SetControlRotation(((AWCYard::PilePos() + FVector(700, -150, 40)) - P->Camera->GetComponentLocation()).Rotation()); P->Ghost.Add(P->bCanDig ? EKeys::LeftMouseButton : EKeys::W); if (P->InBucket() >= Rules.BucketSize()) Next(TEXT("filled the bucket"), true); else if (GhostTime > 12) Next(TEXT("filled the bucket"), false); break;
	case 10: Walk(FVector(-1720, 1150, 0), 60, TEXT("first bay")); break; case 11: if (GhostTime > 1.2f) Next(TEXT("it poured itself in"), P->Bucket[Cal] == 0 && S.sorted > 0); break;
	case 12: Walk(FVector(-1720, 750, 0), 60, TEXT("second bay")); break; case 13: if (GhostTime > 1.2f) Next(TEXT("poured"), P->Bucket[(Cal + 1) % 3] == 0); break;
	case 14: Walk(FVector(-1720, 350, 0), 60, TEXT("third bay")); break; case 15: if (GhostTime > 1.2f) Next(TEXT("poured"), P->Bucket[(Cal + 2) % 3] == 0); break;
	case 16: Walk(FVector(-1720, -500, 0), 60, TEXT("scrap bin")); break; case 17: if (GhostTime > 1.2f) Next(TEXT("bucket is empty"), P->InBucket() == 0); break;
	case 18: Walk(FVector(-1720, 1150, 0), 60, TEXT("back to the first bay")); break;
	case 19: PC->SetControlRotation(FRotator(-6, 0, 0)); P->Ghost.Add(EKeys::E); if (GhostTime > 2.5f) Next(TEXT("took sorted rounds"), P->bSortedLoad && P->InBucket() > 5); break;
	case 20: Walk(FVector(-1720, 1520, 0), 60, TEXT("round the end")); break; case 21: Walk(FVector(-1100, 1450, 0), 60, TEXT("past the bays")); break; case 22: { if (GhostTime < Dt * 1.5) GhostWas = double(S.xp); Walk(FVector(-990, 100, 0), 60, TEXT("to the hopper")); break; }
	case 23: if (GhostTime > 1.5f) Next(TEXT("hopper took it, no second XP"), P->InBucket() == 0 && double(S.xp) == GhostWas); break;
	case 24: Walk(FVector(-1050, SectionY(7), 0), 60, TEXT("toward the ramp")); break; case 25: Walk(FVector(-640, SectionY(7), 0), 60, TEXT("to the ramp")); break; case 26: Walk(FVector(-100, SectionY(7), 0), 50, TEXT("up the ramp")); break;
	case 27: { const int32 T = Horde->FindTarget(FVector2D(0, WallY), 9000, 3000, .3f); if (T >= 0) PC->SetControlRotation((Horde->Chest(T) - P->Camera->GetComponentLocation()).Rotation()); if (GhostTime < Dt * 1.5) GhostWas = double(S.kills); if (int32(GhostTime * 6) % 2) P->Ghost.Add(EKeys::LeftMouseButton); if (Once(FMath::FloorToFloat(GhostTime * 4) / 4)) P->GhostTap.Add(EKeys::LeftMouseButton); if (GhostTime > 14) Next(FString::Printf(TEXT("shot at them, %d down, %d out there"), int32(S.kills - GhostWas), Horde->Alive()), S.kills > 0 && P->Mag < Rules.Hand().magazine); break; }
	case 28: PC->SetControlRotation(FRotator(-5, 0, 0)); Walk(FVector(-90, MountY(13), 0), 45, TEXT("beside the turret")); break;
	case 29: PC->SetControlRotation(FRotator(-10, 0, 0)); Tap(EKeys::E); if (GhostTime > 1) Next(TEXT("picked the turret up"), P->Held >= 0); break;
	case 30: { P->Ghost.Add(EKeys::D); PC->SetControlRotation(FRotator(-10, 0, 0)); if (Me.Y > MountY(15) - 60 || GhostTime > 5) Next(TEXT("carried it along"), GhostTime <= 5); break; }
	case 31: PC->SetControlRotation(FRotator(-10, 0, 0)); Tap(EKeys::E); if (GhostTime > 1) Next(TEXT("set it down on another mount"), P->Held < 0 && Rules.Mount(13) < 0 && Rules.Mount(15) + Rules.Mount(14) > -2); break;
	case 32: Tap(EKeys::Tab); if (GhostTime > 1) Next(TEXT("requisitions open"), P->bShopOpen); break; case 33: Tap(EKeys::Tab); if (GhostTime > 1) Next(TEXT("and close"), !P->bShopOpen); break;
	case 34: { if (Once(.1f)) { State St = Rules.Get(); St.money = 6000; St.xp = 9500; Rules.Restore(St); } if (Once(.4f)) for (int32 i = 0; i < Shop.Num(); ++i) if (Shop[i].Column == 1 && Shop[i].Can()) { Buy(i); break; } if (GhostTime > 1.5f) Next(TEXT("bought the water-cooled gun"), S.emplacement == 0); break; }
	case 35: if (Once(.1f)) { State St = Rules.Get(); const int32 h = FindKind(Rules, Kind::Hopper); St.things[h].round = Round::R762; St.things[h].n = 200; Rules.Restore(St); } if (Once(.2f)) P->SetActorLocation(FVector(-110, S.emplacementY - 60, 250)); Tap(EKeys::E); if (GhostTime > 1) Next(TEXT("manned it"), P->bOnGun); break;
	case 36: { if (GhostTime < Dt * 1.5) GhostWas = S.emplacementY; P->Ghost.Add(EKeys::A); P->Ghost.Add(EKeys::LeftMouseButton); if (Once(.2f)) SpawnOne(2500); if (GhostTime > 1.6f) Next(FString::Printf(TEXT("rolled it %.0f cm while firing, heat %.2f"), S.emplacementY - GhostWas, P->Heat), S.emplacementY < GhostWas - 150 && P->Heat > .02f); break; }
	case 37: Tap(EKeys::E); if (GhostTime > 1) Next(TEXT("stepped away"), !P->bOnGun); break;
	case 38: Tap(EKeys::B); if (GhostTime > 1.2f) Next(TEXT("build view"), P->bPlan); break;
	case 39: { if (Once(.2f)) P->SetTool(Kind::Digger); if (Once(.4f)) P->AimPlan(FVector(-2850, 450, 0), true); if (GhostTime > 1) Next(FString::Printf(TEXT("digger down %s"), *P->PlanNote), FindKind(Rules, Kind::Digger) >= 0); break; }
	case 40: { const int32 d = FindKind(Rules, Kind::Digger); if (d < 0) { Next(TEXT("belt"), false); break; } int X, Y; Rules.DiggerOut(S.things[d], X, Y); if (GhostTime < Dt * 1.5) GhostWas = double(S.nThings);
		if (Once(.3f)) { TArray<FIntVector> Path; P->BeltPath(FIntPoint(X, Y), FIntPoint(X, 36), Path); for (auto& C : Path) Rules.Place(Kind::Belt, C.X, C.Y, C.Z); P->BeltPath(FIntPoint(X, 36), FIntPoint(35, 18), Path); for (auto& C : Path) Rules.Place(Kind::Belt, C.X, C.Y, C.Z); } if (GhostTime > 1) Next(FString::Printf(TEXT("belt of %d squares"), S.nThings - int32(GhostWas)), S.nThings > GhostWas + 20); break; }
	case 41: { if (Once(.2f)) { for (int32 y : {34, 30, 26}) { P->SetTool(Kind::Gate); P->AimPlan(FVector(CellX(35), CellY(y), 0), true); } P->CancelTool(); GhostWas = double(S.sorted); } if (GhostTime > 1) { int32 n = 0; for (int32 i = 0; i < S.nThings; ++i) n += S.things[i].kind == Kind::Gate && S.things[i].round == Round((Cal + (33 - S.things[i].y + 1) / 4) % 3); Next(FString::Printf(TEXT("%d gates chose the right caliber"), n), n == 3); } break; }
	case 42: Tap(EKeys::B); if (GhostTime > 60) { int32 J = 0; for (int32 i = 0; i < S.nThings; ++i) J += Rules.StuckWhy(i) == 1 || Rules.StuckWhy(i) == 2; Next(FString::Printf(TEXT("the line sorted %d by itself, %d jams"), int32(S.sorted - GhostWas), J), S.sorted - GhostWas > 60 && J == 0); } break;
	case 43: { if (Once(.2f)) { State St = Rules.Get(); St.sorted = kPile; Rules.Restore(St); } if (GhostTime > 8) Next(TEXT("shift report"), Page == EWCPage::Report); break; }
	default: if (GhostStep == 44) { Next(TEXT("END"), true); QuitAt = .1f; } break;
	}
}

void AWCGameMode::Bot(float Dt)
{
	// Plays like a person with ordinary hands: a couple of rounds a second carried, a decision now and then, some shooting.
	auto* P = Player(); const State& S = Rules.Get(); if (!P || S.phase != Phase::Work) return; auto U = [this] { return double(Rng.FRand()); };
	BotCarry += Dt * (1.6f + Rules.BucketSize() * .03f);
	while (BotCarry >= 1)
	{
		BotCarry -= 1; if (AutoFeed(Rules, 40, 3)) continue;
		if (BotDigIn-- <= 0 || BotDig.IsZero()) { BotDigIn = 30; BotDig = Pile->FindDigSpot(Rules, Rng, Rules.DeepestLayer()); }
		Round R; Result Res = Result::Empty; for (int32 k = 0; k < kLayers && Res != Result::Ok; ++k) Res = Rules.Dig((Rules.DeepestLayer() + k) % kLayers, U(), R); if (Res != Result::Ok) break;
		if (!BotDig.IsZero()) Pile->Dig(BotDig, 1, Rules); bool bPut = false; for (int32 i = 0; i < S.nThings && !bPut; ++i) bPut = Rules.Put(i, R, 1, false) > 0; if (!bPut) Rules.UnDig(R, 1);
	}
	// Half an eye on the wall, worth about half of what a player does with the same gun.
	const bool bBig = S.emplacement >= 0 && Horde->Alive() > 25; static float Cool = 0; Cool -= Dt; if (Horde->Alive() > 0 && Cool <= 0)
	{
		const HandDef& D = Rules.Hand(); const EmplacementDef* E = bBig ? &kEmplacementDefs[S.emplacement] : nullptr; Cool = float((E ? 1 / (E->shotsPerSec * .35) : 1 / (FMath::Min(D.shotsPerSec, 8.) * .3)));
		const double Y = E ? S.emplacementY : SectionY(S.wallA) + 200. * S.wallN; const int32 T = Horde->FindTarget(FVector2D(-90, Y), 6000, 2600, .3f); if (T >= 0 && (!E || Rules.DrawAt(E->round, Y, 1) || U() < .5)) { TArray<FWCHit> H; const FVector F(-90, Y, 300); Horde->HitRay(F, (Horde->Chest(T) - F).GetSafeNormal(), E ? E->maxHits : D.maxHits, float(E ? E->damage : D.damage), H, 6); Rules.Noise(Y, E ? E->round : HandRound(S.start)); }
	}
	if ((BotThink -= Dt) <= 0) { BotThink = 5; MarkGround(); AutoThink(Rules, U); if (Yard->DiggerIdle()) { const bool bMoved = AutoAdvance(Rules); UE_LOG(LogWC, Display, TEXT("PERFNOTE digger idle, moved %d"), bMoved); } }
	if (FindKind(Rules, Kind::Digger) >= 0) for (int32 i = 0; i < S.nThings; ++i) if (S.things[i].kind == Kind::Hopper && S.things[i].round != Round::Count && S.things[i].n < 200 && U() < 5 * Dt) { const Round Q = S.things[i].round; const int F = Rules.FindBay(Q); if (F >= 0) Rules.Put(i, Q, Rules.Take(F, 1), true); }   // stands in for belts to the hoppers, as in Tests/pacing.cpp
}
