// The check for the eighteen   -wcfrom=16 -wcodds   (-wcodd=3 for only one of them)
#include "City/CityMode.h"
#include "City/CityField.h"
#include "City/CityMobs.h"
#include "City/CityOddParts.h"
#include "City/CityPlaces.h"
#include "City/CityPlayer.h"
#include "City/CityRigs.h"
#include "Kismet/GameplayStatics.h"
using namespace wc;

void AWCCityMode::Odds(float Real)
{
	static float At = 0, T0 = 0, Best = 0, Low = 1; static int32 K = -1, Me = -1, S0 = 0, Slid = 0; static bool bPart = false; static double H0 = 0, H1 = 0; static FVector Lead; static FVector2D Cut; At += Real; auto* P = Player(); if (!P || At < 5) return;
	AWCCity* C = City; const FCityFrame& F = C->Frame(); const float D = C->Body().DeckZ, S = At - T0; P->HP = 100; C->HouseHP = C->HouseMax(); C->bGo = false; Mobs->bPressure = false; auto On = [&](float t) { return S >= t && S - Real < t; };
	auto Is = [&](const TCHAR* N, bool b, const FString& More = FString()) { CityNote(FString::Printf(TEXT("ODDS %s %s | %s %s"), b ? TEXT("ok  ") : TEXT("FAIL"), N, K >= 0 && K < kOdds ? kCityThings[int(ECityThing::Sidestep) + K].Name : TEXT("-"), *More)); };
	for (auto& T : C->Upper) { T.Mag = 0; T.N = 0; } if (K == -1)
	{
		// The deck to ourselves: every other gun off, and the plots empty.
		for (int32 i = C->Things.Num() - 1; i >= 0; --i) if (const auto& T = C->Things[i]; T.Is(ECityThing::Gun) || T.Is(ECityThing::Heavy) || CityPlotted(T.Kind)) C->Drop(i);
		for (int32 r = 0; r < kRounds; ++r) { C->Known[r] = true; if (Round(r) != Round::Junk) C->Bins[r] = 3000; } Is(TEXT("somewhere to bolt things"), C->Plots.Num() > 1, FString::Printf(TEXT("%d plots"), C->Plots.Num()));
		int32 n = 0; for (int32 k = 0; k < kOdds; ++k) for (auto& Q : CityOddParts(k)) n += Q.On >= &Q - CityOddParts(k).GetData(); Is(TEXT("parts hang from parts"), !n); uint32 Two = 0; for (int32 q = 0; q < CityPlaces::Stores().Num(); ++q) if (const int32 g = CityPlaces::Second(q); g >= 0) Two |= 1u << g; Is(TEXT("three crates have a gun under the straw"), Two == 7u << 12, FString::Printf(TEXT("%u"), Two)); { const int32 n0 = C->Spare[int(ECityThing::LowTide)]; const uint32 Rr = C->Rares; C->Rares = 0; C->Fit(13); C->Fit(13); Is(TEXT("a found gun goes in the build kit, once"), C->Spare[int(ECityThing::LowTide)] == n0 + 1); C->Spare[int(ECityThing::LowTide)] = n0; C->Rares = Rr; } K = 0; FParse::Value(FCommandLine::Get(), TEXT("wcodd="), K); T0 = At; return;
	}
	if (K >= kOdds) { if (K < 99) { K = 99; CityNote(TEXT("ODDS done")); } return; }
	const FCityOddDef& Q = kCityOdds[K]; const ECityThing Kd = ECityThing(int(ECityThing::Sidestep) + K); auto Next = [&] { if (C->Things.IsValidIndex(Me) && C->Things[Me].Kind == Kd) C->Drop(Me); Me = -1; Mobs->Clear(); bCam = false; static int32 One = -1; FParse::Value(FCommandLine::Get(), TEXT("wcodd="), One); K = One >= 0 ? kOdds : K + 1; T0 = At; };
	if (Me < 0)
	{
		Mobs->Clear(); if (S < .3f) return; const FVector2D Hf = kCityThings[int(Kd)].Half; FVector2D Pt; float Yaw = 0; bool bOk = false; FString W;
		if (Q.bPlot) { for (auto& p : C->Plots) { Yaw = p.P.Y > 0 ? 90 : -90; if (C->CanPut(Kd, p.P, Yaw, -1, &W)) { Pt = p.P; bOk = true; break; } } FString W2; Is(TEXT("only on a plot"), !C->CanPut(Kd, FVector2D(-700, 1003), 90, -1, &W2), W2); }
		else { for (float X = -1400; X <= 1400 && !bOk; X += 50) for (float g : {1.f, -1.f}) { Pt = FVector2D(X, g * (C->Body().HalfW - Hf.X - 8)); Yaw = g * 90; if (C->CanPut(Kd, Pt, Yaw, -1, &W)) { bOk = true; break; } } FString W2; Is(TEXT("only at the rail"), !C->CanPut(Kd, FVector2D(Pt.X, Pt.Y * .8), Yaw, -1, &W2) && W2.Contains(TEXT("rail")), W2); }
		Is(TEXT("there is room for it"), bOk, W); if (!bOk) { ++K; T0 = At; return; } Me = C->Put(Kd, Pt, Yaw); auto& T = C->Things[Me]; T.N = AWCCity::OddCap(T); T.Pace = 1; S0 = 0; Best = 0; Low = 1; Slid = 0; bPart = false; T0 = At - .31f; H0 = 0; return;
	}
	auto& T = C->Things[Me]; auto& O = T.Odd; auto Out = [&](double X, double Y, double Z) { return F.Out(FVector(T.P + CityTurn(FVector2D(X, Y), T.Yaw), D + Z)); }; const float E = S - .3f; C->Tray[int(Round::Junk)] = 500;
	auto Crowd = [&](double X0, double X1, double Y, int32 n) { int32 g = 0; for (int32 i = 0; i < n * 12 && g < n; ++i) { const FVector2D A(Out(Rng.FRandRange(float(X0), float(X1)), Rng.FRandRange(float(-Y), float(Y)), 0)); if (Mobs->Open(A)) g += Mobs->Spawn(A, false); } return g; };
	const bool bNear = K < 3 || K == 11 || K == 13; const auto N = [&] { return bNear ? Crowd(330, 620, 220, 14) : K == 14 ? Crowd(500, 1300, 500, 16) : K >= 3 && K <= 5 ? Crowd(3500, 6500, 500, 26) : Crowd(1500, 3000, 700, 26); };
	if ((On(12) || On(22) || On(32)) && (bNear || K == 4 || K == 5 || K == 17)) Mobs->Clear(); if (On(.6f) || (E > 3 && Mobs->Alive() < 4 && E < 20)) S0 += N(); Best = FMath::Max(Best, O.A); Low = FMath::Min(Low, O.A);
	if (K == 14 && O.Mode == 1 && O.T < .1f) Lead = O.At; if (K == 16 && O.Mode == 1) { Lead = O.At; Cut = O.Dir; } if (K == 14) { int32 n = 0; for (int32 m = 0; m < AWCMobs::Max; ++m) n += Mobs->Lured(m); Slid = FMath::Max(Slid, n); } if (K == 12) Slid = FMath::Max(Slid, O.Mode); if (K == 13) Slid = FMath::Max(Slid, O.Mode); if (K == 10) for (auto& A : C->Air) Slid = FMath::Max(Slid, A.Leg);
	bCam = true; CineAt = E < 7 ? Out(bNear ? 620 : 420, -560, 300) : Out(-420, -520, 620); CineLook = (Out(E < 7 ? (bNear ? 200 : 0) : 900, E < 7 ? 0 : 260, E < 7 ? (bNear ? -40 : 170) : -100) - CineAt).Rotation(); CineFov = 62; const FString Nm = FString::Printf(TEXT("k%02d"), K); if (On(4.3f)) Snap(Nm + TEXT("_a")); if (On(9.3f)) Snap(Nm + TEXT("_b"));
	const bool bHit = T.Kills > 1 && T.Shot > 0; bool b = false; switch (K) { case 0: case 2: b = bHit; break; case 1: case 5: b = bHit && Best > .95f; break; case 10: b = T.Shot > 0 && Slid == 2; break; case 11: b = T.Shot > 4; break; case 12: case 13: b = Slid > 2; break; case 14: b = Slid > 2 && FVector::Dist2D(Lead, O.At) > 600; break; case 15: case 17: b = T.Mag > 0 && T.Shot > 0 && !O.Mode; break; case 16: b = T.Shot > 0 && O.T > 3.3f; break; default: b = bHit; }
	if (E > 11 && !bPart && Q.Cap) { bPart = true; Is(TEXT("says what it has"), C->OddSay(T).Len() > 12, C->OddSay(T)); }
	if ((b && E > 11.5f) || E > 45)
	{
		if (K == 16)
		{
			// Down the middle against along the edges.
			H0 = H1 = 0; const FVector2D V(-Cut.Y, Cut.X); for (int32 q = 4; q < 34; ++q) for (float w : {0.f, -260.f, 260.f}) { const FVector2D A = FVector2D(Lead) + Cut * q * 100 + V * w; (w ? H1 : H0) += Field->Raw(AWCField::IX(A.X), AWCField::IY(A.Y)) / (w ? 60 : 30); } b &= H1 > H0 * 1.6;
		}
		Is(Q.R == Round::Count ? TEXT("does its job") : TEXT("earns its keep"), b, FString::Printf(TEXT("%d shots, %d kills, mag %d, waiting %.0f, went %.2f, count %d of %d, walked %.0f m, ground %.0f, beside it %.0f, after %.0f s"), T.Shot, T.Kills, T.Mag, T.N, Best, Slid, S0, FVector::Dist2D(Lead, O.At) / 100, H0, H1, E));
		if (K == 0) { const double B0 = C->Bins[int(Round::R9mm)]; C->OddUse(T); Is(TEXT("takes slugs when asked"), T.R == Round::Slug && C->Bins[int(Round::R9mm)] >= B0 && AWCCity::OddCap(T) == 30); } Next();
	}
}
