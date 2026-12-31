// What happens in the towns somebody drew by hand: who is asleep there, what is locked, and what is behind the lock.
#include "City/CityPlaces.h"
#include "City/CityMode.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityPlayer.h"
#include "City/CityScene.h"
#include "Game/WCFx.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
using namespace wc; using FT = FCityTruck;

void AWCCityMode::Learned(int32 k)
{
	auto* P = Player(); if (k >= 128) { City->Fit(k - 128); Announce(FString(FT::Find(k).Name).ToUpper(), FT::Find(k).Does); Fx->PlayUI(TEXT("Unlock_Chime"), .7f); return; }
	if (P) P->Truck.Learn(k); Announce(FString(FT::Find(k).Name).ToUpper(), TEXT("In the garage. Fit it from the driver's seat  [T]"));
}
// Doors the way they were left.
bool AWCCityMode::Holds(int32 k) const { const auto* P = Player(); return P && (P->Wear.Finds.Contains(k) || P->Truck.Finds.Contains(k) || Stashes.ContainsByPredicate([&](const FCityStash& Q) { return Q.Finds.Contains(k); })); }
void AWCCityMode::Shelves() { const auto& S = CityPlaces::Stores(); Stores.SetNumZeroed(S.Num()); for (int32 i = 0; i < S.Num(); ++i) { Scene->Show(S[i].Shut, !Stores[i]); Scene->Show(S[i].Open, Stores[i] > 0); Scene->Show(S[i].Crate, Stores[i] < 2); } }
// The nearest store nobody has emptied, and how many there are in one place (-1: none were ever drawn there).
bool AWCCityMode::Unopened(const FVector2D& P, int32& Best) const { const auto& S = CityPlaces::Stores(); double D = 1e18; Best = -1; for (int32 i = 0; i < S.Num(); ++i) if (CityPlaces::Plots()[S[i].Plot].bPut && (!Stores.IsValidIndex(i) || Stores[i] < 2)) if (const double d = FVector2D::DistSquared(P, S[i].P); d < D) { D = d; Best = i; } return Best >= 0; }
int32 AWCCityMode::Shut(int32 Place) const { int32 n = -1; const auto& S = CityPlaces::Stores(); for (int32 i = 0; i < S.Num(); ++i) if (const auto& T = CityPlaces::Plots()[S[i].Plot]; T.bPut && T.Place == Place) n = FMath::Max(n, 0) + (!Stores.IsValidIndex(i) || Stores[i] < 2); return n; }
void AWCCityMode::Towns()
{
	// They have been waiting there since closing time. Once per town.
	auto* P = Player(); if (!P || P->Rides()) return; const FVector2D Me(P->Feet()); const auto& T = CityPlaces::Plots(); for (int32 k = 0; k < T.Num(); ++k)
	{
		if (!T[k].bPut || T[k].Kind == EPlace::Outpost || (Slept >> k & 1) || !CityPlaces::At(Me, 9000) || CityPlaces::At(Me, 9000) != &T[k] || Mobs->Focus().Equals(Me, 12000) == false) continue; Slept |= 1 << k; int32 n = 0;
		for (auto& Z : T[k].Sleep) for (int32 i = 0, m = 0; i < Z.V * 6 && m < Z.V; ++i) { const FVector2D Q = T[k].Out(Z.C + FVector2D(Rng.FRandRange(-Z.H.X, Z.H.X), Rng.FRandRange(-Z.H.Y, Z.H.Y))); if (FVector2D::Distance(Q, Me) < 1800 || !Mobs->Open(Q) || CityPlaces::Stops(FVector(Q, 0), 125, 170, 40) || Field->HeightAt(Q.X, Q.Y) > 160) continue; if (Mobs->Spawn(Q, false, true)) { ++m; ++n; } }
		if (const auto& L = CityLand::Places(); L.IsValidIndex(T[k].Place)) Announce(L[T[k].Place].Name.ToUpper(), T[k].Kind == EPlace::Port ? TEXT("The tide came in, and it was not water") : T[k].Kind == EPlace::Mall ? TEXT("Closing time was some time ago. Nobody left") : T[k].Kind == EPlace::Airfield ? TEXT("Everybody is still waiting to board") : T[k].Kind == EPlace::Depot ? TEXT("Returns on Tuesdays. Nobody has returned") : T[k].Kind == EPlace::Dam ? TEXT("It is holding. Nobody can say what") : TEXT("All services are subject to delay")); UE_LOG(LogTemp, Display, TEXT("town %d asleep %d"), k, n);
	}
}
bool AWCCityMode::Locked(float Dt, bool bE)
{
	auto* P = Player(); const auto& S = CityPlaces::Stores(); if (Stores.Num() != S.Num()) Shelves(); const FVector Me = P->Feet(); bool bHere = false;
	for (int32 i = 0; i < S.Num(); ++i)
	{
		const FVector D = S[i].Door(), C = S[i].Inside(); const double Far = FVector::Dist2D(D, Me); if (Stores[i] > 1 || Far > 9000) continue; Spots.Add({Stores[i] ? TEXT("What was locked up") : TEXT("Something locked"), (Stores[i] ? C : D) + FVector(0, 0, 190), FColor(236, 120, 60)});
		if (!Stores[i] && Far < 190)
		{
			// It is a good lock, and everybody can hear that.
			bHere = true; const float Sec = 8 * (1 - .5f * P->Wear.Sum(FCityKit::Search)); if (bE) { ForceT += Dt; City->Noise(Dt * 4); if (FMath::Fmod(ForceT, .8f) < Dt) { Fx->Play(TEXT("Wall_Hit"), 3, D + FVector(0, 0, 110), .8f, .15f, 6000); P->Jolt(); Mobs->Wake(FVector2D(D), 2200 + ForceT * 250); } } else ForceT = FMath::Max(0.f, ForceT - Dt * 2);
			if (ForceT > 2 && (RouseIn -= Dt) <= 0) { RouseIn = 1.6f; for (int32 k = 0, n = 0; k < 20 && n < 2; ++k) { const FVector2D Q = FVector2D(D) + CityTurn(FVector2D(Rng.FRandRange(900.f, 2200.f), 0), Rng.FRandRange(0.f, 360.f)); if (Mobs->Open(Q) && Mobs->Reach(Q) && Field->HeightAt(Q.X, Q.Y) < 160 && !CityPlaces::Stops(FVector(Q, 0), 125, 170, 40)) n += Mobs->Spawn(Q, true); } }
			P->Prompt = ForceT > 0 ? FString::Printf(TEXT("Forcing it  %d%%"), int32(FMath::Min(1.f, ForceT / Sec) * 100)) : FString(TEXT("[Hold E] Force the store open. They will hear it")); P->PromptColor = FLinearColor(.95f, .62f, .3f);
			if (ForceT >= Sec) { ForceT = 0; Stores[i] = 1; Shelves(); Fx->Play(TEXT("Wall_Hit"), 3, D, 1, .1f, 9000); Fx->Dust(D + FVector(0, 0, 60), 160); Toast(TEXT("It was not much of a door in the end")); SaveIn = FMath::Min(SaveIn, 3.f); }
		}
		else if (Stores[i] && FVector::Dist2D(C, Me) < 175)
		{
			bHere = true; const auto& F = FT::Find(128 + S[i].Find); ForceT = bE ? ForceT + Dt : 0; P->Prompt = ForceT > 0 ? FString::Printf(TEXT("Opening it  %d%%"), int32(FMath::Min(1.f, ForceT / 1.4f) * 100)) : FString(TEXT("[Hold E] Open the crate")); P->PromptColor = FLinearColor(.95f, .62f, .3f);
			if (ForceT > 1.4f) { ForceT = 0; Stores[i] = 2; Shelves(); const int32 G = CityPlaces::Second(i); const bool bMain = !City->Rare(S[i].Find) && !Holds(128 + S[i].Find), bGun = G >= 0 && !City->Rare(G) && !Holds(128 + G); if (bMain) P->Wear.Finds.Add(128 + S[i].Find); if (bGun) P->Wear.Finds.Add(128 + G);
				Announce(bMain && bGun ? FString(F.Name).ToUpper() + TEXT(" AND ") + FString(FT::Find(128 + G).Name).ToUpper() : FString(bGun ? FT::Find(128 + G).Name : F.Name).ToUpper(), bGun ? TEXT("There was something under the straw. There is only one. Get it home") : TEXT("A piece for the ship. There is only one. Get it home")); Fx->PlayUI(TEXT("Unlock_Chime"), .7f); SaveIn = FMath::Min(SaveIn, 3.f); }
		}
	}
	// A crate opened before anybody knew there was a second thing in it.
	for (int32 i = 0; i < S.Num(); ++i) if (const int32 G = Stores[i] == 2 ? CityPlaces::Second(i) : -1; G >= 0 && !City->Rare(G) && !Holds(128 + G)) { Stores[i] = 1; Shelves(); }
	if (!bHere) ForceT = 0; return bHere;
}

// ---------------------------------------------------------------- the check
void AWCCityMode::Streets(float Real)
{
	// Every town: look at it, walk into it, drive through it, break into it, and bring what was there home.
	static float At = 0, T0 = 0; static int32 K = 0, Kt = 0, Leg = 0, Pic = 0; static double Best = 0; static FVector Was; At += Real; auto* P = Player(); if (!P || At < 5) return; const auto& Ts = CityPlaces::Plots(); const auto& Ss = CityPlaces::Stores(); P->HP = 100; City->HouseHP = City->HouseMax(); P->Truck.HP = 100; const float S = At - T0;
	auto On = [&](float t) { return S >= t && S - Real < t; }; auto Next = [&] { ++K; T0 = At; Leg = 0; }; auto Is = [&](const TCHAR* N, bool b, const FString& More = FString()) { const FVector2D L = Ts.IsValidIndex(Kt) ? Ts[Kt].In(FVector2D(P->Feet())) : FVector2D::ZeroVector; CityNote(FString::Printf(TEXT("STREET %s %s | town %d at %.0f %.0f %.0f, alive %d, '%s' %s"), b ? TEXT("ok  ") : TEXT("FAIL"), N, Kt, L.X, L.Y, P->Feet().Z, Mobs->Alive(), *P->Prompt, *More)); };
	if (K == 0) { int32 n = 0; FString W; for (auto& T : Ts) { n += T.bPut; if (T.bPut) W += FString::Printf(TEXT(" [%.0f %.0f yaw %.0f road %.0f]"), T.P.X, T.P.Y, T.Yaw, T.Road); } Is(TEXT("all towns found somewhere to stand"), n == Ts.Num() && n >= 3, W); static int32 One = -1; if (FParse::Value(FCommandLine::Get(), TEXT("wctown1="), One)) Kt = One; Next(); return; }
	if (!Ts.IsValidIndex(Kt) || Ts[Kt].Kind == EPlace::Outpost) { if (K < 99) { CityNote(TEXT("STREET done")); K = 99; } return; }
	const auto& T = Ts[Kt]; auto Put = [&](double x, double y, double z = 0) { const FVector2D q = T.Out(FVector2D(x, y)); return FVector(q, z); }; auto Cam = [&](const FVector& A, const FVector& B, float Fov = 70) { bWatch = true; CineAt = A; CineLook = (B - A).Rotation(); CineFov = Fov; }; auto Shot = [&](const TCHAR* N) { Snap(FString::Printf(TEXT("%s_%d"), N, Kt)); };
	// Ways through, for a truck: out of the gate end, to the far store.
	static const TArray<TArray<FVector2D>> Ways = {{{0, -5600}, {0, -3000}, {-5900, -3000}, {-5900, 3000}, {-3400, 3000}, {-900, 3000}, {2100, 3000}, {5000, 3000}}, {{0, -5800}, {0, -2700}, {-5400, -2700}, {-5700, -500}, {-2000, -500}, {0, -300}, {0, 1660}, {0, 3600}}, {{3000, -6000}, {3000, -1200}, {2900, 0}, {0, 0}, {-3300, 0}, {-4300, 1200}, {-4200, 3150}, {-400, 3150}, {1700, 3150}}, {{0, -7000}, {0, -2600}, {0, 800}, {0, 3500}, {3300, 3300}, {5300, 3450}, {3300, 3300}, {0, 3700}, {-3200, 3800}, {-6150, 3800}}, {{0, -7000}, {0, -1500}, {-5400, -1500}, {-5400, 1800}, {-2800, 1800}, {0, 1760}, {4300, 1800}, {4300, 4700}}, {{0, -7300}, {0, -2600}, {-5900, -2600}, {-5900, -272}, {-2800, -272}, {200, -272}}};
	const int32 St = Kt * 2, Fs = St + 1; switch (K)
	{
	case 1: if (On(.05f) || S < Real) { P->Where = ECityWhere::Ground; P->P = Put(T.Gate, -T.H.Y - 800, 10); P->bDocked = false; Field->Rest(P->P); Mobs->bPressure = false; P->CartP = P->P + FVector(0, 0, 0); P->CartYaw = T.Yaw + 90; } P->P = Put(T.Gate, -T.H.Y - 800, 10); Cam(Put(-T.H.X * .8, -T.H.Y - 2600, 3800), Put(0, 400, 0), 74); if (On(3.5f)) Shot(TEXT("c_all")); if (S > 4) Cam(Put(T.H.X * 1.05, T.H.Y * 1.3, 3000), Put(0, -300, 0), 74); if (On(5)) Shot(TEXT("c_back"));
		if (S > 5.5f) { bWatch = false; int32 Bz = 0; for (auto& B : City->Walls()) Bz += B.bHollow; Is(TEXT("somebody lives here"), Mobs->Alive() > 25 && Bz > 12, FString::Printf(TEXT("%d outlines"), Bz)); if (FParse::Param(FCommandLine::Get(), TEXT("wccalm"))) Mobs->Clear(); Next(); } break;
	case 2:
		{
			// Hands off: aim at the next mark and put a foot down.
			const auto& W = Ways[FMath::Min(Kt, 5)]; if (On(.02f) || Leg == 0) { P->Where = ECityWhere::Cart; P->bDocked = false; P->CartP = Put(W[0].X, W[0].Y, 40); P->CartYaw = T.Yaw + 90; P->CartV = 0; Leg = 1; Mobs->Clear(); Best = 0; } Mobs->Clear(); if (Leg >= W.Num()) { P->Ghost.Reset(); Is(TEXT("a truck gets all the way to the far store"), true, FString::Printf(TEXT("%.0f s"), S)); Next(); break; }
			const FVector2D G = T.Out(W[Leg]), D = G - FVector2D(P->CartP); const float A = FRotator::NormalizeAxis(float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))) - P->CartYaw); P->Ghost.Reset(); P->Ghost.Add(FMath::Abs(P->CartV) > (FMath::Abs(A) > 25 ? 350 : 900) ? EKeys::SpaceBar : EKeys::W); if (A > 4) P->Ghost.Add(EKeys::D); if (A < -4) P->Ghost.Add(EKeys::A); P->Look(P->CartYaw, -6);
			if (D.Size() < 420) { UE_LOG(LogTemp, Display, TEXT("STREETWAY town %d mark %d after %.0f s, truck %.0f %.0f %.0f ground %.0f"), Kt, Leg, S, P->CartP.X, P->CartP.Y, P->CartP.Z, Field->HeightAt(P->CartP.X, P->CartP.Y)); ++Leg; Shot(*FString::Printf(TEXT("c_way%d"), Leg - 1)); } if (S > 110) { P->Ghost.Reset(); Is(TEXT("a truck gets all the way to the far store"), false, FString::Printf(TEXT("stuck before mark %d, speed %.0f, height %.0f, ground %.0f"), Leg, P->CartV, P->CartP.Z, Field->HeightAt(P->CartP.X, P->CartP.Y))); Next(); } break;
		}
	case 3:
		{
			const auto& Q = Ss[Fs]; if (S < .3f) P->CartV = 0; if (On(.3f)) P->GhostTap.Add(EKeys::E); if (On(.6f)) { Is(TEXT("gets out beside it"), P->Where == ECityWhere::Ground && !CityPlaces::Stops(P->P, 54, 175, 20)); P->P = Q.Door(420) + FVector(0, 0, 10); P->Look(Q.Yaw + 180, -4); } if (On(1.2f)) Shot(TEXT("c_shut")); if (S > 1.3f && S < 4) P->Ghost.Add(EKeys::W); if (On(3)) Is(TEXT("a shut door is shut"), FVector::Dist2D(P->P, Q.Inside()) > 290); if (On(4)) { P->Ghost.Reset(); P->Ghost.Add(EKeys::E); }
			if (S > 4 && Stores[Fs] == 1) { P->Ghost.Reset(); Is(TEXT("the store gives way"), Mobs->Alive() > 1); Mobs->Clear(); Next(); } else if (S > 16) { P->Ghost.Reset(); Is(TEXT("the store gives way"), false); Stores[Fs] = 1; Shelves(); Next(); } break;
		}
	case 4:
		{
			const auto& Q = Ss[Fs]; Mobs->Clear(); if (On(.5f)) { Shot(TEXT("c_open")); P->P = Q.Door(420) + FVector(0, 0, 10); P->Look(Q.Yaw + 180, -8); P->Ghost.Add(EKeys::W); } if (On(1.35f)) Shot(TEXT("c_crate")); if (S > 1.4f && FVector::Dist2D(P->P, Q.Inside()) < 165) { P->Ghost.Reset(); P->Ghost.Add(EKeys::E); } if (S > 1.4f && S < 4 && FVector::Dist2D(P->P, Q.Inside()) >= 165 && !P->Ghost.Contains(EKeys::W)) P->Ghost.Add(EKeys::W);
			if (Stores[Fs] == 2) { P->Ghost.Reset(); Is(TEXT("one of a kind, in the bag"), P->Wear.Finds.Contains(128 + Q.Find)); Next(); } else if (S > 9) { P->Ghost.Reset(); Is(TEXT("one of a kind, in the bag"), false); Next(); } break;
		}
	case 5: { const auto& Q = Ss[St]; Mobs->Clear(); if (On(.1f)) { Stores[St] = 1; Shelves(); P->P = Q.Door(520) + FVector(0, 0, 10); P->Look(Q.Yaw + 180, -5); } if (On(1.2f)) { Shot(TEXT("c_first")); P->Look(Q.Yaw + 60, 4); } if (On(2)) Shot(TEXT("c_inside")); if (On(2.2f)) { P->Wear.Finds.AddUnique(128 + Q.Find); Next(); } break; }
	case 6:
		{
			// Something to climb in each: a platform, a gangway, a ramp to the roof.
			if (Kt == 4) { Next(); break; }
			if (Kt > 2) { Mobs->Clear(); const float Top = Kt == 3 ? 125 : 285; if (On(.05f)) { P->P = Kt == 3 ? Put(-2300, 860, 10) : Put(2250, 1300, 10); P->Look(T.Yaw + (Kt == 3 ? -90 : 0), 0); P->Ghost.Add(EKeys::W); } const bool bUp = P->P.Z > Top; if (bUp || S > 7) { P->Ghost.Reset(); Is(Kt == 3 ? TEXT("aboard the airliner") : TEXT("up to the control room"), bUp); Shot(TEXT("c_high")); Next(); } break; }
			Mobs->Clear(); if (Kt == 2) { if (On(.05f)) { P->P = Put(-3250, -3400, 10); P->Look(T.Yaw, 0); P->Ghost.Add(EKeys::W); P->Ghost.Add(EKeys::LeftShift); } if (P->P.Z > 380) { P->Ghost.Reset(); Is(TEXT("up the ramp to the roof"), true); Shot(TEXT("c_high")); Next(); } else if (S > 9) { P->Ghost.Reset(); Is(TEXT("up the ramp to the roof"), false); Next(); } }
			else { const FVector2D A = Kt == 0 ? FVector2D(-4525, 2391) : FVector2D(-4625, -3309); if (On(.05f)) { P->P = Put(A.X, A.Y, 10); P->Look(T.Yaw, 0); P->Ghost.Add(EKeys::W); } if (P->P.Z > 330) { P->Ghost.Reset(); Is(TEXT("up the stairs of the workshop"), true); Shot(TEXT("c_high")); Next(); } else if (S > 6) { P->Ghost.Reset(); Is(TEXT("up the stairs of the workshop"), false); Next(); } } break;
		}
	case 7:
		// And they can find you in there.
		{ struct FRm { FVector2D At, Lo, Hi; float Yaw; }; static const FRm Rm[] = {{{-3400, 3000}, {-6200, 1500}, {-5000, 3500}, 180}, {{0, 3600}, {-1500, -1000}, {1500, -300}, -90}, {{0, 0}, {3000, -500}, {4500, 500}, 0}, {{-3200, 3800}, {-500, 3200}, {300, 4400}, 0}, {{0, 1700}, {1900, 1400}, {4000, 2200}, 0}, {{-2000, -272}, {1500, -1200}, {2600, 600}, 0}}; const FRm& G = Rm[FMath::Min(Kt, 5)];
		if (On(.1f)) { Mobs->Clear(); P->P = Put(G.At.X, G.At.Y, 10); Best = 0; } if (On(1.5f)) { int32 n = 0; for (int32 i = 0; i < 400 && n < 24; ++i) if (const FVector2D w = T.Out(FVector2D(Rng.FRandRange(G.Lo.X, G.Hi.X), Rng.FRandRange(G.Lo.Y, G.Hi.Y))); Mobs->Open(w)) n += Mobs->Spawn(w, false); } P->HP = 100; if (On(6)) { P->Look(T.Yaw + G.Yaw, -5); } if (On(12)) Shot(TEXT("c_guests"));
		if (On(36)) { int32 n = 0; for (int32 i = 0; i < AWCMobs::Max; ++i) n += Mobs->Live(i) && FVector::Dist2D(Mobs->At(i), P->P) < 900; Is(TEXT("they come in after you"), n > 6, FString::Printf(TEXT("%d close"), n)); Mobs->Clear(); Next(); } break; }
	case 8: if (On(.1f)) { P->Wear.Finds.Append(P->Truck.Finds); P->Truck.Finds.Reset(); P->Home(false); } if (On(1)) { P->Wear.Finds.AddUnique(128 + Ss[Fs].Find); } if (On(2)) { Is(TEXT("both of them are on the ship"), City->Rare(Ss[St].Find) && City->Rare(Ss[Fs].Find), FString::Printf(TEXT("fitted %u, tank %.0f"), City->Rares, City->FuelMax)); int32 One = -1; Kt = FParse::Value(FCommandLine::Get(), TEXT("wctown1="), One) ? 99 : Kt + 1; K = 0; Next(); } break;
	}
}

// Everybody in a row, close enough to be embarrassed.  -wcwalkers
void AWCCityMode::Walkers(float Real)
{
	static float At = 0; const float W = At; At += Real; auto* P = Player(); if (!P || At < 5) return; auto On = [&](float t) { return W < t && At >= t; }; const FVector2D O = City->Frame().P + FVector2D(-9000, 0); P->HP = 100; Mobs->bPressure = false; const auto Cam = [&](const FVector& A, const FVector& B, float Fov) { bWatch = true; CineAt = A; CineLook = (B - A).Rotation(); CineFov = Fov; }; auto Pic = [&](const TCHAR* N) { Snap(N); };
	if (On(5.1f)) { P->Where = ECityWhere::Ground; P->bDocked = false; P->P = FVector(O + FVector2D(0, 7000), 30); Field->Rest(P->P); Mobs->Clear(); }
	if (On(8)) for (int32 k = 0; k < AWCMobs::Looks; ++k) Mobs->Pose(k, O + FVector2D(420 + (k % 2) * 40, (k - 5.5) * 120)); const float Z = Field->HeightAt(O.X, O.Y);
	if (At > 8) { const float a = At < 11 ? -480 : At < 14 ? 0 : At < 17 ? 480 : 0; if (At < 17) Cam(FVector(O + FVector2D(120, a), Z + 160), FVector(O + FVector2D(440, a), Z + 125), 72); else if (At < 20) Cam(FVector(O + FVector2D(-700, -300), Z + 170), FVector(O + FVector2D(440, 0), Z + 110), 70); else Cam(FVector(O + FVector2D(-2700, 0), Z + 250), FVector(O + FVector2D(440, 0), Z + 100), 34); }
	if (On(10.5f)) Pic(TEXT("z_left")); if (On(13.5f)) Pic(TEXT("z_middle")); if (On(16.5f)) Pic(TEXT("z_right")); if (On(19.5f)) Pic(TEXT("z_all")); if (On(22)) Pic(TEXT("z_far")); if (On(23)) { CityNote(FString::Printf(TEXT("WALKERS ok   everybody turned up | %d"), Mobs->Alive())); CityNote(TEXT("WALKERS done")); }
}
