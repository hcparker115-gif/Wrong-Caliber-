#include "City/CityEvents.h"
#include "City/CityCrawler.h"
#include "City/CityLand.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlaces.h"
#include "City/CityPlayer.h"
#include "City/CityRigs.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "EngineUtils.h"
#include "Game/WCFx.h"
using namespace wc;

void FCityEvents::Rain() { if (Storm != Clear) return; R.Initialize(int32(FPlatformTime::Cycles())); Storm = Warned; T = 0; ++Storms; GM->Announce(TEXT("WEATHER: BRASS"), TEXT("Fifteen seconds. Get under something, or into something, or both.")); GM->Fx->PlayUI(TEXT("PA_Chime"), .4f); }
bool FCityEvents::Covered() const
{
	auto* P = GM->Player(); if (!P || P->Rides() || P->Where == ECityWhere::Cart || P->bDocked) return true; const FVector F = P->Feet(); if (CityPlaces::Lid(F, 150, 3000, 10)) return true;
	const FVector L = GM->City->Frame().In(F); return FMath::Abs(L.X) < Ship::HalfL && FMath::Abs(L.Y) < Ship::HalfW;      // under the ship counts, if you like living there
}
void FCityEvents::Light(float Dt)
{
	const float Want = Storm == Falling ? 1.f : Storm == Warned ? FMath::Min(1.f, T / Warning) * .8f : 0.f; if (Dark == Want && Want == 0) return; Dark = FMath::FInterpConstantTo(Dark, Want, Dt, .22f);
	if (!bLit) { bLit = true; for (TActorIterator<AActor> A(GM->GetWorld()); A; ++A) { if (auto* D = A->FindComponentByClass<UDirectionalLightComponent>(); D && !Sun.IsValid()) { Sun = D; Sun0 = D->Intensity; } if (auto* S = A->FindComponentByClass<USkyLightComponent>(); S && !Sky.IsValid()) { Sky = S; Sky0 = S->Intensity; } } }
	if (Sun.IsValid()) Sun->SetIntensity(Sun0 * (1 - .6f * Dark)); if (Sky.IsValid()) Sky->SetIntensity(Sky0 * (1 - .38f * Dark));
}

void FCityEvents::Advance(float Dt)
{
	auto* P = GM ? GM->Player() : nullptr; if (!P) return; auto* C = GM->City.Get(); auto* Mobs = GM->Mobs.Get(); Light(Dt); const FVector2D Me(P->Feet()), Sh(C->Frame().P); const bool bOpen = Sh.X > 40000 || FMath::Abs(Sh.Y) > 14000 || FVector2D::Distance(Me, Sh) > 30000, bBusy = GM->Rigs->R[AWCRigs::Pirate].Mood == ERigMood::Fight || GM->Rigs->R[AWCRigs::Pirate].Mood == ERigMood::Toll || C->Lock > 0;
	if (bOpen && !bBusy)
	{
		if (Storm == Clear && (StormIn -= Dt) < 0) { StormIn = R.FRandRange(720.f, 1300.f); Rain(); }
		if (Storm == Clear && GM->Posts.Near < 0 && (HerdIn -= Dt) < 0) HerdIn = Migrate() ? R.FRandRange(480.f, 900.f) : 20;
		// Somebody else's rig. Only while you are at home to answer the door, and the guild only if you have stopped.
		if (Storm == Clear && !Mobs->Out() && P->Rides() && (RigIn -= Dt) < 0) { RigIn = 25; if (!bGuildNext || !C->Moving()) if (GM->Rigs->Roam(bGuildNext ? AWCRigs::Guild : AWCRigs::Pirate)) { ++Rigs; bGuildNext = !bGuildNext || R.FRand() < .35f; RigIn = R.FRandRange(1500.f, 2400.f); } }
	}
	if (Storm == Clear) return; T += Dt; if (Storm == Warned)
	{
		// A few early ones, for those who think it is a figure of speech.
		if (T > 6 && R.FRand() < Dt * 5) { const FVector2D q = Me + CityTurn(FVector2D(R.FRandRange(300.f, 2500.f), 0), R.FRandRange(0.f, 360.f)); const float Z = GM->Field->HeightAt(q.X, q.Y); GM->Fx->Casing(Round(R.RandRange(0, 4)), FVector(q, Z + 1500), FVector(0, 0, -2200), Z); GM->Fx->Play(TEXT("Round_Bin"), 8, FVector(q, Z), .3f, .05f, 3000); }
		if (T > Warning) { Storm = Falling; T = 0; Drops = Hits = 0; Fell = 0; Acc = 0; } return;
	}
	const float Hard = FMath::Min(1.f, FMath::Min(T / 5, (Lasts - T) / 5)); bCover = Covered(); Acc += FMath::Max(0.f, Hard) * 95 * Dt; const int32 Kinds = FMath::Clamp(3 + CityLand::Ring(Me), 3, 6); const float* Mix = AWCField::Mix(2, AWCField::Rich(Me));
	for (int32 n = 0; Acc >= 1 && n < 12; ++n)
	{
		Acc -= 1; ++Drops; const FVector2D q = Me + CityTurn(FVector2D(3600 * FMath::Pow(R.FRand(), .75f), 0), R.FRandRange(0.f, 360.f)); const float G = GM->Field->HeightAt(q.X, q.Y); const float Top = FMath::Max(G, CityPlaces::Floor(FVector(q, 2600), 100)); float u = R.FRand(); int32 r = 0; for (; r < Kinds; ++r) if ((u -= Mix[r]) <= 0) break; r = FMath::Min(r, Kinds);
		const FVector L = C->Frame().In(FVector(q, 0)); const bool bShip = FMath::Abs(L.X) < Ship::HalfL + 60 && FMath::Abs(L.Y) < Ship::HalfW + 60; const float Z = bShip ? C->Body().DeckZ : Top; GM->Fx->Casing(Round(r), FVector(q, Z + 1300), FVector(R.FRandRange(-120.f, 120.f), R.FRandRange(-120.f, 120.f), -2600), Z);
		if (n % 2 == 0) GM->Fx->Tracer(FVector(q, Z + 1900), FVector(q, Z + 200), FLinearColor(1, .62f, .28f) * .5f, 1.1f, 9000); if (n % 2 == 0) GM->Fx->Play(bShip || Top > G + 20 ? TEXT("Round_Bin") : TEXT("Impact_Dirt"), bShip || Top > G + 20 ? 8 : 5, FVector(q, Z), .4f, .035f, 3500);
		// It stays where it lands. That is rather the point of it.
		if (!bShip && Top < G + 20) { const float m = R.FRandRange(6.f, 13.f); GM->Field->Pour(AWCField::IX(q.X), AWCField::IY(q.Y), m); Fell += m; if (Drops % 4 == 0) { const int32 x = AWCField::IX(q.X), y = AWCField::IY(q.Y); GM->Field->Settle(x - 2, y - 2, x + 2, y + 2); } } else if (bShip && C->InTray() < C->TrayMax() * .8) { C->Tray[r] += 6; Fell += 6; }
		if (R.FRand() < .5f) Hits += Mobs->HitArea(FVector(q, Z + 60), 150, 70, 2);
	}
	if (!bCover && Hard > .3f && (Knock -= Dt) <= 0) { Knock = R.FRandRange(.55f, 1.1f); if (P->HP > 12) P->Hurt(5, P->Feet() + FVector(R.FRandRange(-60.f, 60.f), R.FRandRange(-60.f, 60.f), 900)); } if (P->Where == ECityWhere::Cart && !P->bDocked && P->Truck.HP > 30) P->Truck.HP -= .35f * Dt * P->Truck.Guard();
	if (T > Lasts) { Storm = Clear; GM->Announce(TEXT("DRY AGAIN"), FString::Printf(TEXT("About %s rounds came down around you. Nobody has claimed them."), *FText::AsNumber(int64(Fell / 50) * 50).ToString())); }
}

bool FCityEvents::Migrate()
{
	// A column of them crossing in front of you, going somewhere. They will not turn round for a truck unless you use the horn, and the truck has no horn.
	auto* P = GM->Player(); auto* Mobs = GM->Mobs.Get(); if (Mobs->Alive() > 380) return false; const FVector2D Me(Mobs->Focus()); const float Yaw = P->Where == ECityWhere::Cart ? P->CartYaw : R.FRandRange(0.f, 360.f), Side = R.FRand() < .5f ? -1.f : 1.f;
	for (int32 Try = 0; Try < 10; ++Try)
	{
		const float a = Yaw + (Try ? R.FRandRange(-60.f, 60.f) : 0.f); const FVector2D Ahead = CityTurn(FVector2D(1, 0), a), Way = CityTurn(FVector2D(0, -Side), a), O = Me + Ahead * R.FRandRange(6500.f, 9000.f) - Way * 12500; if (!CityLand::Open(O, 4000) || CityPlaces::At(O, 1500) || FVector2D::Distance(O, GM->City->Frame().P) < 9000) continue;
		int32 n = 0; const int32 Want = R.RandRange(55, 90); for (int32 k = 0; k < Want * 2 && n < Want; ++k) { const FVector2D q = O - Way * R.FRandRange(0.f, 5200.f) + Ahead * R.FRandRange(-750.f, 750.f); if (FVector2D::Distance(q, Me) > 20000 || GM->Field->HeightAt(q.X, q.Y) > 160 || !Mobs->Open(q)) continue; n += Mobs->Herd(q, Way, 160); } if (n < 20) continue;
		++Herds; GM->Toast(FString::Printf(TEXT("About %d of them crossing ahead, all going the same way. Let them, or do not."), n / 5 * 5)); GM->Fx->PlayUI(TEXT("XP_Tick"), .5f); return true;
	}
	return false;
}
FString FCityEvents::Todo() const { if (Storm == Warned) return FString::Printf(TEXT("Brass in %.0f seconds. A roof, the truck or the ship"), FMath::Max(0.f, Warning - T)); if (Storm == Falling) return bCover ? TEXT("Stay under it. It never lasts a minute.") : TEXT("Get under something"); return FString(); }

// ---------------------------------------------------------------- the check   -wcevents
void AWCCityMode::Happened(float Real)
{
	static float At = 0, T0 = 0; static int32 K = 0, N0 = 0; static double A0 = 0, B0 = 0; static FVector2D O(410000, 52000), W0; At += Real; auto* P = Player(); if (!P || At < 5) return; const float S = At - T0; const auto On = [&](float t) { return S >= t && S - Real < t; }; auto Next = [&] { ++K; T0 = At; }; Mobs->bPressure = false; auto& E = Events;
	auto Is = [&](const TCHAR* N, bool b, const FString& More = FString()) { CityNote(FString::Printf(TEXT("WEATHER %s %s | %s"), b ? TEXT("ok  ") : TEXT("FAIL"), N, *More)); }; auto Cam = [&](const FVector& A, const FVector& B, float Fov = 70) { bWatch = true; CineAt = A; CineLook = (B - A).Rotation(); CineFov = Fov; };
	switch (K)
	{
	case 0: E.StormIn = E.HerdIn = E.RigIn = 1e9; P->Where = ECityWhere::Ground; P->bDocked = false; P->P = FVector(O, 100); P->CartP = FVector(O + FVector2D(400, 0), 60); Field->Rest(P->P); Mobs->Clear(); P->Look(20, -3); Next(); break;
	case 1: P->HP = FMath::Max(P->HP, 60.f); if (On(1)) { E.Rain(); P->HP = 100; A0 = 0; for (int32 y = -30; y <= 30; ++y) for (int32 x = -30; x <= 30; ++x) A0 += Field->Raw(AWCField::IX(O.X) + x, AWCField::IY(O.Y) + y); } if (On(14)) Is(TEXT("it says so first"), E.Storm == FCityEvents::Warned && E.Dark > .3f, E.Todo()); if (On(17)) for (int32 k = 0; k < 20; ++k) Mobs->Spawn(O + CityTurn(FVector2D(2600, 0), k * 18), false, true); if (On(24)) Snap(TEXT("e_rain1")); if (On(24.5f)) { Is(TEXT("it hurts out here"), P->HP < 90, FString::Printf(TEXT("%.0f hp"), P->HP)); P->Look(20, 35); } if (On(27)) Snap(TEXT("e_rain2")); if (On(28)) { P->Where = ECityWhere::Cart; P->Look(P->CartYaw, -8); N0 = int32(P->HP); } if (On(33)) { Is(TEXT("not in the truck"), P->HP >= N0 - 1 && E.bCover); Snap(TEXT("e_rain3")); }
		if (S > 40 && E.Storm == FCityEvents::Clear) { B0 = 0; for (int32 y = -30; y <= 30; ++y) for (int32 x = -30; x <= 30; ++x) B0 += Field->Raw(AWCField::IX(O.X) + x, AWCField::IY(O.Y) + y); Is(TEXT("it stops"), E.Drops > 2000, FString::Printf(TEXT("%d drops"), E.Drops)); Is(TEXT("and it is deeper than it was"), B0 - A0 > 8000, FString::Printf(TEXT("%.1f cm on average"), (B0 - A0) / 3721)); Is(TEXT("they do not like it either"), E.Hits > 3, FString::Printf(TEXT("%d hit"), E.Hits)); Next(); } if (S > 90) { Is(TEXT("it stops"), false); Next(); } break;
	case 2: P->HP = 100; if (On(6)) Is(TEXT("the light comes back"), E.Dark < .05f, FString::Printf(TEXT("%.2f"), E.Dark)); if (On(6.5f)) { Mobs->Clear(); P->CartYaw = 0; P->Look(0, -3); Is(TEXT("a town moves house"), E.Migrate() && Mobs->Herding() > 20, FString::Printf(TEXT("%d of them"), Mobs->Herding())); W0 = FVector2D::ZeroVector; int32 n = 0; for (int32 i = 0; i < AWCMobs::Max; ++i) if (Mobs->Live(i) && FVector::Dist2D(Mobs->At(i), P->Feet()) < 25000) { W0 += FVector2D(Mobs->At(i)); ++n; } W0 /= FMath::Max(1, n); N0 = n; }
		if (S > 6.6f) { FVector2D M = FVector2D::ZeroVector; int32 n = 0; for (int32 i = 0; i < AWCMobs::Max; ++i) if (Mobs->Live(i) && FVector::Dist2D(Mobs->At(i), P->Feet()) < 25000) { M += FVector2D(Mobs->At(i)); ++n; } M /= FMath::Max(1, n); if (S > 40 && S < 47) Cam(FVector(M + (FVector2D(P->Feet()) - M).GetSafeNormal() * 1500 + FVector2D(0, 400), 330), FVector(M, 90), 66); else bWatch = false; if (On(43)) Snap(TEXT("e_herd1")); if (On(46)) Snap(TEXT("e_herd2")); if (On(50)) { Is(TEXT("they keep going"), FVector2D::Distance(M, W0) > 4000 && n > N0 * .7, FString::Printf(TEXT("%.0f m, %d of %d, %d still minding their own business"), FVector2D::Distance(M, W0) / 100, n, N0, Mobs->Herding())); Mobs->Wake(M, 5000); Is(TEXT("unless somebody wakes them"), Mobs->Herding() < n / 2 + 1); Mobs->Clear(); Next(); } } break;
	default:
	{
		// A rig each, in open country.
		const int32 i = K - 3; if (i > 1) { if (K < 99) { K = 99; CityNote(TEXT("WEATHER done")); } break; } auto& Q = Rigs->R[i]; if (On(0) || S < Real * 1.5f) { bWatch = false; Mobs->Clear(); { FVector2D G = O; double Bd = 1e18; for (auto& W : CityLand::Roads()) if (W.bMain) for (int32 k = 2; k + 2 < W.P.Num(); ++k) if (const double d = FVector2D::DistSquared(W.P[k], O + FVector2D(i * 60000, 0)); d < Bd && !CityLand::Boulevard(W.P[k], 100000)) { Bd = d; G = W.P[k]; } City->Settle(G, 0); } Field->Rest(FVector(City->Frame().P, 0)); P->Home(false); W0 = FVector2D(0, 0); } if (S > 3 && W0.X == 0) { static float Try = 0; if (At > Try) { Try = At + 1; if (Rigs->Roam(i)) { W0 = Q.P; T0 = At - 4; } else if (S > 25) { Is(i ? TEXT("pirates find you") : TEXT("the guild finds you"), false, TEXT("no way in")); Next(); } } }
		if (W0.X != 0) { if (S > 12 && S < 40) Cam(FVector(Q.P + CityTurn(FVector2D(2300, 1500), Q.Yaw), 900), FVector(Q.P, 350), 64); else bWatch = false; if (On(16)) Snap(i ? TEXT("e_pirate") : TEXT("e_guild")); const bool bThere = i ? Q.Mood == ERigMood::Toll : Q.Mood == ERigMood::Trading; if (bThere) { Is(i ? TEXT("pirates find you") : TEXT("the guild finds you"), true, FString::Printf(TEXT("%.0f m in %.0f s, gap %.0f"), FVector2D::Distance(W0, Q.P) / 100, S - 4, Rigs->Gap(i))); if (!i) { City->Bins[int(Round::R9mm)] = 9000; for (int32 k = 0; k < 5 && !Rigs->CanDeal(); ++k) Rigs->NextOffer(); FString Why; Is(TEXT("and they deal"), Rigs->CanDeal(&Why), Why); Next(); } else { const double b = City->Money; Rigs->Refuse(); for (int32 k = 0; k < 400 && Q.Mood == ERigMood::Fight; ++k) Rigs->Shot(1, 60, FVector(Q.P, 300)); Is(TEXT("and can be argued with"), Q.Mood == ERigMood::Wreck && City->Money > b); Next(); } } else if (S > 150) { Is(i ? TEXT("pirates find you") : TEXT("the guild finds you"), false, FString::Printf(TEXT("mood %d, %.0f from goal"), int32(Q.Mood), FVector2D::Distance(Q.P, Q.Goal))); Next(); } }
	}
	}
}
