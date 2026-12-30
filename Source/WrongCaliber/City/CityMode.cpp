#include "City/CityMode.h"
#include "City/CityHud.h"
#include "City/CityMenu.h"
#include "City/CityMobs.h"
#include "City/CityPlayer.h"
#include "Game/WCFx.h"
#include "WrongCaliber.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMemory.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/FileHelper.h"
#include "Widgets/SWindow.h"
using namespace wc;

AWCCityMode::AWCCityMode() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true; DefaultPawnClass = AWCCityPlayer::StaticClass(); }
AWCCityMode* AWCCityMode::Get(const UObject* W) { return W && W->GetWorld() ? W->GetWorld()->GetAuthGameMode<AWCCityMode>() : nullptr; }
AWCCityPlayer* AWCCityMode::Player() const { return Cast<AWCCityPlayer>(UGameplayStatics::GetPlayerPawn(this, 0)); }
const TCHAR* AWCCityMode::HeatName(float H) { return H < 8 ? TEXT("QUIET") : H < 25 ? TEXT("NOTICED") : H < 45 ? TEXT("TALKED ABOUT") : H < 65 ? TEXT("CROWDED") : H < 85 ? TEXT("CONGESTED") : TEXT("STANDING ROOM ONLY"); }
const TCHAR* AWCCityMode::PartName(int32 k) { static const TCHAR* N[] = {TEXT("Line-up trigger"), TEXT("Two-beat trigger"), TEXT("Arc coil"), TEXT("Long glass")}; return N[FMath::Clamp(k, 0, 3)]; }

void AWCCityMode::BeginPlay()
{
	Super::BeginPlay(); const TCHAR* Cmd = FCommandLine::Get(); Rng.Initialize(int32(FDateTime::Now().GetTicks() & 0x7fffffff)); FParse::Value(Cmd, TEXT("wcquit="), QuitAt); FParse::Value(Cmd, TEXT("wctour="), Bot); bPics = FParse::Param(Cmd, TEXT("wcpics")); float Sp = 1; if (FParse::Value(Cmd, TEXT("wcspeed="), Sp)) UGameplayStatics::SetGlobalTimeDilation(this, Sp);
	GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Volume"), AWCFx::MasterVolume, GGameUserSettingsIni); if (FParse::Param(Cmd, TEXT("nosound"))) AWCFx::MasterVolume = 0;
	UWorld* W = GetWorld(); Fx = W->SpawnActor<AWCFx>(); Field = W->SpawnActor<AWCField>(); Land = W->SpawnActor<AWCCityWorld>(); Land->Build(Field); City = W->SpawnActor<AWCCity>(); Mobs = W->SpawnActor<AWCMobs>(); City->Setup(Field, Mobs, Fx, Land->Blocks, 1); Mobs->Setup(City, Field);
	City->Announce = [this](const FString& A, const FString& B) { Announce(A, B); }; City->Toast = [this](const FString& T) { Toast(T); }; Mobs->OnBite = [this](float D, const FVector& P) { if (auto* Pl = Player()) Pl->Hurt(D, P); };
	City->OnSplice = [this]() { if (auto* Pl = Player()) Pl->Splice(); };
	City->OnCrush = [this](int32 i) { Land->Crush(i); if (auto* Pl = Player()) Pl->Jolt(); };
	Mobs->OnKill = [this](const FVector&) { ++Kills; City->Money += 3.5; City->MoneyFlash = GetWorld()->GetTimeSeconds(); Fx->PlayUI(TEXT("Money_Tick"), .08f, .5f); };
	Bars = WCA::AddInstanced(Land, Land->GetRootComponent(), LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")), false, false); Bars->SetNumCustomDataFloats(4); Bars->SetHasPerInstancePrevTransforms(false); if (auto* M = WCA::Mat(TEXT("M_Tracer"))) Bars->SetMaterial(0, M);
	if (GEngine && GEngine->GameViewport && !FParse::Param(Cmd, TEXT("wcnohud"))) { SAssignNew(Hud, SWCCityHud).Game(this); GEngine->GameViewport->AddViewportWidgetContent(Hud.ToSharedRef(), 10); }
	int32 Cal = -1; const bool bStraight = FParse::Value(Cmd, TEXT("wccal="), Cal); if (bStraight || Bot) Pick(FMath::Max(0, Cal < 0 ? 1 : Cal)); else OpenPage(UGameplayStatics::HasOption(OptionsString, TEXT("fresh")) ? ECityPage::Pick : ECityPage::Title);
}
void AWCCityMode::EndPlay(const EEndPlayReason::Type Why) { if (Hud && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Hud.ToSharedRef()); Hud.Reset(); Super::EndPlay(Why); }

// ---------------------------------------------------------------- screens
void AWCCityMode::OpenPage(ECityPage P)
{
	if (P == ECityPage::Settings) From = Page; Page = P; const FCityFrame& F = City->Frame();
	if (P == ECityPage::Title) { CineAt = F.Out(FVector(3300, 1750, 330)); CineLook = FRotator(3, F.Yaw + 206, 0); CineFov = 62; } if (P == ECityPage::Pick) { CineAt = F.Out(FVector(-1050, 560, 660)); CineLook = FRotator(-13, F.Yaw - 24, 0); CineFov = 72; } if (P == ECityPage::Report) { CineAt = F.Out(FVector(-3000, 2300, 1100)); CineLook = FRotator(-13, F.Yaw - 38, 0); CineFov = 70; }
	if (auto* Pl = Player()) { Pl->SetShop(false); Pl->SyncCursor(); } UGameplayStatics::SetGamePaused(this, P == ECityPage::Pause || (P == ECityPage::Settings && From == ECityPage::Pause));
}
void AWCCityMode::Resume() { Page = ECityPage::None; UGameplayStatics::SetGamePaused(this, false); if (auto* P = Player()) P->SyncCursor(); }
void AWCCityMode::Back() { if (Page == ECityPage::Settings) { GConfig->Flush(false, GGameUserSettingsIni); OpenPage(From); } else if (Page == ECityPage::Pause || Page == ECityPage::Report) Resume(); else if (Page == ECityPage::Pick) OpenPage(ECityPage::Title); }
void AWCCityMode::Restart() { UGameplayStatics::SetGamePaused(this, false); UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)), true, TEXT("fresh")); }
void AWCCityMode::ToTitle() { UGameplayStatics::SetGamePaused(this, false); UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this))); }
void AWCCityMode::Pick(int32 Cal)
{
	City->SpareGun[1] = 0; City->Bins[1] = 0; City->Caliber = Cal; City->SpareGun[Cal] = 2; City->Bins[Cal] = 300; Page = ECityPage::None; if (auto* P = Player()) P->Start(); Announce(TEXT("CONTROL HOUSE OPEN"), TEXT("Everything you own is on this deck")); Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
	// -wcfrom=6: everything earned, the last order loaded, one lever away from the big ship.
	static int32 Ahead = 0; if (!Ahead) FParse::Value(FCommandLine::Get(), TEXT("wcfrom="), Ahead); if (Ahead >= 6)
	{
		auto& O = City->Orders; for (int32 i = 0; i <= int32(ECityOrder::ShipA); ++i) { O.Done[i] = true; City->Reward(ECityOrder(i)); } City->bCrossed = true; O.At = int32(ECityOrder::ShipB); O.Load[O.At][0] = 4000; O.Load[O.At][1] = 1;
		if (Ahead >= 7) { O.Done[O.At] = true; City->Splice(); O.At = int32(ECityOrder::Mouth); for (int32 k = 0; k < 3; ++k) O.Load[O.At][k] = O.Now().Wants[k].N; } if (Ahead >= 8) { City->Reward(ECityOrder::Mouth); O.Done[O.At] = true; O.At = int32(ECityOrder::Lanes); for (int32 k = 0; k < 3; ++k) O.Load[O.At][k] = O.Now().Wants[k].N; } O.Touch();
		City->Known[int(Round::R762)] = true; City->Bins[int(Round::R762)] = 900; for (int32 r = 0; r < 3; ++r) City->Bins[r] = 1200; City->SpareGun[Cal] = 6; City->Money = 1500; Announce(TEXT("SKIPPED AHEAD"), TEXT("Set your guns and belts first. Then pull the lever at the dock."));
	}
	// The ones behind the bank have been there some time.
	for (int32 i = 0; i < 95; ++i) { const float X = Rng.FRandRange(20600.f, 22900.f), Y = Rng.FRandRange(-2600.f, 2800.f); if (Field->HeightAt(X, Y) < 140) Mobs->Spawn(FVector2D(X, Y), false, true); }
}

// ---------------------------------------------------------------- the line on the ground
void AWCCityMode::Draft(const FCityStake* Extra) { WayIn = .06f; City->Preview(Extra, Way); bWay = Way.Line.Num() > 1; WayKey = 1; }
void AWCCityMode::DrawWay(float Dt)
{
	auto* P = Player(); const bool bPlan = P && P->bPlan; const int32 Left = FMath::Max(0, City->Route.Num() - City->Drive.Leg);
	if ((WayIn -= Dt) <= 0) { if (bPlan) { const FCityStake S = P->Stake; Draft(City->Beacons() < 4 ? &S : nullptr); } else { City->Preview(nullptr, Way); bWay = Way.Line.Num() > 1 && Left > 0; WayIn = .5f; WayKey = 1; } if (!bPlan) WayIn = .5f; }
	if (!WayKey) return; WayKey = 0; TArray<FTransform> T; BarData.Reset(); auto Bar = [&](const FVector& A, const FVector& B, float W, const FLinearColor& C, float I) { const FVector D = B - A; if (D.Size() < 2) return; T.Add(FTransform(D.ToOrientationQuat(), (A + B) / 2, FVector(D.Size() / 100, W / 100, W / 250))); BarData.Append({C.R, C.G, C.B, I}); };
	const FLinearColor Good(1.f, .56f, .12f), Dry(.25f, .5f, 1.f), Bad(1.f, .08f, .03f); auto Up = [&](const FVector& Q) { return FVector(Q.X, Q.Y, Field->HeightAt(Q.X, Q.Y) + 14); };
	if (bWay) for (int32 i = 1; i < Way.Line.Num(); ++i)
	{
		const FCityFrame& A = Way.Line[i - 1]; const FCityFrame& B = Way.Line[i]; const bool bBad = Way.Blocked >= 0 && i >= Way.Blocked - 1, bDry = Way.DryAt >= 0 && i > Way.DryAt; const FLinearColor C = bBad ? Bad : bDry ? Dry : Good; const float I = bPlan ? 5.f : 1.6f;
		for (float S : {-1.f, 0.f, 1.f}) for (float e : {-200.f, 200.f}) if (S != 0 || City->bMouth) Bar(Up(A.Out(FVector(1500 + Ship::Sx, S * AWCCity::ShoeY + e, 0))), Up(B.Out(FVector(1500 + Ship::Sx, S * AWCCity::ShoeY + e, 0))), bPlan ? 16 : 7, C, I);      // what the shoes will take
		if (bPlan && i % 6 == 0) for (float S : {-1.f, 1.f}) Bar(Up(B.Out(FVector(0, S * Ship::HalfW, 0))), Up(B.Out(FVector(260, S * Ship::HalfW, 0))), 12, C, I * .5f);
	}
	if (bWay && bPlan) { const FCityFrame& E = Way.Line.Last(); const FVector Q[] = {FVector(-Ship::HalfL, -Ship::HalfW, 0), FVector(Ship::HalfL, -Ship::HalfW, 0), FVector(Ship::HalfL + 450, 0, 0), FVector(Ship::HalfL, Ship::HalfW, 0), FVector(-Ship::HalfL, Ship::HalfW, 0)}; for (int32 k = 0; k < 5; ++k) { const FVector a = E.Out(Q[k]), b = E.Out(Q[(k + 1) % 5]); for (int32 s = 0; s < 6; ++s) Bar(Up(FMath::Lerp(a, b, s / 6.f)), Up(FMath::Lerp(a, b, (s + 1) / 6.f)), 22, Way.Blocked >= 0 ? Bad : Way.bDry ? Dry : Good, 6); } }
	// Bearings read off the marked rounds, on the survey map only.
	if (bPlan) for (auto& B : City->Bearings) { const FVector2D D = CityTurn(FVector2D(1, 0), B.Yaw); for (float s = 600; s < 42000; s += 700) { const FVector2D a = B.From + D * s, b = a + D * 420; if (b.X > AWCField::X0 + 39900 || FMath::Abs(b.Y) > 9900) break; Bar(FVector(a, Field->HeightAt(a.X, a.Y) + 40), FVector(b, Field->HeightAt(b.X, b.Y) + 40), 26, FLinearColor(.3f, 1.f, .75f), 7); } }
	Bars->ClearInstances(); if (T.Num()) { Bars->AddInstances(T, false, true, false); for (int32 i = 0; i < T.Num(); ++i) Bars->SetCustomData(i, MakeArrayView(&BarData[i * 4], 4), false); Bars->MarkRenderStateDirty(); }
	const int32 Key = City->Route.Num() * 10 + City->Drive.Leg; if (Key != StakesShown) { StakesShown = Key; for (auto& C : StakeParts) if (C) C->DestroyComponent(); StakeParts.Reset(); for (int32 i = City->Drive.Leg; i < City->Route.Num(); ++i) { const FCityStake& S = City->Route[i]; if (S.bAuto) continue; const FTransform At(FRotator(0, S.Yaw, 0), FVector(S.P, Field->HeightAt(S.P.X, S.P.Y) - 8), FVector(1.6f)); for (auto* N : {TEXT("Beacon"), TEXT("Beacon_Lens")}) if (WCA::Mesh(N)) StakeParts.Add(WCA::AddMesh(Land, Land->GetRootComponent(), N, At)); } }
}

// ---------------------------------------------------------------- salvage
int32 AWCCityMode::LootNear(const FVector& P, float R) const { int32 B = -1; double Bd = R; for (int32 i = 0; i < Land->Loot.Num(); ++i) if (!Land->Loot[i].bGone) if (const double d = FVector::Dist2D(P, Land->Loot[i].P); d < Bd) { Bd = d; B = i; } return B; }
void AWCCityMode::TakeLoot(int32 i) { auto& K = Land->Loot[i]; K.bGone = true; for (auto& C : K.Parts) if (C) C->SetVisibility(false, true); Fx->PlayUI(TEXT("Unlock_Chime"), .3f); Toast(K.Kind ? FString::Printf(TEXT("%s. Get it home to use it."), PartName(K.Kind - 1)) : FString(TEXT("One drum of fuel. Get it home."))); }
void AWCCityMode::GiveBack(const TArray<int32>& Kinds, const FVector& P)
{
	for (int32 k : Kinds) for (auto& K : Land->Loot) if (K.bGone && K.Kind == k) { K.bGone = false; const FVector2D Q = FVector2D(P) + CityTurn(FVector2D(160, 0), Rng.FRandRange(0.f, 360.f)); K.P = FVector(Q, Field->HeightAt(Q.X, Q.Y)); for (auto& C : K.Parts) if (C) { C->SetWorldLocation(K.P - FVector(0, 0, 9)); C->SetVisibility(true, true); } break; }
	Toast(TEXT("Whatever you were carrying is still out there"));
}
void AWCCityMode::Bring(const TArray<int32>& Kinds)
{
	for (int32 k : Kinds)
	{
		if (k == 0) { City->GiveFuel(AWCCity::FuelLeg); Announce(TEXT("ONE MORE LEG"), TEXT("A hundred metres of further decisions")); continue; } const int32 q = k - 1; City->Found |= 1 << q; if (q < 2) ++City->Triggers[q + 1]; else ++City->Oddities[q - 1]; ++City->Orders.Parts; Announce(FString(PartName(q)).ToUpper(), q < 2 ? TEXT("Look at a turret and press T to fit it") : TEXT("Look at a turret and press G to fit it"));
	}
	if (Kinds.Num()) Fx->PlayUI(TEXT("Unlock_Chime"), .5f);
}
void AWCCityMode::AtPump(float Dt)
{
	auto* P = Player(); if (!P || bWon || Page != ECityPage::None) return; const FVector A = AWCCityWorld::Pump(); const double Dc = FVector::Dist2D(FVector(City->Frame().P, 0), A); if (Dc > 2600) { PumpT = 0; return; }
	if (City->Moving() && Dc > 1600) return; const double D = FVector::Dist2D(P->Feet(), A); if (D > 1900) return; P->Prompt = PumpT > 0 ? FString::Printf(TEXT("Pumping  %d%%"), int32(PumpT / 5 * 100)) : FString(TEXT("[Hold E] Run the hose to the pump")); P->PromptColor = FLinearColor(.86f, .82f, .72f);
	auto* PC = UGameplayStatics::GetPlayerController(this, 0); if (P->Ghost.Contains(EKeys::E) || (PC && PC->IsInputKeyDown(EKeys::E))) PumpT += Dt; else PumpT = FMath::Max(0.f, PumpT - Dt * 2);
	if (PumpT > 5) { bWon = true; City->Fuel = City->FuelMax; Fx->PlayUI(TEXT("Unlock_Chime"), .6f); OpenPage(ECityPage::Report); }
}

// ---------------------------------------------------------------- what to do next
void AWCCityMode::Guide()
{
	Goal.Reset(); bGoalMark = false; auto* P = Player(); if (!P || Page != ECityPage::None) return; AWCCity* C = City; auto Mark = [&](const FVector& At) { GoalAt = At; bGoalMark = !P->bPlan && !P->bBuild; }; auto OnDeck = [&](ECityThing K, float Z) { for (auto& T : C->Things) if (T.Is(K)) return C->Frame().Out(FVector(T.P, C->Body().DeckZ + Z)); return C->Frame().Out(FVector(0, 0, 600)); };
	int32 Guns = 0, Hop = 0; for (auto& T : C->Things) { Guns += T.Is(ECityThing::Gun); Hop += T.Is(ECityThing::Hopper); } const bool bRoute = C->Route.Num() > C->Drive.Leg; const double X = C->Frame().P.X;
	if (P->Where == ECityWhere::Cart && !P->bDocked) { if (P->Cargo.Num()) { Goal = P->Drums() ? TEXT("Get the drum home. It is one more leg.") : TEXT("Get the parts home"); Mark(C->Frame().Out(FVector(Ship::FootX(), 0, 150))); } else { Goal = TEXT("Find fuel and parts. Lamps mark both."); int32 B = -1; double Bd = 1e9; for (int32 i = 0; i < Land->Loot.Num(); ++i) if (!Land->Loot[i].bGone && Mobs->Reach(FVector2D(Land->Loot[i].P))) if (const double d = FVector::Dist2D(P->CartP, Land->Loot[i].P); d < Bd) { Bd = d; B = i; } if (B >= 0) Mark(Land->Loot[B].P + FVector(0, 0, 170)); } return; }
	if (P->Where == ECityWhere::Ground) { Goal = TEXT("Back aboard by a ladder, or hold R and be winched"); const FVector2D Me(C->Frame().In(P->P)); double Bd = 1e18; for (auto& A : C->Ladders) if (const double d = FVector2D::DistSquared(Me, FVector2D(A.Foot(0))); d < Bd) { Bd = d; Mark(C->Frame().Out(A.Foot(150))); } return; }
	if (!Guns && C->SpareGun[C->Caliber]) { Goal = TEXT("Stand your two turrets on the outer walk, at the rail  [B]"); return; } if (!C->Line.Belts() && C->Spare[int(ECityThing::Belt)]) { Goal = TEXT("Lay a belt from the depot's side to the skip  [B]. Hold the mouse and drag."); const FVector2D O = FCityLine::Mid(FCityLine::Outlet(0)); Mark(C->Frame().Out(FVector(O, 500))); GoalAt = C->Frame().Out(FVector(O, 500)); bGoalMark = true; return; }
	if (!C->Line.Pickers() && C->Spare[int(ECityThing::Picker)]) { Goal = TEXT("Stand a picker over the belt. It takes one kind out of the mix  [B]"); return; }
	{ auto& O = C->Orders; if (C->WorksT >= 0) { Goal = TEXT("Keep them off until the works is done"); return; } if (O.Flight == FCityOrders::Landed && O.Sent == ECityOrder::ShipB && !C->RoomToGrow()) { Goal = TEXT("Too tight to unfold a ship here. Move to open street, then open the delivery."); return; } if (O.Flight == FCityOrders::Landed) { Goal = TEXT("A delivery is waiting on the courier pad"); Mark(C->Frame().Out(FVector(Ship::PadX, 0, 540))); return; } if (O.Full() && !O.Busy()) { Goal = TEXT("The crates are full. Pull the lever at the dock."); Mark(OnDeck(ECityThing::Dock, 150)); return; } if (!O.Done[0] && !O.Busy() && O.At == 0 && !C->bGo && (X < 2000 || O.Load[0][0] > 0)) { Goal = FString::Printf(TEXT("Load %.0f %s at the dock. The courier pays in machinery."), O.Now().Wants[0].N, *WCA::RoundName(O.Now().Wants[0].R).ToString()); Mark(OnDeck(ECityThing::Dock, 150)); if (O.Load[0][0] > 0 || C->Bins[int(O.Now().Wants[0].R)] > 200) return; } }
	if (C->Marks > 0 && !C->bGo && !C->Bearings.ContainsByPredicate([&](const AWCCity::FBearing& B) { return FVector2D::Distance(B.From, C->Frame().P) < 5000; })) { Goal = TEXT("There is a warm round on the bench. Go and read it."); Mark(OnDeck(ECityThing::Bench, 150)); return; }
	if (C->Hold == ECityHold::LastBite) { Goal = TEXT("Guns set? Then break through  [F]"); return; } if (C->Spare[int(ECityThing::Heavy)]) { Goal = TEXT("Place the water-cooled gun  [B]"); return; }
	if (C->Hold == ECityHold::NoFuel || C->Fuel < 1500) { Goal = P->bDocked ? TEXT("Low on fuel. Take the cart out and find a drum.") : TEXT("Find a drum of fuel"); Mark(C->Frame().Out(FVector(Ship::HatchX, 0, 480))); return; }
	if (FVector2D::Distance(C->Frame().P, FVector2D(AWCCityWorld::Pump())) < 2600 && !bWon) { Goal = TEXT("Stand near the pump side and hold E"); Mark(AWCCityWorld::Pump() + FVector(0, 0, 330)); return; }
	if (!bRoute) { Goal = X < 2000 ? TEXT("Plan the road ahead  [Q]. The city eats whatever it drives over.") : bWon ? TEXT("Go anywhere you like  [Q]") : TEXT("Plan the next stretch  [Q]"); return; } if (!C->bGo) { Goal = TEXT("Roll out  [F]"); return; }
	if (C->DryGuns() > 0) { Goal = TEXT("A turret is empty. Carry it a bucket from the bins, or give it a hopper."); Mark(OnDeck(ECityThing::Depot, 270)); return; } if (C->InTray() > C->TrayMax() * .6) { Goal = C->bShoesUp ? TEXT("The tray is full and the scoops are up. Hold E at the tray to help sort.") : TEXT("The tray is filling. Hold E there to help sort."); Mark(C->Frame().Out(FVector(Ship::DepotX + 160, 0, 560))); return; }
	if (!bWon) { Goal = X < 13500 ? TEXT("There is a pump beyond the bank at the end of this street") : C->bInBank ? TEXT("Eating through the bank") : TEXT("Reach the pump"); Mark(AWCCityWorld::Pump() + FVector(0, 0, 500)); }
}

void AWCCityMode::Tick(float Dt)
{
	Super::Tick(Dt); if (!City || !City->Things.Num()) return; if (UGameplayStatics::IsGamePaused(this)) { Shots(float(FApp::GetDeltaTime())); return; } const float Real = float(FApp::GetDeltaTime()); BannerAge += Real; ToastAge += Real; auto* P = Player(); const FVector Eye = P && P->GetController() ? P->Camera->GetComponentLocation() : City->Frame().Out(FVector(0, 0, 600));
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Dt / .05f), 1, 8); const float H = Dt / N; const double Clock = GetWorld()->GetTimeSeconds() - Dt; const bool bLive = Page == ECityPage::None || Page == ECityPage::Report;
	for (int32 i = 0; i < N; ++i)
	{
		if (!bLive) { City->Advance(1e-4f); break; } Played += H; Mobs->Advance(H, Clock + H * (i + 1)); City->Advance(H);
		// The louder it has been, the more there are. Standing still for a long time counts as loud too.
		Mobs->Tough = 1 + float(FMath::Min(1.2, Played / 1500)); const float Press = City->Lock > 0 || Played < 22 || Page != ECityPage::None ? 0 : .16f + FMath::Pow(City->Heat / 100, 1.1f) * 2.f + FMath::Min(.5f, float(Played) / 1500); SpawnAcc += Press * H; const int32 Cap = 26 + int32(City->Heat * 3.4f);
		while (SpawnAcc >= 1) { SpawnAcc -= 1; int32 Awake = Mobs->Alive(); if (Awake < Cap + 95) Mobs->SpawnFar(Eye, P ? P->Camera->GetForwardVector() : FVector::ForwardVector); }
	}
	if (bLive) AtPump(Dt); Mobs->Draw(); Field->Advance(Dt, Eye); Fx->Advance(Dt); DrawWay(Dt); Guide(); if (Bot) Tour(Dt); Shots(Real);
}

// ---------------------------------------------------------------- unattended checks
namespace
{
	// The packaged game keeps no log, so unattended runs leave their numbers in a file.
	void Note(const FString& S) { UE_LOG(LogWC, Display, TEXT("%s"), *S); static const bool b = FString(FCommandLine::Get()).Contains(TEXT("wcquit=")); if (!b) return; FString Set = TEXT("run"); FParse::Value(FCommandLine::Get(), TEXT("wcset="), Set); FFileHelper::SaveStringToFile(S + LINE_TERMINATOR, *(FPaths::ProjectSavedDir() / TEXT("Checks") / Set + TEXT(".txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append); }
	// Real pointer and key events, sent through the same door the operating system uses. x and y are fractions of the window.
	void ClickAt(float x, float y)
	{
		auto W = GEngine->GameViewport->GetWindow(); if (!W) { Note(TEXT("CLICK no window")); return; } auto& S = FSlateApplication::Get(); const FSlateRect R = W->GetClientRectInScreen(); const FVector2D P(R.Left + (R.Right - R.Left) * x, R.Top + (R.Bottom - R.Top) * y); const FModifierKeysState K; const TSet<FKey> D{EKeys::LeftMouseButton};
		S.ProcessMouseMoveEvent(FPointerEvent(0, P, P - FVector2D(4, 0), TSet<FKey>(), EKeys::Invalid, 0, K)); S.ProcessMouseButtonDownEvent(W->GetNativeWindow(), FPointerEvent(0, P, P, D, EKeys::LeftMouseButton, 0, K)); S.ProcessMouseButtonUpEvent(FPointerEvent(0, P, P, TSet<FKey>(), EKeys::LeftMouseButton, 0, K));
	}
	void Press(bool bDown)
	{
		auto W = GEngine->GameViewport->GetWindow(); if (!W) return; auto& S = FSlateApplication::Get(); const FSlateRect R = W->GetClientRectInScreen(); const FVector2D P((R.Left + R.Right) / 2, (R.Top + R.Bottom) / 2); const FModifierKeysState K;
		if (bDown) S.ProcessMouseButtonDownEvent(W->GetNativeWindow(), FPointerEvent(0, P, P, TSet<FKey>{EKeys::LeftMouseButton}, EKeys::LeftMouseButton, 0, K)); else S.ProcessMouseButtonUpEvent(FPointerEvent(0, P, P, TSet<FKey>(), EKeys::LeftMouseButton, 0, K));
	}
	void MenuClick(FName Button) { const FVector2D At = SWCCityMenu::Where(Button); ClickAt(float(At.X), float(At.Y)); }
	void Key(const FKey& K, bool bDown) { const FKeyEvent E(K, FModifierKeysState(), 0, false, 0, 0); auto& S = FSlateApplication::Get(); if (bDown) S.ProcessKeyDownEvent(E); else S.ProcessKeyUpEvent(E); }
}
void AWCCityMode::Wheel(float Real)
{
	// The wheel, with real keys: take it, drive, turn, back up, hand over, take it back, leave.
	static float At = 0; static FVector2D P0; static float Y0 = 0; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; auto Tap = [&](const FKey& K, float a) { if (On(a)) Key(K, true); if (On(a + .2f)) Key(K, false); }; auto Held = [&](const FKey& K, float a, float b) { if (On(a)) Key(K, true); if (On(b)) Key(K, false); };
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("WHEEL %s %s | x %.0f y %.0f yaw %.1f v %.0f hand %d go %d"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, C->Frame().P.X, C->Frame().P.Y, C->Frame().Yaw, C->Drive.V, C->bHand, C->bGo)); Snap(FString(TEXT("w_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); }; auto Mark = [&] { P0 = C->Frame().P; Y0 = C->Frame().Yaw; }; const FVector2D Fw = CityTurn(FVector2D(1, 0), Y0);
	if (On(3)) { P->L = FVector(690, 0, 420); P->Look(C->Frame().Yaw, 4); } Tap(EKeys::E, 4); if (On(5)) { Is(TEXT("take the wheel"), P->Where == ECityWhere::Helm && C->bHand); Mark(); }
	Held(EKeys::W, 5.2f, 11); if (On(11)) { Is(TEXT("forward"), ((C->Frame().P - P0) | Fw) > 300); } if (On(15)) { Is(TEXT("rolls to a stop"), FMath::Abs(C->Drive.V) < 1); Mark(); } Held(EKeys::D, 15.2f, 19); if (On(19)) { Is(TEXT("turns right on the spot"), C->Frame().Yaw - Y0 > 8); } if (On(20)) Mark(); Held(EKeys::A, 20.2f, 25); if (On(25)) Is(TEXT("turns left"), Y0 - C->Frame().Yaw > 8);
	if (On(27)) Mark(); Held(EKeys::S, 27.2f, 32); if (On(32)) Is(TEXT("backs up"), ((C->Frame().P - P0) | Fw) < -200); Tap(EKeys::F, 35); if (On(36)) Is(TEXT("no beacons no autopilot"), C->bHand); if (On(37)) { C->AddStake({FVector2D(5200, -200), 0}); C->AddStake({FVector2D(9000, 200), 0}); } Tap(EKeys::F, 38); if (On(44)) Is(TEXT("autopilot takes over"), !C->bHand && C->bGo && C->Moving());
	Held(EKeys::A, 45, 47); if (On(47)) Is(TEXT("a lever takes it back"), C->bHand && !C->bGo && C->Route.Num() == 2); Tap(EKeys::F, 48); if (On(52)) Is(TEXT("autopilot again"), !C->bHand && C->Moving()); if (On(52.5f)) P->HelmBack = 2700; if (On(54)) Is(TEXT("view pulled back"), P->HelmShown > 2000); Tap(EKeys::E, 55); if (On(57)) { Is(TEXT("leave it running"), P->Where == ECityWhere::Aboard && C->Moving()); C->Money = 0; }
	// Straight into a building, by hand.
	if (On(58)) { C->bGo = false; C->Route.Reset(); C->Drive.Leg = 0; C->Drive.V = 0; C->Drive.F.P = FVector2D(1500, 2900); C->Drive.F.Yaw = 0; P->L = FVector(690, 0, 420); P->Look(0, 4); } Tap(EKeys::E, 60); Held(EKeys::W, 61, 68); if (On(68)) { Is(TEXT("stops at a building"), C->Hold == ECityHold::Corner && FMath::Abs(C->Drive.V) < 1); Mark(); } Held(EKeys::S, 69, 74); if (On(74)) Is(TEXT("backs away from it"), C->Frame().P.X < P0.X - 200);
}
void AWCCityMode::Legs(float Real)
{
	// The hull on foot: tracks that grip, ladder down, ramp up, ladder, cart out and home.
	static float At = 0; static FVector K0; static int32 Lk = -1; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; const FCityFrame& F = C->Frame(); auto Held = [&](const FKey& K, float a, float b) { if (On(a)) Key(K, true); if (On(b)) Key(K, false); }; auto Tap = [&](const FKey& K, float a) { Held(K, a, a + .2f); };
	auto Is = [&](const TCHAR* N, bool bOk) { const FVector Q = P->Where == ECityWhere::Ground ? P->P : P->Where == ECityWhere::Cart ? P->CartP : P->L; Note(FString::Printf(TEXT("SHIP %s %s | where %d at %.0f %.0f %.0f docked %d prompt '%s'"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, int32(P->Where), Q.X, Q.Y, Q.Z, P->bDocked, *P->Prompt)); Snap(FString(TEXT("s_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); };
	if (On(2)) { C->AddStake({FVector2D(5200, 0), 0}); C->bGo = true; bCam = true; } if (At > 2 && At < 10) { CineAt = F.Out(FVector(900, 1750, 230)); CineLook = FRotator(-3, F.Yaw - 112, 0); CineFov = 60; }
	if (On(8)) { Lk = -1; for (int32 i = 0; i < 112; ++i) { const FVector Q = F.In(C->LinkAt(i)); if (Q.Z < 21 && Q.X > 640 && Q.X < 760) Lk = i; } K0 = C->LinkAt(Lk); } if (On(8.4f)) { const double D = FVector::Dist2D(K0, C->LinkAt(Lk)); Note(FString::Printf(TEXT("SHIP link slipped %.2f cm at %.0f cm/s"), D, C->Drive.V)); Is(TEXT("tracks grip"), Lk >= 0 && D < 2 && C->Drive.V > 100); }
	if (On(10)) { C->bGo = false; bCam = false; } if (On(12)) { P->L = C->Ladders[0].Top(420); P->Look(F.Yaw + 180, -20); Is(TEXT("ladder is folded away"), C->Ladders[0].T == 0); } Tap(EKeys::E, 12.5f); if (On(15.2f)) { Is(TEXT("down the stern ladder"), P->Where == ECityWhere::Ground && P->P.Z < 80); P->Look(F.Yaw, 5); } Tap(EKeys::E, 15.5f); if (On(18.5f)) { Is(TEXT("up the stern ladder"), P->Where == ECityWhere::Aboard && P->L.Z > 415); P->Where = ECityWhere::Ground; P->P = F.Out(FVector(-2000, 0, 30)); P->Look(F.Yaw, 0); }
	Held(EKeys::W, 21, 24); if (On(24.5f)) Is(TEXT("walk up the ramp"), Ship::InBay(P->L) && P->Where == ECityWhere::Aboard); Tap(EKeys::E, 25); if (On(26)) Is(TEXT("into the cart"), P->Where == ECityWhere::Cart); Held(EKeys::W, 26.5f, 30.5f); if (On(30.5f)) Is(TEXT("cart rolls out"), !P->bDocked); Held(EKeys::S, 34, 41); if (On(41)) Is(TEXT("cart backs home"), P->bDocked); if (On(45)) Is(TEXT("cart parked"), P->bDocked && P->Dock <= 0); Tap(EKeys::E, 46); if (On(47)) { Is(TEXT("up the ladder"), P->Where == ECityWhere::Aboard && P->L.Z > 415); }
	// Round the whole outer walk, by hand, without falling off or snagging.
	static const FVector2D Ring[] = {{-960, 0}, {-930, -120}, {-1050, -125}, {-1040, -690}, {0, -640}, {1100, -640}, {1100, 640}, {0, 640}, {-1040, 640}, {-930, 200}, {-930, 0}}; static int32 Rg = 0; if (At > 48 && Rg < 11 && P->Where == ECityWhere::Aboard) { const FVector2D D = Ring[Rg] - FVector2D(P->L); P->Ghost.Reset(); if (D.Size() < 60) ++Rg; else { P->Look(F.Yaw + float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))), -4); P->Ghost.Add(EKeys::W); } if (Rg == 11) { P->Ghost.Reset(); Is(TEXT("all the way round"), P->L.Z > 415); } } if (On(76) && Rg < 11) Is(TEXT("all the way round"), false);
}
void AWCCityMode::Belts(float Real)
{
	// A first line, laid with the mouse: depot to skip, a picker, a branch to the edge lane, and a gun that feeds itself.
	static float At = 0; static int32 N0 = 0; static double S0 = 0, Z0 = 0; static Round R0 = Round::Count; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; const FCityFrame& F = C->Frame(); auto Tap = [&](const FKey& K, float a) { if (On(a)) Key(K, true); if (On(a + .2f)) Key(K, false); };
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("BELT %s %s | belts %d pickers %d spare %d moved %.0f tray %.0f sorted %.0f prompt '%s'"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, C->Line.Belts(), C->Line.Pickers(), C->Spare[int(ECityThing::Belt)], C->Line.Moved, C->InTray(), C->Sorted, *P->Prompt)); Snap(FString(TEXT("b_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); };
	auto See = [&](float X, float Y, float Z) { const FRotator R = (F.Out(FVector(X, Y, Z)) - P->Camera->GetComponentLocation()).Rotation(); P->Look(float(R.Yaw), float(R.Pitch)); }; auto Pick = [&](ECityThing K) { P->ListKit(); for (int32 i = 0; i < P->Kit.Num(); ++i) if (P->Kit[i].Kind == K) P->Slot = i; }; const float D = C->Body().DeckZ; static Round Cal = Round::R9mm; for (int32 r = 0; r < 3; ++r) if (C->SpareGun[r]) Cal = AWCCity::BinRound(r);
	if (On(3)) { P->L = FVector(-300, 610, D); P->Where = ECityWhere::Aboard; } Tap(EKeys::B, 3.3f); if (On(4)) { Pick(ECityThing::Belt); N0 = C->Spare[int(ECityThing::Belt)]; } if (At > 4 && At < 5.2f) See(50, 300, D); if (On(5)) Press(true); if (At > 5.2f && At < 6.6f) See(-650, 100, D + 40); if (On(6)) Is(TEXT("drag shows the way"), P->DragFrom >= 0 && P->bPutOk); if (On(6.3f)) Press(false);
	if (On(7)) Is(TEXT("belt laid to the skip"), C->Line.Belts() >= 8 && C->Spare[int(ECityThing::Belt)] == N0 - C->Line.Belts());
	if (On(7.2f)) { Pick(ECityThing::Picker); P->Turn = 90; } if (At > 7.2f && At < 8.6f) See(-350, 300, D + 40); if (On(8)) Press(true); if (On(8.2f)) Press(false); if (On(8.7f)) Is(TEXT("picker placed"), C->Line.Pickers() == 1);
	if (On(9)) { C->Money = 2000; Key(EKeys::Tab, true); } if (On(9.2f)) Key(EKeys::Tab, false); if (On(10)) { Is(TEXT("catalogue shows the line"), P->bShop); C->Reward(ECityOrder::FirstLine); } Tap(EKeys::Tab, 10.5f); if (On(11.2f)) Is(TEXT("edge lane fitted"), C->Line.EdgeKind == 1 && !P->bShop);
	Tap(EKeys::B, 11.4f); if (On(12)) Pick(ECityThing::Belt); if (At > 12 && At < 12.9f) See(-350, 300, D + 100); if (On(12.6f)) { N0 = C->Line.Belts(); Press(true); } if (At > 12.9f && At < 13.8f) See(-350, 500, D + 30); if (On(13.4f)) Press(false); if (On(14)) Is(TEXT("branch meets the edge lane"), C->Line.Belts() == N0 + 1 && C->Line.C[FCityLine::At(FVector2D(-350, 400))].Out == 1);
	if (On(14.2f)) { P->ListKit(); for (int32 i = 0; i < P->Kit.Num(); ++i) if (P->Kit[i].Kind == ECityThing::Gun) P->Slot = i; FString Why; P->PutAt = FVector2D(-600, 735); P->Turn = 90; P->bPutOk = C->CanPut(ECityThing::Gun, P->PutAt, 90, -1, &Why); if (!P->Place()) Note(Why); } Tap(EKeys::B, 14.6f);
	if (At > 15.2f && At < 17) See(-350, 300, D + 100); if (On(15.6f)) { const auto& Q = C->Line.C[FCityLine::At(FVector2D(-350, 300))]; R0 = Q.Pick; Is(TEXT("picker says what it takes"), P->Prompt.Contains(TEXT("[E] Next caliber"))); } Tap(EKeys::E, 15.8f); if (On(16.4f)) Is(TEXT("E changes the caliber"), C->Line.C[FCityLine::At(FVector2D(-350, 300))].Pick != R0); if (On(16.8f)) { C->Line.C[FCityLine::At(FVector2D(-350, 300))].Pick = Cal; ++C->Line.Version; S0 = C->Sorted; }
	if (On(17)) { bCam = true; } if (At > 17 && At < 36) { CineAt = F.Out(FVector(-60, 690, D + 260)); CineLook = (F.Out(FVector(-450, 330, D + 20)) - CineAt).Rotation(); CineFov = 70; } if (On(26)) Snap(TEXT("b_running"));
	if (On(36)) { bCam = false; int32 g = -1; for (int32 i = 0; i < C->Things.Num(); ++i) if (C->Things[i].Is(ECityThing::Gun)) g = i; int32 Mixed = 0, Edge = 0; for (auto& Q : C->Line.C) if (Q.K == FLineCell::Edge) for (auto& L : Q.Lots) { ++Edge; Mixed += L.R != Cal; } Note(FString::Printf(TEXT("BELT edge carries %d lots, %d of the wrong kind"), Edge, Mixed)); Is(TEXT("the gun feeds itself"), g >= 0 && C->Line.Moved >= 200 && C->Things[g].Mag + C->Things[g].N > 100 && !Mixed); Is(TEXT("the skip counts the rest"), C->Sorted > S0 + 300); }
	// Across the belt on foot, then a ride along it.
	if (On(37)) { P->L = FVector(-480, 440, D); P->Look(F.Yaw - 90, -10); Z0 = 0; Key(EKeys::W, true); } if (At > 37 && At < 39) Z0 = FMath::Max(Z0, P->L.Z - D); if (On(38.4f)) Key(EKeys::W, false); if (On(39)) { Note(FString::Printf(TEXT("BELT stepped %.0f high, now at %.0f %.0f"), Z0, P->L.X, P->L.Y)); Is(TEXT("step over the belt"), Z0 > 35 && P->L.Y < 240 && P->L.Z < D + 5); P->L = FVector(-100, 300, D + 47); } if (On(41)) { Note(FString::Printf(TEXT("BELT carried to %.0f %.0f %.0f"), P->L.X, P->L.Y, P->L.Z)); Is(TEXT("belt carries you"), P->L.X < -200); }
	Tap(EKeys::B, 41.5f); if (On(42)) { P->L = FVector(-150, 420, D); N0 = C->Line.Belts(); } if (At > 42 && At < 43.4f) See(-150, 300, D + 40); Tap(EKeys::X, 42.8f); if (On(43.4f)) { Is(TEXT("X takes up a metre"), C->Line.Belts() == N0 - 1); C->Line.SetEdge(2); P->L = FVector(-1000, 0, D); }
	if (At > 44 && At < 47) { bCam = true; CineAt = F.Out(FVector(-1100, -900, D + 900)); CineLook = (F.Out(FVector(0, 0, D)) - CineAt).Rotation(); } if (On(46)) Is(TEXT("full circle"), C->Line.EdgeKind == 2);
}
void AWCCityMode::Freight(float Real)
{
	// An order from start to finish with real keys: bucket, dock, lever, delivery. Then what the other orders change.
	static float At = 0; static double V0 = 0; static int32 K = 0; static FVector2D K5 = FVector2D::ZeroVector; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; const FCityFrame& F = C->Frame(); FCityOrders& O = C->Orders; auto Tap = [&](const FKey& K1, float a) { if (On(a)) Key(K1, true); if (On(a + .2f)) Key(K1, false); };
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("ORDER %s %s | at %d flight %d load %.0f %.0f %.0f prompt '%s' goal '%s'"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, O.At, int32(O.Flight), O.Load[O.At][0], O.Load[O.At][1], O.Load[O.At][2], *P->Prompt, *Goal)); Snap(FString(TEXT("o_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); };
	auto See = [&](float X, float Y, float Z) { const FRotator R = (F.Out(FVector(X, Y, Z)) - P->Camera->GetComponentLocation()).Rotation(); P->Look(float(R.Yaw), float(R.Pitch)); }; const float D = C->Body().DeckZ; const FVector2D Bin = C->BinAt(1), Dock(FCityOrders::DockX, FCityOrders::DockY);
	if (On(3)) { C->Bins[int(Round::R9mm)] = 900; C->bStanding = false; P->L = FVector(Bin.X - 130, Bin.Y, D); } if (At > 3 && At < 4.4f) See(Bin.X, Bin.Y, D + 70); Tap(EKeys::E, 4); if (On(4.6f)) V0 = C->Bins[int(Round::R9mm)];
	if (On(5)) P->L = FVector(Dock.X + 170, Dock.Y, D); if (At > 5 && At < 9) See(Dock.X, Dock.Y, D + 60); if (On(6)) Is(TEXT("dock takes the bucket"), P->Prompt.Contains(TEXT("Tip in"))); Tap(EKeys::E, 6.4f); if (On(7)) Is(TEXT("bucket counted"), O.Load[0][0] >= 100);
	if (On(7.5f)) { for (int32 i = 0; i < 20 && O.Need(Round::R9mm) > 0; ++i) C->Tip(Dock, Round::R9mm, 20); } if (On(8.2f)) Is(TEXT("belt fills the crate"), O.Full() && !C->Tip(Dock, Round::Slug, 20)); Tap(EKeys::E, 8.5f); if (On(9.4f)) Is(TEXT("lever sends it"), O.Flight == FCityOrders::Out && C->Skiff == ECitySkiff::Coming);
	if (At > 9.5f && At < 11) See(FCityOrders::BoardX, Dock.Y, D + 150); if (On(10.6f)) Is(TEXT("board says it is in the post"), O.Busy());
	if (O.Flight == FCityOrders::Landed && K == 0 && C->Skiff == ECitySkiff::Away) { K = 1; V0 = At; P->L = FVector(-1160, 0, D); Is(TEXT("delivery on the pad"), true); } if (K == 1 && At < V0 + 2.5) See(Ship::PadX + 40, 0, D + 40); if (K == 1) { if (W < V0 + 1.5 && At >= V0 + 1.5) { Is(TEXT("pad offers the box"), P->Prompt.Contains(TEXT("Open the delivery"))); Key(EKeys::E, true); } if (W < V0 + 1.7 && At >= V0 + 1.7) Key(EKeys::E, false); if (At >= V0 + 2.4) { K = 2; Is(TEXT("edge lane fitted"), O.Done[0] && C->Line.EdgeKind == 1 && O.Flight == FCityOrders::Idle); } }
	if (On(72)) { if (K < 2) Is(TEXT("delivery came"), false); P->L = FVector(Dock.X + 260, Dock.Y, D); } if (At > 72 && At < 74.4f) See(FCityOrders::BoardX, Dock.Y, D + 130); Tap(EKeys::T, 73); if (On(74)) Is(TEXT("board turns the page"), O.At != 0 && O.Open(O.At)); if (On(74.2f)) { O.At = int32(ECityOrder::Business); O.Parts = 2; } if (At > 74.4f && At < 77) See(Dock.X, Dock.Y, D + 50); Tap(EKeys::E, 75.4f); if (On(76)) Is(TEXT("crate of parts loaded"), O.Load[2][1] == 1 && O.Parts == 1);
	if (On(77)) { C->Reward(ECityOrder::Business); C->Reward(ECityOrder::FullCircle); bCam = true; } if (At > 77 && At < 81) { CineAt = F.Out(FVector(-2500, 1500, 520)); CineLook = (F.Out(FVector(-1250, 100, 240)) - CineAt).Rotation(); CineFov = 60; } if (On(80)) Is(TEXT("new stern"), Ship::RampRun > 500);
	if (On(81)) { bCam = false; P->Where = ECityWhere::Ground; P->P = F.Out(FVector(-2250, 0, 30)); P->Look(F.Yaw, 0); } if (On(82.5f)) Key(EKeys::W, true); if (On(86.2f)) Key(EKeys::W, false); if (On(86.5f)) { Is(TEXT("up the wide ramp"), Ship::InBay(P->L) && P->Where == ECityWhere::Aboard); P->Where = ECityWhere::Ground; P->P = F.Out(FVector(-1330, Ship::StairY, 30)); P->Look(F.Yaw, 5); } if (On(87)) Key(EKeys::E, true); if (On(87.3f)) Key(EKeys::E, false); if (On(90.3f)) Is(TEXT("up the ladder by the ramp"), P->Where == ECityWhere::Aboard && P->L.Z > 415);
	// A beacon behind a building. The second opinion goes round it.
	if (On(91))
	{
		P->Where = ECityWhere::Aboard; P->L = FVector(-400, 420, D); C->bGo = false; C->Route.Reset(); C->Drive.Leg = 0; C->Drive.V = 0; C->Drive.F.P = FVector2D(15800, 2600); C->Drive.F.Yaw = 0; C->Fuel = 90000; TArray<FCityStake> Try; for (double x = 1000; x < 31000; x += 2000) for (double y = -7500; y <= 7500; y += 1500) { const FCityStake S{FVector2D(x, y), 0}; FCityPreview V; C->Preview(&S, V); if (V.Blocked >= 0) Try.Add(S); }
		C->Reward(ECityOrder::Opinion); int32 Good = 0; double Worst = 0; double Long = 0; FCityStake Best; for (auto& S : Try) { FCityPreview V; const double T0 = FPlatformTime::Seconds(); C->WayTo(S); Worst = FMath::Max(Worst, FPlatformTime::Seconds() - T0); C->Preview(&S, V); if (V.Blocked >= 0) continue; ++Good; } { Best = {FVector2D(22200, 5500), 0}; FCityPreview V; C->Preview(&Best, V); Long = V.Blocked < 0 ? V.Length : 0; FString Z; for (auto& S : C->WayTo(Best)) Z += FString::Printf(TEXT(" %.0f,%.0f/%.0f"), S.P.X, S.P.Y, S.Yaw); Note(TEXT("ORDER legs") + Z + FString::Printf(TEXT(" blocked %d at %.0f %.0f yaw %.0f of %d dry %d"), V.Blocked, V.Line.Last().P.X, V.Line.Last().P.Y, V.Line.Last().Yaw, V.Line.Num(), V.DryAt)); }
		Note(FString::Printf(TEXT("ORDER %d blocked beacons, %d now reachable, worst plan %.1f ms, driving to %.0f %.0f over %.0f m in %d legs"), Try.Num(), Good, Worst * 1000, Best.P.X, Best.P.Y, Long / 100, C->WayTo(Best).Num())); Is(TEXT("ways round are found"), Good > 5 && Long > 0); C->AddStake(Best); C->bGo = true; V0 = 0; K = 5; K5 = Best.P;
	}
	if (At > 91.5f && At < 232) { C->HouseHP = C->HouseMax(); if (C->Hold == ECityHold::Corner) V0 = 1; if (C->Fuel < 5000) C->GiveFuel(10000); if (C->Hold == ECityHold::LastBite) C->bBiteOk = true; } if (On(231)) Is(TEXT("drives it without a scratch"), V0 == 0 && FVector2D::Distance(F.P, K5) < 400);
}
void AWCCityMode::Twins(float Real)
{
	// Two lanes: calibers keep apart, both guns eat, the gun in the tub is fed from below, and nothing goes missing.
	static float At = 0; static double Sum0 = 0; static int32 G1 = -1, G2 = -1, Hv = -1; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; auto& Ln = C->Line; const float D = C->Body().DeckZ; const FCityFrame& F = C->Frame();
	int32 n0 = 0, n1 = 0, Wrong = 0; for (auto& Q : Ln.C) if (Q.K == FLineCell::Edge) for (int32 k = 0; k < 2; ++k) for (auto& L : Q.Lane(k)) { ++(k ? n1 : n0); Wrong += C->EdgeRoom(L.R) > 0 && Ln.LaneOf[int(L.R)] != k; }
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("TWIN %s %s | lanes %d %d astray %d hoists %d"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, n0, n1, Wrong, C->Hoists.Num())); }; auto Cam = [&](const FVector& A, const FVector& B, float Fv) { bCam = true; CineAt = F.Out(A); CineLook = (F.Out(B) - CineAt).Rotation(); CineFov = Fv; };
	if (On(3)) for (auto o : {ECityOrder::FirstLine, ECityOrder::FullCircle, ECityOrder::Business, ECityOrder::Corner}) C->Reward(o); if (On(4)) C->Splice();
	if (On(6)) { C->Reward(ECityOrder::Mouth); FString Y; auto Gun = [&](ECityThing K, double X, double Yy, float Yaw, Round R) { const int32 g = C->CanPut(K, FVector2D(X, Yy), Yaw, -1, &Y) ? C->Put(K, FVector2D(X, Yy), Yaw, R) : -1; if (g < 0) Note(TEXT("TWIN no room: ") + Y); return g; }; G1 = Gun(ECityThing::Gun, 300, 935, 90, Round::R556); G2 = Gun(ECityThing::Gun, -650, 935, 90, Round::R9mm); Hv = Gun(ECityThing::Heavy, -1759, 959, 135, Round::R762); for (int32 g : {G1, G2, Hv}) if (g >= 0) { C->Things[g].N = 0; C->Things[g].Mag = 0; } C->Known[int(Round::R762)] = true; }
	if (On(8)) { C->Reward(ECityOrder::Lanes); C->Spare[int(ECityThing::Belt)] = 40; for (double& t : C->Tray) t = 0; for (Round R : {Round::R556, Round::R9mm, Round::R762}) C->Tray[int(R)] = 1200; FString Y; const auto Q = Ln.Path(FCityLine::Outlet(0), FCityLine::At(FVector2D(650, 600)), true); if (Ln.Can(Q, &Y)) Ln.Lay(Q, 1); else Note(TEXT("TWIN no belt: ") + Y); }
	if (At > 60 && At < 80) C->Tray[int(Round::R762)] = 0; if (At > 8 && At < 80) for (Round R : {Round::R556, Round::R9mm, Round::R762}) if (At < 60 || R != Round::R762) C->Tray[int(R)] = FMath::Max(C->Tray[int(R)], 700.);
	if (On(9)) Is(TEXT("a lift stands by the tub"), C->Hoists.Num() == 1); if (At > 14 && At < 18) Cam(FVector(520, 520, D + 170), FVector(240, 720, D + 40), 62); if (On(17)) { Is(TEXT("both lanes run"), n0 > 2 && n1 > 2); Snap(TEXT("t_lanes")); } if (At > 18 && At < 24) Cam(FVector(-1330, 1080, D + 330), FVector(-1620, 820, D + 120), 66);
	if (On(54)) Is(TEXT("calibers keep apart"), Wrong == 0 && n0 + n1 > 10); if (On(55)) { auto Fed = [&](int32 g) { return g >= 0 && C->Things[g].N + C->Things[g].Mag > 40; }; Is(TEXT("both guns eat"), Fed(G1) && Fed(G2)); Note(FString::Printf(TEXT("TWIN old gun has %d"), Hv >= 0 ? C->Things[Hv].Mag : -1)); Is(TEXT("the lift feeds the old gun"), Hv >= 0 && C->Things[Hv].Mag > 40); }
	if (At > 48 && At < 54) Cam(FVector(-1330, 1080, D + 330), FVector(-1620, 820, D + 120), 66); if (On(52)) Snap(TEXT("t_lift")); if (At > 55 && At < 62) Cam(FVector(-1150, 400, D + 260), FVector(-1480, 720, D + 60), 64); if (On(57)) Snap(TEXT("t_corner"));
	// A left turn, which the art only has in a mirror. Then up with the whole ring: every round goes to the bins.
	if (On(60)) { Ln.TakeRun(FCityLine::At(FVector2D(-450, 700))); int32 E = 0; for (auto& Q : Ln.C) E += Q.K == FLineCell::Edge; Is(TEXT("ring lifts out"), E == 0 && C->Spare[int(ECityThing::Edge)] == 86); FString Y; const auto Q = Ln.Path(FCityLine::At(FVector2D(650, 700)), FCityLine::At(FVector2D(-150, 700)), false); if (Ln.Can(Q, &Y, true)) Ln.Lay(Q, 2, true); else Note(TEXT("TWIN no lane: ") + Y); const auto Q2 = Ln.Path(FCityLine::At(FVector2D(-150, 700)), FCityLine::At(FVector2D(-450, 500)), true); if (Ln.Can(Q2, &Y, true)) Ln.Lay(Q2, 2, true); const auto Q3 = Ln.Path(FCityLine::At(FVector2D(-450, 500)), FCityLine::At(FVector2D(-650, 700)), false); if (Ln.Can(Q3, &Y, true)) Ln.Lay(Q3, 1, true); for (Round R : {Round::R556, Round::R9mm}) C->Tray[int(R)] = 900; for (int32 g : {G1, G2}) if (g >= 0) { C->Things[g].N = 0; C->Things[g].Mag = 0; } }
	if (At > 62 && At < 80) Cam(FVector(-760, 330, D + 330), FVector(-330, 650, D + 20), 66); if (On(76)) { Snap(TEXT("t_bends")); Is(TEXT("two lanes round both bends"), Wrong == 0 && n0 > 0 && n1 > 0); Is(TEXT("no belt by the tub, no lift"), C->Hoists.Num() == 0); } if (On(80)) bCam = false;
}
void AWCCityMode::Fences(float Real)
{
	// Walk, run at an angle and jump at every half metre of the railing, on the first hull, with the tubs on, and on the long one. Nobody may get off except by a ladder or the pad.
	static float At = 0; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; const float D = C->Body().DeckZ; const FCityFrame& F = C->Frame();
	auto Go = [&](const FVector2D& From, float Yaw, bool bJump, int32 n = 110) { P->Where = ECityWhere::Aboard; P->L = FVector(From, D + C->Line.Top(From)); P->bAir = false; P->VZ = 0; P->Look(F.Yaw + Yaw, 0); if (bJump) { P->VZ = 440; P->bAir = true; } for (int32 i = 0; i < n && P->Where == ECityWhere::Aboard; ++i) P->Walk(1.f / 60); };
	auto Round1 = [&](const TCHAR* N)
	{
		int32 Out = 0, Low = 0, In = 0, Tries = 0; FString Bad; const float Hl = Ship::HalfL, Hw = Ship::HalfW;
		auto Try = [&](const FVector2D& S, float Yaw) { for (float a : {0.f, -48.f, 48.f}) for (bool j : {false, true}) { bool bIn = false; for (auto& T : C->Things) if (!T.Is(ECityThing::Pad) && CityOverlap({S, FVector2D(29, 29), T.Yaw}, C->Foot(T))) bIn = true; if (bIn || C->Post(S, 0)) continue; ++Tries; Go(S, Yaw + a, j); const bool bPad = Ship::OnPad(FVector2D(P->L), 60); const bool bOff = P->Where != ECityWhere::Aboard && !bPad && !(Yaw == 180 && (S.Y > -520 && S.Y < 640)); FVector2D Tb; const bool bT = C->bCorner && P->Where == ECityWhere::Aboard && AWCCity::Tub(FVector2D(P->L), &Tb) && FVector2D::Distance(FVector2D(P->L), Tb) < 175; Out += bOff; Low += P->Where == ECityWhere::Aboard && !bPad && P->L.Z < D - 5; In += bT; if ((bOff || bT) && Bad.Len() < 160) Bad += FString::Printf(TEXT("(%.0f,%.0f y%.0f j%d) "), S.X, S.Y, Yaw + a, j); } };
		P->Ghost.Add(EKeys::W); for (float x = -Hl + 60; x < Hl - 50; x += 50) { Try(FVector2D(x, Hw - 120), 90); Try(FVector2D(x, 120 - Hw), -90); } for (float y = -Hw + 60; y < Hw - 50; y += 50) { Try(FVector2D(Hl - 120, y), 0); Try(FVector2D(120 - Hl, y), 180); }
		Go(FVector2D(130 - Hl, 0), 180, false, 25); const bool bGuard = P->L.X > 100 - Hl; Go(FVector2D(40 - Hl, 0), 180, false, 15); const bool bPad = bGuard && Ship::OnPad(FVector2D(P->L)) && P->L.Z > D; P->Ghost.Remove(EKeys::W);
		P->L = FVector(0, Hw - 200, D); P->Where = ECityWhere::Aboard; P->Look(F.Yaw + 60, -8);
		Note(FString::Printf(TEXT("FENCE %s %s | %d tries, over the side %d, through the floor %d, inside a tub %d %s"), Tries > 300 && !Out && !Low && !In ? TEXT("ok  ") : TEXT("FAIL"), N, Tries, Out, Low, In, *Bad)); Note(FString::Printf(TEXT("FENCE %s %s ways off | pad %d"), bPad ? TEXT("ok  ") : TEXT("FAIL"), N, bPad));
	};
	if (On(4)) Round1(TEXT("first hull")); if (On(5)) Snap(TEXT("f_gap")); if (On(6)) { C->Reward(ECityOrder::FullCircle); C->Reward(ECityOrder::Business); C->Reward(ECityOrder::Corner); } if (On(8)) Round1(TEXT("with tubs")); if (On(10)) C->Splice(); if (On(13)) Round1(TEXT("long hull")); if (On(14)) Snap(TEXT("f_gap2"));
	if (At > 14.5f && At < 18) { bCam = true; CineAt = F.Out(FVector(700, 1700, D + 420)); CineLook = (F.Out(FVector(0, 900, D)) - CineAt).Rotation(); CineFov = 65; } if (On(16)) Snap(TEXT("f_side")); if (On(18)) bCam = false;
	// All three ladders on the long hull, there and back, and folded away afterwards.
	for (int32 k = 0; k < 3; ++k) { const float T0 = 20 + 7 * k; auto& A = C->Ladders[k]; if (On(T0)) { P->Where = ECityWhere::Aboard; P->L = A.Top(D); P->Look(F.Yaw + float(FMath::RadiansToDegrees(FMath::Atan2(A.Dir.Y, A.Dir.X))), -30); } for (float a : {.4f, 3.6f}) { if (On(T0 + a)) Key(EKeys::E, true); if (On(T0 + a + .2f)) Key(EKeys::E, false); } if (On(T0 + 1.6f)) Snap(FString::Printf(TEXT("f_ladder%d"), k)); static bool bDown = false; if (On(T0 + 3.4f)) bDown = P->Where == ECityWhere::Ground; if (On(T0 + 6.6f)) Note(FString::Printf(TEXT("FENCE %s ladder %d | down %d up %d at %.0f %.0f %.0f folded %.2f"), bDown && P->Where == ECityWhere::Aboard && P->L.Z > 415 && A.T == 0 ? TEXT("ok  ") : TEXT("FAIL"), k, bDown, P->Where == ECityWhere::Aboard, P->L.X, P->L.Y, P->L.Z, A.T)); }
	if (On(42)) { bCam = true; C->Ladders[2].Hold = 4; } if (At > 42 && At < 49) { CineAt = F.Out(FVector(-420, 1560, 260)); CineLook = (F.Out(FVector(60, 1000, 290)) - CineAt).Rotation(); CineFov = 60; } if (On(44.5f)) Snap(TEXT("f_out")); if (On(48.5f)) Snap(TEXT("f_folded")); if (On(49)) bCam = false;
	// With nobody shooting, the sides of the long hull can still be climbed.
	static int32 Up = 0; if (On(50)) { Up = 0; for (int32 i = 0; i < 24; ++i) Mobs->Spawn(FVector2D(F.Out(FVector(-1500 + 125 * i, (i & 1 ? 1 : -1) * 1400., 0))), false); } if (At > 50) Up = FMath::Max(Up, Mobs->Aboard()); if (On(80)) Note(FString::Printf(TEXT("FENCE %s zombies climb the sides | most aboard %d"), Up >= 6 ? TEXT("ok  ") : TEXT("FAIL"), Up));
	// Landing on something keeps you on it.
	if (On(18.5f)) { int32 Sunk = 0, Tops = 0; for (auto& T : C->Things) if (!T.Is(ECityThing::Pad)) { const float Hi = kCityThings[int(T.Kind)].High; ++Tops; P->Where = ECityWhere::Aboard; P->L = FVector(T.P, D + Hi + 30); P->bAir = true; P->VZ = 0; for (int32 i = 0; i < 60; ++i) P->Walk(1.f / 60); Sunk += P->L.Z < D + Hi - 5; } P->L = FVector(0, Ship::HalfW - 200, D); Note(FString::Printf(TEXT("FENCE %s tops hold | %d tried %d sunk"), Tops && !Sunk ? TEXT("ok  ") : TEXT("FAIL"), Tops, Sunk)); }
}
void AWCCityMode::Lanes(float Real)
{
	// The edge lane belongs to whoever owns the deck: take up a metre, take up the lot, lay it somewhere else, and the guns follow it.
	static float At = 0; static int32 N0 = 0, S0 = 0; static double B0 = 0; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; auto& Ln = C->Line; const float D = C->Body().DeckZ; const FCityFrame& F = C->Frame(); auto Edges = [&] { int32 n = 0; for (auto& Q : Ln.C) n += Q.K == FLineCell::Edge; return n; }; int32& Sp = C->Spare[int(ECityThing::Edge)];
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("LANE %s %s | edge %d spare %d belts %d big %d prompt '%s'"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, Edges(), Sp, Ln.Belts(), Ship::bBig, *P->Prompt)); Snap(FString(TEXT("e_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); }; auto Tap = [&](const FKey& K, float a) { if (On(a)) Key(K, true); if (On(a + .2f)) Key(K, false); };
	auto See = [&](float X, float Y, float Z) { const FRotator R = (F.Out(FVector(X, Y, Z)) - P->Camera->GetComponentLocation()).Rotation(); P->Look(float(R.Yaw), float(R.Pitch)); }; auto Pick = [&](ECityThing K) { P->ListKit(); for (int32 i = 0; i < P->Kit.Num(); ++i) if (P->Kit[i].Kind == K) P->Slot = i; };
	static bool bBig0 = false; if (On(3)) Ln.SetEdge(2); if (On(4)) bBig0 = Ship::bBig; const float Ry = Ship::RingY; if (On(4)) { P->L = FVector(0, Ry - 170, D); N0 = Edges(); S0 = Sp; } Tap(EKeys::B, 4.3f); if (On(5)) Pick(ECityThing::Belt); if (At > 4.5f && At < 8) See(50, Ry, D + 44); if (On(5.8f)) Snap(TEXT("e_before")); Tap(EKeys::X, 6); if (On(7)) Is(TEXT("X takes up one metre"), Edges() == N0 - 1 && Sp == S0 + 1);
	if (At > 8 && At < 10) See(250, Ry, D + 44); if (On(8.6f)) Key(EKeys::LeftShift, true); Tap(EKeys::X, 8.8f); if (On(9.2f)) Key(EKeys::LeftShift, false); if (On(9.8f)) Is(TEXT("shift X takes up the whole lane"), Edges() == 0 && Sp == S0 + N0);
	// A gun on the rail, a lane of its own three metres long with a bend to the left in it, and a plain belt to fill it.
	if (On(10)) { const Round R = Round(C->Caliber); FString Why; const float X = Ship::DepotX - 300; const int32 g = C->CanPut(ECityThing::Gun, FVector2D(X, Ship::HalfW - 65), 90, -1, &Why) ? C->Put(ECityThing::Gun, FVector2D(X, Ship::HalfW - 65), 90, R) : -1; if (g < 0) Note(Why); else { C->Things[g].N = 0; C->Things[g].Mag = 0; } C->Spare[int(ECityThing::Belt)] = 40; for (double& t : C->Tray) t = 0; C->Tray[int(R)] = 1500; const auto Q = Ln.Path(FCityLine::Outlet(0), FCityLine::At(FVector2D(50 + Ship::Sx, Ry - 100)), false); if (Ln.Can(Q, &Why)) Ln.Lay(Q, 1); else Note(Why); }
	if (On(10.5f)) { P->L = FVector(Ship::DepotX - 100, Ry - 190, D); Pick(ECityThing::Edge); } if (At > 10.6f && At < 12) See(50 + Ship::Sx, Ry, D); if (On(11.6f)) Key(EKeys::LeftMouseButton, true); if (On(11.6f)) P->GhostTap.Add(EKeys::LeftMouseButton); if (At > 11.6f && At < 13.4f) P->Ghost.Add(EKeys::LeftMouseButton); if (At > 12 && At < 13.6f) See(Ship::DepotX - 330, Ry, D); if (On(13)) Is(TEXT("drag edge belt"), P->DragFrom >= 0 && P->bPutOk); if (On(13.4f)) { P->Ghost.Remove(EKeys::LeftMouseButton); Key(EKeys::LeftMouseButton, false); } if (On(14.5f)) Is(TEXT("edge belt laid by hand"), Edges() >= 4);
	if (On(15)) { FString Why; const int32 a = FCityLine::At(FVector2D(Ship::DepotX - 330, Ry)); int32 e = -1; for (int32 i = 0; i < FCityLine::Cells; ++i) if (Ln.C[i].K == FLineCell::Edge && !Ln.Is(FCityLine::Next(i, Ln.C[i].Out))) e = i; N0 = Edges(); const auto Q = Ln.Path(e, FCityLine::At(FCityLine::Mid(e) + FVector2D(0, 100)), true); const bool b = e >= 0 && Ln.Can(Q, &Why, true); if (b) Ln.Lay(Q, 1, true); else Note(Why); const auto Q2 = b ? Ln.Path(Q.Last(), FCityLine::At(FCityLine::Mid(Q.Last()) - FVector2D(200, 0)), false) : Q; if (b && Ln.Can(Q2, &Why, true)) Ln.Lay(Q2, 2, true); (void)a; }
	if (On(15.5f)) { Is(TEXT("bends both ways"), Edges() == N0 + 3); P->SetBuild(false); } if (At > 15.6f && At < 26) { bCam = true; CineAt = F.Out(FVector(Ship::DepotX - 900, Ry - 750, D + 620)); CineLook = (F.Out(FVector(Ship::DepotX - 250, Ry + 60, D)) - CineAt).Rotation(); CineFov = 62; }
	if (On(38)) { bool bFed = false; for (auto& T : C->Things) if (T.Is(ECityThing::Gun) && Ln.EdgeNear(T.P) >= 0) bFed |= T.Mag + T.N > 40; Is(TEXT("gun feeds from the moved lane"), bFed); bCam = false; }
	// Growing the ship keeps a home-made lane as it was, on its own side of the cut.
	if (On(39)) { N0 = Edges(); C->Splice(); } if (On(41)) { int32 Loose = 0; for (int32 i = 0; i < FCityLine::Cells; ++i) if (Ln.C[i].K == FLineCell::Edge && !Ln.Is(FCityLine::Next(i, Ln.C[i].Out))) ++Loose; Is(TEXT("home made lane survives the splice"), Ship::bBig && Edges() >= N0 && Loose == 1); } if (On(41.5f)) { const int32 s = Sp; int32 i = 0; for (; i < FCityLine::Cells && Ln.C[i].K != FLineCell::Edge; ++i) {} N0 = Edges(); const int32 n = Ln.TakeRun(i); Is(TEXT("nothing is lost taking it up"), n == N0 && Sp == s + n && Edges() == 0); }
}
void AWCCityMode::Skipped(float Real)
{
	// The skip-ahead start, played the way a person would: lever, wait, open the box, wait.
	static float At = 0; static int32 K = 0; static float T0 = 0; At += Real; auto* P = Player(); if (!P) return; AWCCity* C = City; auto& O = C->Orders; if (P->HP < 60) P->HP = 100;
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("SPLICE %s %s | at %.0f s, goal '%s' big %d things %d"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, At, *Goal, Ship::bBig, C->Things.Num())); Snap(FString(TEXT("j_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); ++K; T0 = At; };
	static int32 Seven = 0; if (!Seven) { FParse::Value(FCommandLine::Get(), TEXT("wcfrom="), Seven); } static double In0 = 0; static FVector2D P0; auto All = [&] { return C->InTray() + C->Sorted; };
	if (Seven >= 7 && K == 0 && At > 6) { FString Why; Is(TEXT("starts on the big ship"), Ship::bBig && O.At == int32(Seven >= 8 ? ECityOrder::Lanes : ECityOrder::Mouth) && O.Full() && O.Pull(&Why)); }
	if (K == 0 && At > 6) { FString Why; const bool b = O.At == int32(ECityOrder::ShipB) && O.Full() && C->bCorner && C->bRear && C->Line.EdgeKind == 2; Is(TEXT("starts with everything earned"), b && O.Pull(&Why)); }
	if (K == 1 && (O.Flight == FCityOrders::Landed || At > T0 + 120)) Is(TEXT("the works answers"), O.Flight == FCityOrders::Landed); if (K == 2 && At > T0 + 3) { P->L = FVector(Ship::PadX + 160, 0, C->Body().DeckZ + 8); const FRotator R = (C->Frame().Out(FVector(Ship::PadX + 40, 0, C->Body().DeckZ + 50)) - P->Camera->GetComponentLocation()).Rotation(); P->Look(float(R.Yaw), float(R.Pitch)); }
	if (K == 2 && At > T0 + 5) { if (P->Prompt.Contains(TEXT("Open the delivery"))) { Key(EKeys::E, true); ++K; T0 = At; } else if (At > T0 + 12) Is(TEXT("open the box"), false); } if (K == 3 && At > T0 + 1) { Key(EKeys::E, false); Is(TEXT("open the box"), Seven >= 8 ? C->Line.bTwin : Seven >= 7 ? C->bMouth : C->WorksT >= 0); } if (Seven >= 7)
	{
		auto Cam = [&](const FVector& E, const FVector& L, float Fov) { bCam = true; CineAt = C->Frame().Out(E); CineLook = (C->Frame().Out(L) - CineAt).Rotation(); CineFov = Fov; };
		if (K == 4 && At > T0 + 1) { C->Drive.F.P = FVector2D(4200, 0); C->AddStake({FVector2D(9000, 0), 0}); C->bGo = true; for (double& t : C->Tray) t = 0; In0 = All(); P0 = C->Frame().P; ++K; T0 = At; } if (K == 5) Cam(FVector(3700, 1500, 620), FVector(1700, 0, 200), 66);
		if (K == 5 && At > T0 + 14) { int32 Left = 0; const FVector2D N = C->Frame().P; for (float y = -640; y <= 640; y += 80) if (Field->HeightAt(N.X, N.Y + y) > 6) ++Left; Note(FString::Printf(TEXT("mouth: went %.0f, took %.0f rounds, %d strips left under the hull, tray %.0f of %.0f"), N.X - P0.X, All() - In0, Left, C->InTray(), C->TrayMax())); Is(TEXT("three scoops eat the whole width"), N.X > P0.X + 1200 && All() > In0 + 1500 && Left == 0); }
		if (K == 6 || K == 7) for (double& t : C->Tray) t *= .5; if (K == 6) Cam(FVector(1150, 420, 900), FVector(820, 0, 480), 70); if (K == 6 && At > T0 + 3) Is(TEXT("middle belt runs"), C->Intake > 20); if (K == 7) Cam(FVector(-2600, 2700, 900), FVector(400, 900, 60), 66); if (K == 7 && At > T0 + 3) { Is(TEXT("ploughs push it wide"), Field->HeightAt(C->Frame().P.X, C->Frame().P.Y + 1060) < 60); bCam = false; }
	}
	else if (K == 4 && At > T0 + 48) { Is(TEXT("hull 02"), Ship::bBig && C->WorksT < 0 && P->L.Z > 410); }
}
void AWCCityMode::Spliced(float Real)
{
	// A ship with belts across the cut, a gun on the rail and a crowd coming; then the works, then does everything still work.
	static float At = 0; static int32 Things0 = 0, Belts0 = 0, Rg = 0, Most = 0; static double Moved0 = 0, Turned = 0; static float Yaw0 = 0; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; const FCityFrame& F = C->Frame(); const float D = C->Body().DeckZ; const Round Cal = Round(C->Caliber); if (P->HP < 60) P->HP = 100;
	auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { Note(FString::Printf(TEXT("SPLICE %s %s | things %d belts %d edge %.0f aboard %d alive %d L %.0f %.0f %.0f yaw %.0f %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, C->Things.Num(), C->Line.Belts(), C->Line.Moved, Mobs->Aboard(), Mobs->Alive(), P->L.X, P->L.Y, P->L.Z, F.Yaw, *More)); Snap(FString(TEXT("s_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); };
	auto Cam = [&](const FVector& E, const FVector& L, float Fov) { bCam = true; CineAt = F.Out(E); CineLook = (F.Out(L) - CineAt).Rotation(); CineFov = Fov; };
	auto Go = [&](const FVector2D* R, int32 n) { if (Rg >= n) return true; const FVector2D V = R[Rg] - FVector2D(P->L); P->Ghost.Reset(); if (V.Size() < 60) { ++Rg; return Rg >= n; } P->Look(F.Yaw + float(FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X))), -4); P->Ghost.Add(EKeys::W); return false; };
	if (On(3))
	{
		for (auto O : {ECityOrder::FirstLine, ECityOrder::FullCircle, ECityOrder::Business, ECityOrder::Corner}) C->Reward(O); C->Spare[int(ECityThing::Belt)] = 60; for (int32 r = 0; r < 3; ++r) C->Tray[r] = 900; C->Known[int(Round::R762)] = true; C->Bins[int(Round::R762)] = 600;
		auto Lay = [&](const FVector2D& A, const FVector2D& B, bool bY) { FString Why; const auto Q = C->Line.Path(FCityLine::At(A), FCityLine::At(B), bY); if (C->Line.Can(Q, &Why)) C->Line.Lay(Q, 0); else Note(TEXT("could not lay: ") + Why); };
		Lay(FCityLine::Mid(FCityLine::Outlet(0)), FVector2D(-550, 400), false); Lay(FCityLine::Mid(FCityLine::Outlet(1)), FVector2D(-550, -100), false); auto PutIt = [&](ECityThing K, double X, double Y, float Yw, Round R = Round::Count) { FString Why; if (C->CanPut(K, FVector2D(X, Y), Yw, -1, &Why)) C->Put(K, FVector2D(X, Y), Yw, R); else Note(TEXT("could not put: ") + Why); };
		PutIt(ECityThing::Gun, -600, 735, 90, Cal); PutIt(ECityThing::Gun, 400, 735, 90, Cal); PutIt(ECityThing::Gun, 400, -735, -90, Cal); PutIt(ECityThing::Panel, 0, 770, 90); PutIt(ECityThing::Heavy, 1159, 759, 45); P->L = FVector(-200, 620, D);
	}
	if (On(12)) { Things0 = C->Things.Num(); Belts0 = C->Line.Belts(); Is(TEXT("set up"), Belts0 > 10 && C->Line.EdgeKind == 2); C->bCrossed = true; for (int32 i = 0; i < int32(ECityOrder::ShipA); ++i) C->Orders.Done[i] = true; } if (On(12.5f)) Is(TEXT("order opens"), C->Orders.Open(int32(ECityOrder::ShipA)) && !C->Orders.Open(int32(ECityOrder::ShipB)) && C->RoomToGrow());
	if (On(13)) { auto& O = C->Orders; O.Done[int32(ECityOrder::ShipA)] = true; O.Sent = ECityOrder::ShipB; O.Flight = FCityOrders::Landed; Is(TEXT("box starts the works"), O.OpenBox() && C->WorksT >= 0); } if (At > 13 && At < 43.2f) Cam(FVector(2600, 3300, 1900), FVector(-300, 0, 500), 66); if (On(36)) Snap(TEXT("s_the_cut")); if (On(41)) Snap(TEXT("s_mind_the_gap")); if (At >= 43.2f && At < 58) Cam(FVector(3300, 3900, 2100), FVector(-100, 0, 300), 66); if (On(47.5f)) Snap(TEXT("s_empty_hooks"));
	if (On(58)) { FString Bad; for (int32 i = 0; i < C->Things.Num(); ++i) { auto& T = C->Things[i]; FString Why; if (!T.Is(ECityThing::Pad) && !T.Is(ECityThing::Depot) && !C->CanPut(T.Kind, T.P, T.Yaw, i, &Why)) Bad += FString::Printf(TEXT("[%s at %.0f %.0f: %s] "), kCityThings[int(T.Kind)].Name, T.P.X, T.P.Y, *Why); } Is(TEXT("nothing lost and nothing overlaps"), Ship::bBig && C->WorksT < 0 && C->Things.Num() == Things0 && Bad.IsEmpty(), Bad); }
	if (On(58.5f)) { int32 E = 0; for (auto& Q : C->Line.C) E += Q.K == FLineCell::Edge; Is(TEXT("belts bridged"), C->Line.Belts() == Belts0 + 12 + 2 + 12 && Belts0 > 14 && E == 86, FString::Printf(TEXT("belts were %d, ring %d"), Belts0, E)); Moved0 = C->Line.Moved; for (int32 r = 0; r < 3; ++r) C->Tray[r] = 900; } if (At > 58 && At < 62) Cam(FVector(-900, 200, 1500), FVector(100, 380, 420), 70); if (On(61)) Snap(TEXT("s_new_deck")); if (On(62)) bCam = false;
	static const FVector2D Ring[] = {{-1560, 800}, {-1560, 300}, {-1530, 120}, {-1530, -120}, {-1650, -125}, {-1640, -500}, {-1560, -820}, {0, -820}, {1600, -820}, {1600, 820}}; if (On(62)) P->L = FVector(-700, 820, D); if (At > 62 && Rg < 10) { if (Go(Ring, 10)) { P->Ghost.Reset(); Is(TEXT("all the way round"), P->L.Z > 415); } } if (On(100) && Rg < 10) { P->Ghost.Reset(); Is(TEXT("all the way round"), false, FString::Printf(TEXT("stuck at %d"), Rg)); Rg = 10; }
	Most = FMath::Max(Most, Mobs->Aboard()); if (On(101)) { Is(TEXT("belts still deliver"), C->Line.Moved > Moved0 || C->Line.OnEdge(Cal) > 0, FString::Printf(TEXT("on edge %d"), C->Line.OnEdge(Cal))); }
	if (On(102)) { P->L = FVector(Ship::HatchX, 60, D); P->Look(F.Yaw - 90, -45); } if (On(103)) Key(EKeys::E, true); if (On(103.2f)) Key(EKeys::E, false); if (On(105)) Is(TEXT("cart is in the garage"), P->Where == ECityWhere::Cart && P->bDocked); if (On(105.2f)) Key(EKeys::W, true); if (On(111)) { Key(EKeys::W, false); const FVector q = F.In(P->CartP); Is(TEXT("cart rolls out"), !P->bDocked && q.X < -1900, FString::Printf(TEXT("cart %.0f %.0f %.0f"), q.X, q.Y, q.Z)); }
	if (On(111.5f)) { P->Home(false); P->L = C->Ladders[1].Top(D); P->Look(F.Yaw - 90, -20); } if (On(112)) Key(EKeys::E, true); if (On(112.3f)) Key(EKeys::E, false); if (On(114.6f)) { Is(TEXT("down the side ladder"), P->Where == ECityWhere::Ground && F.In(P->P).Y < -1000); P->Home(false); }
	if (On(116)) { C->Drive.F.P = FVector2D(8600, 0); C->Drive.F.Yaw = 0; C->Fuel = C->FuelMax; Yaw0 = 0; Turned = 0; P->TakeWheel(true); Key(EKeys::D, true); } if (At > 116 && At < 172) { Turned += FRotator::NormalizeAxis(F.Yaw - Yaw0); Yaw0 = F.Yaw; P->HelmBack = 4200; P->Look(F.Yaw, -24); } if (On(140)) { Snap(TEXT("s_turning")); } if (On(171.5f)) { C->Wheel = 0; Is(TEXT("turns round in the street"), Turned > 340 && C->Hold != ECityHold::Corner, FString::Printf(TEXT("turned %.0f hold %d"), Turned, int32(C->Hold))); }
	if (On(172)) { Key(EKeys::D, false); P->TakeWheel(false); C->bHand = false; C->Wheel = C->Swing = 0; C->Drive.F.Yaw = 0; C->AddStake({FVector2D(11800, 0), 0}); C->bGo = true; Moved0 = F.P.X; } if (At > 172 && At < 190) Cam(FVector(3900, 2300, 500), FVector(700, 0, 250), 64); if (On(178)) Snap(TEXT("s_under_way")); if (On(190)) { bCam = false; Is(TEXT("drives"), F.P.X > Moved0 + 600, FString::Printf(TEXT("went %.0f hold %d"), F.P.X - Moved0, int32(C->Hold))); }
}
void AWCCityMode::Corners(float Real)
{
	// Corner office and the marked rounds.
	static float At = 0; static int32 K0 = 0; static double B0 = 0; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return; AWCCity* C = City; const FCityFrame& F = C->Frame(); const float D = C->Body().DeckZ; auto Tap = [&](const FKey& K1, float a) { if (On(a)) Key(K1, true); if (On(a + .2f)) Key(K1, false); };
	auto Is = [&](const TCHAR* N, bool bOk) { int32 k = 0; for (auto& q : C->Downs) k += q.Kills; Note(FString::Printf(TEXT("CORNER %s %s | heavies %d under kills %d 7.62 %.0f marks %d bearings %d prompt '%s' goal '%s'"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, C->Spare[int(ECityThing::Heavy)], k, C->Bins[int(Round::R762)], C->Marks, C->Bearings.Num(), *P->Prompt, *Goal)); Snap(FString(TEXT("c_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); };
	auto See = [&](float X, float Y, float Z) { const FRotator R = (F.Out(FVector(X, Y, Z)) - P->Camera->GetComponentLocation()).Rotation(); P->Look(float(R.Yaw), float(R.Pitch)); };
	if (On(3)) { P->L = FVector(1000, 600, D); C->Known[int(Round::R762)] = true; C->Bins[int(Round::R762)] = 600; C->Reward(ECityOrder::FullCircle); C->Reward(ECityOrder::Corner); } Tap(EKeys::B, 4); if (On(4.6f)) { P->ListKit(); for (int32 i = 0; i < P->Kit.Num(); ++i) if (P->Kit[i].Kind == ECityThing::Heavy) P->Slot = i; } if (At > 4.6f && At < 7) See(1130, 740, D + 5); if (On(6)) Press(true); if (On(6.2f)) Press(false); Tap(EKeys::B, 6.8f);
	if (On(7.5f)) { const int32 h = C->HeavyThing(); Is(TEXT("old gun stands in the tub"), h >= 0 && C->Lift(C->Things[h]) > 100); if (h >= 0) C->Things[h].Mag = 120; P->L = FVector(1040, 640, D); } if (At > 7.5f && At < 9) See(1159, 759, D + 200); Tap(EKeys::E, 8.4f); if (On(9.4f)) Is(TEXT("manned"), P->Where == ECityWhere::Gun); if (On(9.5f)) P->Look(F.Yaw + 45, -5); if (On(9.6f)) { K0 = C->HeavyThing() >= 0 ? C->Things[C->HeavyThing()].Mag : 0; Press(true); } if (On(10.6f)) Press(false); if (On(11)) Is(TEXT("it fires from up there"), C->HeavyThing() >= 0 && C->Things[C->HeavyThing()].Mag < K0 - 3); Tap(EKeys::E, 11.3f);
	if (On(12)) { for (int32 i = 0; i < 26; ++i) { const float S = i & 1 ? 1 : -1; Mobs->Spawn(FVector2D(F.Out(FVector(-900 + 70 * i, S * (980 + 30 * (i % 5)), 0))), false); } B0 = C->Bins[int(Round::R762)]; for (auto& q : C->Downs) B0 += q.Mag; bCam = true; } if (At > 12 && At < 26) { CineAt = F.Out(FVector(1250, 1500, 330)); CineLook = (F.Out(FVector(700, 850, 210)) - CineAt).Rotation(); CineFov = 62; } if (On(14)) Snap(TEXT("c_under_fire")); if (On(26)) { bCam = false; int32 k = 0; double Left = C->Bins[int(Round::R762)]; for (auto& q : C->Downs) { k += q.Kills; Left += q.Mag; } Is(TEXT("guns under the rim clear the walls"), k >= 8 && Left < B0); }
	if (On(27)) { C->Sorted = C->NextMark + 1; P->L = FVector(-330, -395, D); } if (At > 27.5f && At < 30) See(-230, -395, D + 70); if (On(28.6f)) Is(TEXT("a warm round turns up"), C->Marks == 1 && P->Prompt.Contains(TEXT("marked round"))); Tap(EKeys::E, 29); if (On(30)) Is(TEXT("first bearing"), C->Bearings.Num() == 1 && !C->bCrossed); if (On(30.4f)) { C->Marks = 1; C->Drive.F.P = FVector2D(9000, 0); } if (At > 30.4f && At < 32) See(-230, -395, D + 70); Tap(EKeys::E, 31); if (On(32)) Is(TEXT("the lines cross"), C->bCrossed); Tap(EKeys::Q, 33); if (On(34)) P->PlanAt = FVector2D(15000, -2000); if (On(35.5f)) Is(TEXT("bearings on the map"), P->bPlan); Tap(EKeys::Q, 36);
}
void AWCCityMode::Clicks(float Real)
{
	static const bool bTwins = FParse::Param(FCommandLine::Get(), TEXT("wctwin")); if (bTwins) { Twins(Real); return; }
	static const bool bFence = FParse::Param(FCommandLine::Get(), TEXT("wcfence")); if (bFence) { Fences(Real); return; }
	static const bool bLanes = FParse::Param(FCommandLine::Get(), TEXT("wclane")); if (bLanes) { Lanes(Real); return; }
	static const bool bSkip = FParse::Param(FCommandLine::Get(), TEXT("wcskip")); if (bSkip) { Skipped(Real); return; }
	static const bool bSpl = FParse::Param(FCommandLine::Get(), TEXT("wcsplice")); if (bSpl) { Spliced(Real); return; }
	static const bool bCorners = FParse::Param(FCommandLine::Get(), TEXT("wccorner")); if (bCorners) { Corners(Real); return; }
	static const bool bFreight = FParse::Param(FCommandLine::Get(), TEXT("wcorder")); if (bFreight) { Freight(Real); return; }
	static const bool bLine = FParse::Param(FCommandLine::Get(), TEXT("wcbelt")); if (bLine) { Belts(Real); return; }
	static const bool bLegs = FParse::Param(FCommandLine::Get(), TEXT("wcship")); if (bLegs) { Legs(Real); return; }
	static const bool bWheel = FParse::Param(FCommandLine::Get(), TEXT("wcwheel")); if (bWheel) { Wheel(Real); return; } static const bool b = FParse::Param(FCommandLine::Get(), TEXT("wcclick")); if (!b) return; static float At = 0; static double Money0 = 0; static FVector L0; const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (!P) return;
	auto Is = [&](const TCHAR* N, bool bOk) { Note(FString::Printf(TEXT("INPUT %s %s (page %d)"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, int32(Page))); Snap(FString(TEXT("k_")) + FString(N).Replace(TEXT(" "), TEXT("_"))); };
	if (On(5)) MenuClick(TEXT("Start")); if (On(6)) Is(TEXT("start button"), Page == ECityPage::Pick); if (On(7)) MenuClick(TEXT("9mm")); if (On(8)) Is(TEXT("ammo card"), Page == ECityPage::None && City->SpareGun[1] == 2);
	if (On(9)) { L0 = P->L; Key(EKeys::W, true); } if (On(10)) { Key(EKeys::W, false); Is(TEXT("walk"), FVector::Dist2D(L0, P->L) > 80); }
	if (On(10.3f)) ClickAt(.5f, .5f); if (On(11)) { City->Money = 900; Key(EKeys::Tab, true); } if (On(11.2f)) Key(EKeys::Tab, false); if (On(12)) { Is(TEXT("shop opens"), P->bShop); Money0 = City->Money; MenuClick(TEXT("Sorter")); } if (On(13)) Is(TEXT("shop buys"), City->Money < Money0 - 100); if (On(13.5f)) Key(EKeys::Tab, true); if (On(13.7f)) Key(EKeys::Tab, false); if (On(14.5f)) Is(TEXT("shop closes"), !P->bShop);
	if (On(15)) Key(EKeys::B, true); if (On(15.2f)) Key(EKeys::B, false); if (On(16)) Is(TEXT("build opens"), P->bBuild); if (On(16.3f)) P->Look(City->Frame().Yaw + 175, -22); if (On(17)) Money0 = City->Things.Num(); if (On(17.1f)) ClickAt(.5f, .5f); if (On(18)) Is(TEXT("build places"), City->Things.Num() > Money0); if (On(18.3f)) Key(EKeys::B, true); if (On(18.5f)) Key(EKeys::B, false);
	if (On(19.5f)) Key(EKeys::Q, true); if (On(19.7f)) Key(EKeys::Q, false); if (On(21)) ClickAt(.5f, .5f); if (On(22)) Is(TEXT("beacon placed"), P->bPlan && City->Route.Num() > 0); if (On(22.3f)) Key(EKeys::Q, true); if (On(22.5f)) Key(EKeys::Q, false); if (On(23)) Key(EKeys::F, true); if (On(23.2f)) Key(EKeys::F, false); if (On(26)) Is(TEXT("city rolls"), City->Moving());
	if (On(27)) Key(EKeys::Escape, true); if (On(27.2f)) Key(EKeys::Escape, false); if (On(28)) Is(TEXT("pause"), Page == ECityPage::Pause); if (On(29)) MenuClick(TEXT("Resume")); if (On(30)) Is(TEXT("resume button"), Page == ECityPage::None); if (On(31)) { Money0 = City->Frame().P.X; Key(EKeys::V, true); } if (On(35)) { Is(TEXT("reverse"), City->Frame().P.X < Money0 - 100 && City->Hold == ECityHold::Reverse); Key(EKeys::V, false); } if (On(37)) Is(TEXT("stops when let go"), City->Drive.V == 0);
	// Nose against a building, then ask for the impossible.
	if (On(38)) { City->Drive.F.P = FVector2D(1885, 2800); City->Drive.F.Yaw = 0; City->Route.Reset(); City->Drive.Leg = 0; City->AddStake({FVector2D(6000, 2800), 0}); City->bGo = true; } if (On(41)) { Is(TEXT("corner blocks it"), City->Hold == ECityHold::Corner || !City->bGo); Money0 = City->Frame().P.X; Key(EKeys::V, true); } if (On(56)) { Key(EKeys::V, false); Is(TEXT("backs out of a corner"), City->Frame().P.X < Money0 - 200); City->AddStake({FVector2D(4500, 0), 0}); City->bGo = true; } if (On(75)) { P->bDocked = false; P->CartP = City->Frame().Out(FVector(-3300, 0, 60)); } if (On(77)) Note(FString::Printf(TEXT("INPUT lane %.0f moving, cart just out"), City->LaneHigh())); if (On(83)) { Is(TEXT("garage lane clear while moving"), City->Moving() && City->LaneHigh() < 60); Note(FString::Printf(TEXT("INPUT lane %.0f"), City->LaneHigh())); } if (On(74)) { Is(TEXT("drives on afterwards"), City->Moving() && City->Hold == ECityHold::None); Note(FString::Printf(TEXT("INPUT at %.0f %.0f yaw %.0f"), City->Frame().P.X, City->Frame().P.Y, City->Frame().Yaw)); }
}
void AWCCityMode::Snap(const FString& N) { if (!bPics) return; FString Set = TEXT("city"); FParse::Value(FCommandLine::Get(), TEXT("wcset="), Set); FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Shots2") / Set / N + TEXT(".png"), true, false); }
void AWCCityMode::Shots(float Real)
{
	Clicks(Real);
	// -wcpages walks through the screens instead of playing.
	static const bool bPages = FParse::Param(FCommandLine::Get(), TEXT("wcpages")); static float At = 0; if (bPages) { const float W = At; At += Real; auto On = [&](float a) { return W < a && At >= a; }; auto* P = Player(); if (On(6)) Snap(TEXT("p1_title")); if (On(7)) OpenPage(ECityPage::Settings); if (On(8)) Snap(TEXT("p2_settings")); if (On(9)) OpenPage(ECityPage::Pick); if (On(11)) Snap(TEXT("p3_pick")); if (On(12)) { Pick(1); Resume(); City->Money = 900; City->Xp = 4000; City->Found = 7; } if (On(14)) P->SetShop(true); if (On(15)) Snap(TEXT("p4_shop")); if (On(16)) { P->SetShop(false); OpenPage(ECityPage::Pause); UGameplayStatics::SetGamePaused(this, false); } if (On(17)) Snap(TEXT("p5_pause")); if (On(18)) { Resume(); OpenPage(ECityPage::Report); } if (On(20)) Snap(TEXT("p6_report")); }
	PerfT += Real; PerfWorst = FMath::Max(PerfWorst, double(Real)); ++PerfN; if ((PerfIn -= Real) <= 0)
	{
		PerfIn = 10; double W = 0; const double Sp = City->Surplus(&W); int32 G = 0, Kl = 0; for (auto& T : City->Things) if (T.Is(ECityThing::Gun)) { ++G; Kl += T.Kills; }
		Note(FString::Printf(TEXT("PERF %.1f fps avg, worst %.1f ms, mem %.0f MB | t %.1f min x %.0f y %.0f v %.0f hold %d fuel %.0f tray %.0f sorted %.0f sold %.0f spare %.0f($%.0f) money %.0f xp %.0f heat %.0f alive %d aboard %d kills %d (guns %d by %d, crushed %d) dry %d house %.0f hp %.0f over %.0f"), PerfN / PerfT, PerfWorst * 1000, FPlatformMemory::GetStats().UsedPhysical / 1048576., Played / 60, City->Frame().P.X, City->Frame().P.Y, City->Drive.V, int32(City->Hold), City->Fuel, City->InTray(), City->Sorted, City->Sold, Sp, W, City->Money, City->Xp, City->Heat, Mobs->Alive(), Mobs->Aboard(), Kills, Kl, G, Mobs->Crushed, City->DryGuns(), City->HouseHP, Player() ? Player()->HP : 0, City->Overboard));
		PerfT = 0; PerfN = 0; PerfWorst = 0;
	}
	if (QuitAt > 0 && (QuitAt -= Real) <= 0) { QuitAt = 0; UE_LOG(LogWC, Display, TEXT("WC RUN COMPLETE")); FPlatformMisc::RequestExit(false); }
}

void AWCCityMode::Tour(float Dt)
{
	// Plays the whole demo with the player's own keys where it can: build, plan, roll, sort, fetch fuel, break the bank, reach the pump.
	auto* P = Player(); if (!P || !P->GetController()) return; TourT += Dt; if (StepWas != Step) { StepWas = Step; StepT = 0; } StepT += Dt; P->Ghost.Reset(); AWCCity* C = City; const FCityFrame& F = C->Frame(); auto Once = [&](float a) { return StepT >= a && StepT - Dt < a; };
	auto Next = [&](const TCHAR* W, bool bOk) { Snap(FString::Printf(TEXT("%02d"), Step)); Note(FString::Printf(TEXT("TOUR %02d %s %s (%.1f s) x %.0f y %.0f goal '%s' prompt '%s' lane %.0f"), Step, bOk ? TEXT("ok  ") : TEXT("FAIL"), W, StepT, F.P.X, F.P.Y, *Goal, *P->Prompt, City->LaneHigh())); ++Step; }; auto Tap = [&](const FKey& K) { P->GhostTap.Add(K); };
	auto Face = [&](const FVector& W) { const FRotator R = (W - P->Camera->GetComponentLocation()).Rotation(); P->Look(float(R.Yaw), float(R.Pitch)); }; auto Local = [&](float x, float y, float z) { return F.Out(FVector(x, y, z)); };
	auto GoTo = [&](const FVector2D& L, float Near) { const FVector2D D = L - FVector2D(P->L); if (D.Size() < Near) return true; P->Look(F.Yaw + float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))), 0); P->Ghost.Add(EKeys::W); return false; };
	auto PutThing = [&](ECityThing K, Round R, const FVector2D& L, float Yaw) { if (!P->bBuild) P->SetBuild(true); P->ListKit(); for (int32 i = 0; i < P->Kit.Num(); ++i) if (P->Kit[i].Kind == K && P->Kit[i].R == R) { P->Slot = i; FString Why; P->PutAt = L; P->Turn = Yaw; P->Held = -1; P->bPutOk = C->CanPut(K, L, Yaw, -1, &Why); const bool b = P->Place(); if (!b) UE_LOG(LogWC, Display, TEXT("TOUR could not place: %s"), *Why); return b; } return false; };
	auto Stake = [&](double X, double Y, float Yaw) { const FCityStake S{FVector2D(X, Y), Yaw}; FCityPreview V; C->Preview(&S, V); const bool b = V.Blocked < 0 && C->AddStake(S); UE_LOG(LogWC, Display, TEXT("TOUR beacon %.0f %.0f %s length %.0f rounds %.0f heavy %.0f dry %d"), X, Y, b ? TEXT("ok") : TEXT("BLOCKED"), V.Length, V.Rounds, V.Heavy, V.bDry); return b; };
	static const float Fast = Bot >= 2 ? 1.f : 0.f; const Round Cal = Round(C->Caliber); static int32 Leg = 0; static TArray<FVector> Path;
	// Anyone would pull the trigger if bitten.
	switch (Step)
	{
	case -1: if (TourT > 3) Step = 0; break;
	case 0: Face(Local(0, 0, 500)); if (StepT > 2) Next(TEXT("on deck"), P->Where == ECityWhere::Aboard && P->L.Z > 415); break;
	case 1: if (Once(.2f)) { P->Look(F.Yaw + 180, -14); P->SetBuild(true); } if (StepT > 1.5f) Next(TEXT("build view"), P->bBuild); break;
	case 2: { bool b = PutThing(ECityThing::Gun, Cal, {-600, 735}, 90); b &= PutThing(ECityThing::Gun, Cal, {-1135, -550}, 180); b &= PutThing(ECityThing::Hopper, Round::Count, {-500, -660}, 180); { FString Why; auto Run = [&](FVector2D A, FVector2D B, bool bY) { const TArray<int32> L = C->Line.Path(FCityLine::At(A), FCityLine::At(B), bY); if (!C->Line.Can(L, &Why)) { b = false; Note(FString::Printf(TEXT("TOUR belt refused: %s"), *Why)); } else C->Line.Lay(L, 0); }; C->Line.SetEdge(1); Run({50, 300}, {-650, 200}, false); C->Line.PutPicker(FCityLine::At(FVector2D(-350, 300)), Cal, -1); --C->Spare[int(ECityThing::Picker)]; Run({-350, 400}, {-350, 500}, false); } b &= PutThing(ECityThing::Panel, Round::Count, {-850, 772}, 90); b &= PutThing(ECityThing::Panel, Round::Count, {-850, -772}, 90); P->SetBuild(false); Next(TEXT("guns, hopper and armour placed"), b); break; }
	case 3: if (GoTo({-560, 560}, 70)) Face(Local(-560, 0, 460)); if (StepT > 26) { bool bFed = false; for (auto& T : C->Things) bFed |= T.Is(ECityThing::Gun) && T.N > 0; Next(TEXT("the line feeds the gun"), bFed); } break;
	case 4: if (Once(.2f)) P->SetPlan(true); if (Once(.4f)) { P->PlanAt = FVector2D(5200, -300); P->PlanYaw = 0; } if (StepT > 2.2f) { const bool b = P->bStakeOk; Tap(EKeys::LeftMouseButton); Next(TEXT("first beacon"), b); } break;
	case 5: if (Once(.3f)) { Stake(10500, 300, 0); Stake(14800, 0, 0); } if (StepT > 1.2f) { P->SetPlan(false); Next(TEXT("route laid"), C->Route.Num() == 3); } break;
	case 6: Tap(EKeys::F); Next(TEXT("rolling"), true); break;
	case 7: if (P->bPlan) P->SetPlan(false); if (GoTo({130, -440}, 60)) Face(Local(43, -40, 490)); if (StepT > 9) Next(TEXT("under way"), C->bGo && C->Drive.V > 100); break;
	case 8: if (GoTo({140, -290}, 40) || StepT > 6) { Face(Local(43, -150, 490)); P->Ghost.Add(EKeys::E); } if (StepT > 14) Next(TEXT("hand sorting"), C->bHandSort); break;
	case 9: if (Once(3)) Snap(TEXT("front")); bCam = true; CineAt = F.Out(FVector(3000, -2100, 420)); CineLook = FRotator(-1, F.Yaw + 145, 0); if (StepT > 6) Next(TEXT("seen from the street"), true); break;
	case 10: CineAt = F.Out(FVector(-3300, 1900, 900)); CineLook = FRotator(-12, F.Yaw - 32, 0); if (StepT > 6) Next(TEXT("seen from behind"), true); break;
	case 11: bCam = false; if (Once(.3f)) CineFov = 70; if (Leg < 0 || Leg > 4) Leg = 0; { static const FVector2D Walk[] = {{160, -420}, {-420, -540}, {-860, -540}, {-860, 120}, {-1030, 300}}; if (GoTo(Walk[Leg], 60)) { if (Leg < 4) ++Leg; else P->Look(F.Yaw + 180, -8); } } if (StepT > 12) Next(TEXT("watching the stern"), true); break;
	case 12: if (C->bGo && StepT < 60) break; Next(TEXT("reached the end of the street"), F.P.X > 14000); break;
	case 13: if (!P->bPlan && P->Where == ECityWhere::Aboard && GoTo({-1030, 90}, 90)) { P->Look(F.Yaw + 180, -40); if (StepT > 2) { P->Board(); Next(TEXT("in the cart"), P->Where == ECityWhere::Cart); Leg = 0; Path = {FVector(15800, 5200, 0), FVector(15800, 6900, 0)}; } } if (StepT > 15) { P->Board(); Note(FString::Printf(TEXT("TOUR was at %.0f %.0f %.0f where %d"), P->L.X, P->L.Y, P->L.Z, int32(P->Where))); Next(TEXT("in the cart, the hard way"), false); Leg = 0; Path = {FVector(15800, 5200, 0), FVector(15800, 6900, 0)}; } break;
	case 14: case 15:
	{
		// Driving: steer at the next point, brake near the drum, take it, come back to the ramp.
		if (P->bDocked) { P->Ghost.Add(EKeys::W); if (Step == 15 && P->Cargo.IsEmpty() && P->Dock <= 0) { P->Ghost.Reset(); Tap(EKeys::E); Next(TEXT("drum delivered"), C->Fuel > 5000); } else if (Step == 15) P->Ghost.Reset(); break; }
		const FVector To = Leg < Path.Num() ? Path[Leg] : F.Out(FVector(Leg == Path.Num() ? -3000 : -1640, 0, 0)); const FVector D = To - P->CartP; const float E = FRotator::NormalizeAxis(float(D.Rotation().Yaw) - P->CartYaw); if (E > 5) P->Ghost.Add(EKeys::D); if (E < -5) P->Ghost.Add(EKeys::A); const float Want = FMath::Abs(E) > 50 ? 260 : D.Size2D() < 900 ? 330 : 800; if (P->CartV < Want) P->Ghost.Add(EKeys::W); else if (P->CartV > Want + 120) P->Ghost.Add(EKeys::S);
		if (Once(4)) Snap(TEXT("cart")); if (Step == 14 && P->Near >= 0 && Land->Loot[P->Near].Kind == 0) { Tap(EKeys::E); if (P->Drums()) { Next(TEXT("drum aboard"), true); Path = {FVector(15800, 5200, 0), FVector(15900, 1900, 0), FVector(12600, 1600, 0)}; Leg = 0; break; } } if (Leg < Path.Num() + 1 && D.Size2D() < 420 && Leg + 1 < Path.Num() + (Step == 15 ? 2 : 0)) ++Leg; if (StepT > 70) { UE_LOG(LogWC, Display, TEXT("TOUR cart stuck at %s"), *P->CartP.ToCompactString()); P->Home(false); C->GiveFuel(AWCCity::FuelLeg); Step = 15; Next(TEXT("cart trip"), false); } break;
	}
	case 16: if (Once(.5f)) { PutThing(ECityThing::Panel, Round::Count, {1160, 450}, 0); PutThing(ECityThing::Panel, Round::Count, {1160, -450}, 0); P->SetBuild(false); Stake(20600, 0, 0); C->bGo = true; } if (C->Spare[int(ECityThing::Heavy)]) { const bool b = PutThing(ECityThing::Heavy, Round::Count, {1110, 0}, 0) || PutThing(ECityThing::Heavy, Round::Count, {1110, 250}, 0); P->SetBuild(false); Next(TEXT("found 7.62 and placed the old gun"), b); } if (StepT > 120) Next(TEXT("7.62 in the bank"), false); break;
	case 17: if (C->Hold == ECityHold::LastBite) { Next(TEXT("held at the last bite"), true); break; } if (StepT > 240) Next(TEXT("last bite"), C->bBiteOk); if (Once(6)) { bCam = true; } CineAt = F.Out(FVector(2700, -300, 900)); CineLook = FRotator(-13, F.Yaw + 168, 0); if (Once(9)) Snap(TEXT("bank")); if (Once(13)) bCam = false; break;
	case 18: bCam = false; if (const int32 h = C->HeavyThing(); h >= 0 && P->Where == ECityWhere::Aboard) { P->Where = ECityWhere::Gun; P->Look(F.Yaw, -4); } if (C->Hold == ECityHold::LastBite && FMath::Fmod(StepT, 1.5f) < Dt && StepT > 3) Tap(EKeys::F); if (const int32 h = C->HeavyThing(); h >= 0 && C->Things[h].Mag < 1 && FMath::Fmod(StepT, 1.f) < Dt) Tap(EKeys::R); if (StepT > 3) { const int32 t = Mobs->Find(P->Camera->GetComponentLocation(), 7000, 0, [&](const FVector& Q) { return C->ClearShot(P->Camera->GetComponentLocation(), Q, C->HeavyThing()); }); if (t >= 0) { Face(Mobs->Chest(t) - FVector(0, 0, 12)); P->Ghost.Add(EKeys::LeftMouseButton); } } if (Once(16)) Snap(TEXT("breach")); if (StepT > 45 && (!C->bInBank || StepT > 100)) Next(TEXT("through the bank, on the gun"), !C->bInBank); break;
	case 19: P->Where = ECityWhere::Aboard; if (Once(.5f)) { if (C->Route.Num() <= C->Drive.Leg) Stake(24000, -100, 0); else { Stake(24000, -100, 0); } C->bGo = true; } if (Once(5)) C->CallSkiff(); if (Once(15)) Snap(TEXT("courier")); if (C->Fuel < 800) C->GiveFuel(AWCCity::FuelLeg); if (C->Route.Num() <= C->Drive.Leg && StepT > 20) Next(TEXT("beside the pump"), F.P.X > 23000); if (StepT > 130) Next(TEXT("beside the pump"), false); break;
	case 20: P->Ghost.Add(EKeys::E); GoTo({500, 700}, 80); P->Ghost.Add(EKeys::E); if (bWon) { Next(TEXT("report"), Page == ECityPage::Report); } if (StepT > 25) Next(TEXT("pump"), false); break;
	case 21: if (StepT > 2) Next(TEXT("finished"), bWon); break;
	default: break;
	}
}
