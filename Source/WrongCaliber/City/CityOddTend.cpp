// What the eighteen do, once a frame each.
#include "City/CityOddParts.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityRigs.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCFx.h"
using namespace wc;

void AWCCity::Tend18(FCityThing& T, int32 i, float Dt, float Far)
{
	const int32 k = CityOddOf(T.Kind); const FCityOddDef& D = kCityOdds[k]; FCityOdd& O = T.Odd; const FCityFrame& F = Frame(); const float DZ = Body().DeckZ, Pow = (1 + .4f * Level[2]) * (Rare(9) ? 1.25f : 1.f); const int32 Cap = OddCap(T);
	T.Cool -= Dt; T.Think -= Dt; O.Cool2 -= Dt; O.Tick -= Dt; O.T += Dt; const bool bTick = O.Tick <= 0; if (bTick) O.Tick = .2f;
	const bool bSlug = T.R == Round::Slug; const float Blunt = float(kTurretDefs[int(bSlug ? Round::Slug : Round::R9mm)].damage), Forty = float(kTurretDefs[int(Round::R40mm)].damage), Fifty = float(kTurretDefs[int(Round::R50)].damage);

	// The gun's own axes: X out over the rail, Y along it, Z up from the deck.
	auto Norm = [](float A) { return float(FRotator::NormalizeAxis(A)); };
	auto Out = [&](const FVector& L) { return F.Out(FVector(T.P + CityTurn(FVector2D(L.X, L.Y), T.Yaw), DZ + L.Z)); };
	auto In = [&](const FVector& W) { const FVector L = F.In(W); const FVector2D q = CityTurn(FVector2D(L.X, L.Y) - T.P, -T.Yaw); return FVector(q.X, q.Y, L.Z - DZ); };
	auto YawTo = [&](const FVector& E, const FVector& P) { const FVector V = In(P) - E; return float(FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X))); };
	auto PitchTo = [&](const FVector& E, const FVector& P) { const FVector V = In(P) - E; return float(FMath::RadiansToDegrees(FMath::Atan2(V.Z, V.Size2D()))); };
	auto Turn = [&](float& A, float To, float Rate) { A = Norm(A + FMath::Clamp(Norm(To - A), -Rate * Dt, Rate * Dt)); return FMath::Abs(Norm(To - A)); };
	auto Load = [&] { const int32 n = FMath::Min(Cap - T.Mag, FMath::FloorToInt32(T.N)); if (n > 0) { T.Mag += n; T.N -= n; } return n > 0; };
	auto Mv = [&](int32 n, const FVector& Add, const FRotator& R) { if (T.Moves.IsValidIndex(n) && T.Moves[n]) T.Moves[n]->SetRelativeLocationAndRotation(CityOddParts(k)[n].At + Add, R); };
	auto Lit = [&](int32 n, bool bOn) { if (T.Moves.IsValidIndex(n) && T.Moves[n]) T.Moves[n]->SetVisibility(bOn, true); };
	// Where a head on a hinge has to look. It can look back under itself at the hull, which is where they climb.
	auto Hinge = [&](const FVector& E, const FVector& P, float Side, float& Yw, float& Pt) { const FVector V = In(P) - E; Yw = FMath::Clamp(float(FMath::RadiansToDegrees(FMath::Atan2(V.Y, FMath::Max(90., V.X)))), -Side, Side); Pt = FMath::Clamp(float(FMath::RadiansToDegrees(FMath::Atan2(V.Z, CityTurn(FVector2D(V.X, V.Y), -Yw).X))), -106.f, -8.f); };
	auto Tip = [&](const FVector& E, float Yw, float Pt, float Len) { return Out(E + FRotator(Pt, Yw, 0).RotateVector(FVector(Len, 0, 0))); };
	const FVector None = FVector::ZeroVector; const FRotator Flat = FRotator::ZeroRotator;

	// Somebody the far-sighted ones can see, inside the arc.
	auto Find = [&](const FVector& E, float Range, float Lo, float Hi) { const FVector W = Out(E); return Mobs->Find(W, Range, T.Seed, [&](const FVector& P) { const float p = PitchTo(E, P); return FMath::Abs(YawTo(E, P)) < D.Trav && p > Lo && p < Hi && ClearShot(W, P, i); }); };
	// Somebody close under the rail.
	auto Below = [&](const FVector& E, float Range, float Side)
	{
		const FVector W = Out(E); TArray<int32> No; for (int32 n = 0; n < 7; ++n) { const int32 m = Mobs->Nearest(W, Range, No); if (m < 0) break; const FVector L = In(Mobs->Chest(m)); if (L.X > 128 && L.Z < 40 && L.Y * Side > -60) return m; No.Add(m); } return -1;
	};
	// The thickest part of a crowd, out of fourteen guesses.
	auto Crowd = [&](const FVector& E, float Range, float R, int32& Best)
	{
		const FVector W = Out(E); FVector At = None; Best = 0; int32 Tried = 0; const int32 S0 = Rng.RandRange(0, AWCMobs::Max - 1);
		for (int32 q = 0; q < AWCMobs::Max && Tried < 14; ++q)
		{
			const int32 m = (S0 + q * 7) % AWCMobs::Max; if (!Mobs->Awake(m)) continue; const FVector P = Mobs->At(m); if (FVector::Dist2D(P, W) > Range || In(P).X < 500 || FMath::Abs(YawTo(E, P)) > D.Trav) continue;
			++Tried; int32 n = 0; for (int32 j = 0; j < AWCMobs::Max; ++j) n += Mobs->Live(j) && FVector::DistSquared2D(Mobs->At(j), P) < R * R; if (n > Best) { Best = n; At = P; }
		}
		return At;
	};
	auto Mouth = [&](int32 n, const FVector& L) { return T.Moves.IsValidIndex(n) && T.Moves[n] ? T.Moves[n]->GetComponentTransform().TransformPosition(L) : Out(FVector(0, 0, 300)); };
	auto Lob = [&](const FVector& A, const FVector& To, int32 K, float R, float Mult)
	{
		--T.Mag; ++T.Shot; ++ShotsFired; Noise(.5f); const float Dist = float(FVector::Dist2D(A, To)); T.Rest = 1;
		Launch(T, A, FVector(To.X, To.Y, Field->DriveAt(To.X, To.Y) + 20), K, Forty * Mult * Pow, R, FMath::Clamp(Dist / 2600, .7f, 2.6f), FMath::Clamp(Dist * .28f, 300.f, 1500.f));
	};

	if (Cap > 0 && k > 2 && k != 5) Load(); if (Cap > 0) T.bDry = T.Mag <= 0 && T.N < 1; T.Rest = FMath::Max(0., T.Rest - Dt * 3); const float Kick = float(T.Rest);
	switch (k)
	{
	case 0:
	{
		// Along the rail after a climber; back to the stop for more. Mode 1 is at the stop.
		constexpr float Stop = 120; const FVector E(232.8, O.A, 205); if (T.Think <= 0) { T.Think = .2f; T.Target = T.Mag > 0 && O.Mode == 0 ? Below(FVector(200, 0, 40), D.Range, 0) : -1; } const bool bT = Mobs->Live(T.Target);
		const float Want = T.Mag <= 0 || O.Mode ? Stop : bT ? float(FMath::Clamp(In(Mobs->Chest(T.Target)).Y, double(-Stop), double(Stop))) : O.A; O.A += FMath::Clamp(Want - O.A, -260 * Dt, 260 * Dt);
		if (T.Mag <= 0 && O.A > Stop - 2 && O.Mode == 0) { O.Mode = 1; O.B = 0; } if (O.Mode == 1 && T.N >= 1 && (O.B += Dt) > 1.3f) { Load(); O.Mode = 0; Fx->Play(TEXT("Purchase_Clunk"), 1, Out(E), .3f); }
		float Yw = 0, Pt = -14; if (bT) Hinge(E, Mobs->Chest(T.Target), 25, Yw, Pt); const float Off = Turn(T.Aim, Yw, 200) + Turn(T.Pitch, Pt, 220);
		if (bT && Off < 14 && T.Cool <= 0 && T.Mag > 0) { --T.Mag; T.Cool = bSlug ? .5f : .085f; OddShot(T, Tip(E, T.Aim, T.Pitch, 172), Mobs->Chest(T.Target) + Rng.VRand() * 7, Blunt * 1.3f * Pow, bSlug ? 4 : 1, 10, .05f, 2.5f); T.Rest = .5; }
		Mv(1, FVector(0, O.A, 0), Flat); Mv(2, FRotator(T.Pitch, T.Aim, 0).RotateVector(FVector(-6 * Kick, 0, 0)), FRotator(T.Pitch, T.Aim, 0)); if (FMath::Abs(O.A - O.Aim2) > .4f || O.Tgt2 < 0) { O.Aim2 = O.A; O.Tgt2 = 0; Bend(T, 3, FVector(-68, 170, 92), FVector(-68, 170, 190), FVector(-68, O.A, 200), FVector(-68, O.A, 122), 8.6f); } break;
	}
	case 1:
	{
		// Down when somebody is there, up when it is empty or bored. On a rope it can look any way it likes, the hull included.
		constexpr float Drop = 340; const float Arm = O.Aim2, Ax = 310 * FMath::Cos(FMath::DegreesToRadians(Arm)), Ay = 310 * FMath::Sin(FMath::DegreesToRadians(Arm)); const FVector E(Ax, Ay, 176 - Drop * O.A);
		if (T.Think <= 0) { T.Think = .2f; T.Target = T.Mag > 0 ? Below(FVector(260, 0, -210), D.Range, 0) : -1; } const bool bT = Mobs->Live(T.Target); if (bT) O.T = 0;
		const bool bDown = T.Mag > 0 && O.T < 4; const float Was = O.A; O.A = FMath::FInterpConstantTo(O.A, bDown ? 1.f : 0.f, Dt, bDown ? .8f : .5f); if ((Was <= 0) != (O.A <= 0) || (Was >= 1) != (O.A >= 1)) Fx->Play(TEXT("Purchase_Clunk"), 1, Out(E), .4f);
		if (O.A <= 0 && T.Mag < Cap && T.N >= 1 && (O.B += Dt) > 1.4f) { Load(); O.B = 0; }
		if (bT)
		{
			const FVector P = Mobs->Chest(T.Target); Turn(O.Aim2, FMath::Clamp(YawTo(FVector(-60, 0, 0), P) * .8f, -38.f, 38.f), 30); T.Pitch = FMath::FInterpTo(T.Pitch, FMath::Clamp(PitchTo(E, P), -88.f, 12.f), Dt, 9);
			if (Turn(T.Aim, YawTo(E, P), 260) < 12 && O.A > .95f && T.Cool <= 0 && T.Mag > 0)
			{
				--T.Mag; T.Cool = .42f; OddShot(T, Tip(E, T.Aim, T.Pitch, 82), P, Blunt * 1.1f * Pow, 4, 40, .14f, 4); TArray<int32> No{T.Target}; for (int32 n = 0; n < 3; ++n) { const int32 m = Mobs->Nearest(P, 220, No); if (m < 0) break; No.Add(m); T.Kills += Mobs->Damage(m, 45 * Pow, Out(E)); } T.Rest = 1;
			}
		}
		else { Turn(T.Aim, 0, 60); Turn(O.Aim2, 0, 15); T.Pitch = FMath::FInterpTo(T.Pitch, -18, Dt, 2); }
		const float Sway = FMath::Sin(float(Time) * 1.7f + T.Seed) * 3 * O.A; Mv(1, None, FRotator(0, O.Aim2, 0)); Mv(2, FVector(0, 0, -Drop * O.A), FRotator(Sway + Kick * 4, T.Aim - O.Aim2, Sway * .6f)); Mv(3, None, FRotator(T.Pitch, 0, 0)); Rope(T, 4, FVector(310, 0, 184), FVector(310, 0, 169 - Drop * O.A), 2.2f); break;
	}
	case 2:
	{
		// One feed, two minds.
		float* Yw[] = {&T.Aim, &O.Aim2}; float* Pt[] = {&T.Pitch, &O.Pitch2}; int32* Tg[] = {&T.Target, &O.Tgt2}; float* Cl[] = {&T.Cool, &O.Cool2}; if (T.Mag <= 0 && T.N >= 1 && (O.B += Dt) > 1.6f) { Load(); O.B = 0; } const bool bThink = T.Think <= 0; if (bThink) T.Think = .2f;
		for (int32 h = 0; h < 2; ++h)
		{
			const FVector E(232.8, h ? 130 : -130, 205); if (bThink) *Tg[h] = T.Mag > 0 ? Below(FVector(200, h ? 150 : -150, 40), D.Range, h ? 1.f : -1.f) : -1; const bool bT = Mobs->Live(*Tg[h]);
			float Y = h ? 18 : -18, Q = -14; if (bT) Hinge(E, Mobs->Chest(*Tg[h]), 32, Y, Q); if (Turn(*Yw[h], Y, 200) + Turn(*Pt[h], Q, 220) < 14 && bT && *Cl[h] <= 0 && T.Mag > 0) { --T.Mag; *Cl[h] = bSlug ? .7f : .12f; OddShot(T, Tip(E, *Yw[h], *Pt[h], 169), Mobs->Chest(*Tg[h]) + Rng.VRand() * 7, Blunt * 1.2f * Pow, bSlug ? 4 : 1, 10, .05f, 2.5f); }
			Mv(1 + h, None, FRotator(*Pt[h], *Yw[h], 0));
		}
		break;
	}
	case 3: case 4: case 5:
	{
		// The long ones. One waits until both eyes agree, one waits for a line, one goes up to look.
		const bool bUp = k == 5; const FVector Eye(0, 0, k == 3 ? 220 : k == 4 ? 295.5 : 393), E = bUp ? FVector(0, 0, 223 + 170 * O.A) : Eye; const float Lo = k == 4 ? -10 : k == 5 ? -20 : -13, Hi = k == 4 ? 12 : 25, Range = D.Range * (Far > 1.2f ? 1.1f : 1);
		if (T.Think <= 0 || !Mobs->Live(T.Target))
		{
			T.Think = .3f; const int32 Was = T.Target; const bool bKeep = Mobs->Live(Was) && FMath::Abs(YawTo(E, Mobs->Chest(Was))) < D.Trav && PitchTo(Eye, Mobs->Chest(Was)) > Lo && ClearShot(Out(Eye), Mobs->Chest(Was), i); if (!bKeep) T.Target = T.Mag > 0 ? Find(Eye, Range, Lo, Hi) : -1; if (T.Target != Was) O.B = 0;
			FVector Fp; const FVector W = Out(Eye); T.bFoe = T.Mag > 0 && Rigs && Rigs->Foe(T.Seed, Fp) && FVector::Dist(Fp, W) < Range && FMath::Abs(YawTo(Eye, Fp)) < D.Trav && ClearShot(W, Fp, i, Rigs->FoeWall());
		}
		FVector P; const bool bFoe = T.bFoe && Rigs && Rigs->Foe(T.Seed, P), bT = bFoe || Mobs->Live(T.Target); if (bT && !bFoe) P = Mobs->Chest(T.Target);
		if (bUp)
		{
			if (bT) O.T = 0; const bool bRise = T.Mag > 0 && (bT || (O.A > 0 && O.T < 2)); O.A = FMath::FInterpConstantTo(O.A, bRise ? 1.f : 0.f, Dt, bRise ? .7f : .9f);
			if (O.A <= 0 && T.Mag < Cap && T.N >= 1 && (O.B += Dt) > 2) { Load(); O.B = 0; Fx->Play(TEXT("Purchase_Clunk"), 1, Out(E), .4f); }
		}
		if (bT)
		{
			T.Pitch = FMath::FInterpTo(T.Pitch, PitchTo(E, P), Dt, 7); const float Off = Turn(T.Aim, FMath::Clamp(YawTo(E, P), -D.Trav, D.Trav), k == 4 ? 12 : 70); T.Pitch = FMath::Clamp(T.Pitch, Lo, Hi); if (k == 3 && Off < 3) O.B = FMath::Min(2.4f, O.B + Dt); const FVector W = Tip(E, T.Aim, T.Pitch, k == 3 ? 319 : k == 4 ? 240 : 300);
			if (Off < 2.5f && T.Mag > 0 && T.Cool <= 0 && (k == 3 ? O.B > .8f : k == 4 ? bFoe || O.T > 5 || Mobs->CountRay(W, (P - W).GetSafeNormal(), 34, Range) >= 2 : O.A >= 1))
			{
				--T.Mag; if (k == 4) O.T = 0; T.Rest = 1; const float Dm = Fifty * Pow * (k == 3 ? 1.6f + 1.4f * FMath::Min(O.B, 2.f) : k == 4 ? 5.f : 3.f); T.Cool = k == 3 ? 1.5f : k == 4 ? 2.1f : .85f; if (k == 3) O.B *= .4f;
				if (bFoe) { Fx->Tracer(W, P, FLinearColor(1, .6f, .3f), 5); Fx->Flash(W, (P - W).GetSafeNormal(), 1.2f, true); Fx->Play(TEXT("Heavy_50"), 4, W, .5f, .035f, 9000); Rigs->Shot(AWCRigs::Pirate, Dm, P); ++T.Shot; ++ShotsFired; Noise(.12f); }
				else OddShot(T, W, P, Dm, k == 4 ? 24 : k == 3 ? 8 : 6, k == 4 ? 26 : 8, .12f, 5);
			}
		}
		else { Turn(T.Aim, 0, 20); T.Pitch = FMath::FInterpTo(T.Pitch, 0, Dt, 2); }
		if (k == 3) { const float Toe = 3 * FMath::Min(1.f, O.B); Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(T.Pitch, 0, 0)); Mv(3, FVector(-12 * Kick, 0, 0), Flat); Mv(4, None, FRotator(0, Toe, 0)); Mv(5, None, FRotator(0, -Toe, 0)); }
		else if (k == 4) { Mv(1, None, FRotator(T.Pitch, T.Aim, 0)); Mv(2, FVector(-9 * Kick, 0, 0), Flat); }
		else { const float h = 32 + 170 * O.A, a = float(FMath::RadiansToDegrees(FMath::Asin(h / 210))); Mv(1, FVector(0, 0, h / 2), FRotator(a, 0, 0)); Mv(2, FVector(0, 0, h / 2), FRotator(-a, 0, 0)); Mv(3, FVector(0, 0, 170 * O.A), Flat); Mv(4, None, FRotator(T.Pitch, T.Aim, 0)); Mv(5, FVector(-15 * Kick, 0, 0), Flat); }
		break;
	}
	case 6:
	{
		// It picks a place in the world, not on the ship. The arc turns under it as you drive by.
		const FVector E(0, 0, 260); if (O.Mode && (FVector::Dist2D(O.At, Out(E)) > D.Range || FMath::Abs(YawTo(E, O.At)) > D.Trav || In(O.At).X < 400)) O.Mode = 0;
		if (T.Think <= 0)
		{
			T.Think = .5f; if (O.Mode) { TArray<int32> No; if (Mobs->Nearest(O.At + FVector(0, 0, 90), 480, No) >= 0) O.T = 0; else if (O.T > 6) O.Mode = 0; }
			if (!O.Mode || O.bAsk) { int32 n = 0; const FVector P = Crowd(E, D.Range, 420, n); if (n) { O.At = P; O.Mode = 1; O.T = 0; } O.bAsk = false; }
		}
		if (O.Mode)
		{
			const float Off = Turn(T.Aim, YawTo(E, O.At), 40); T.Pitch = FMath::FInterpTo(T.Pitch, 76 - 34 * FMath::Clamp(float(FVector::Dist2D(O.At, Out(E))) / D.Range, 0.f, 1.f), Dt, 3); if (Off < 4 && T.Cool <= 0 && T.Mag > 0 && O.T < .6f) { T.Cool = 2.6f; Lob(Mouth(2, FVector(214, 0, 0)), O.At, 0, 400, 1.6f); }
		}
		Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, FVector(0, 0, -14 * Kick), FRotator(T.Pitch, 0, 0)); Mv(3, None, FRotator(T.Pitch, 0, 0)); break;
	}
	case 7:
	{
		const FVector E(0, 0, 300); if (T.Think <= 0) { T.Think = .6f; int32 n = 0; const FVector P = Crowd(E, D.Range, 420, n); O.Mode = n > 0; if (n) O.At = P; }
		if (O.Mode && Turn(T.Aim, YawTo(E, O.At), 30) < 3 && T.Cool <= 0 && T.Mag > 0 && O.A <= 0) { T.Cool = 3.2f; O.A = 1; O.Tgt2 = 1; }
		// Up all at once, down slowly. It lets go a little before the top.
		O.A = FMath::Max(0.f, O.A - Dt * .5f); const float s = O.A > .92f ? (1 - O.A) * 12.5f : O.A / .92f, p = 19 + 49 * s; Mv(0, None, FRotator(0, T.Aim, 0)); Mv(1, None, FRotator(p, 0, 0)); Mv(2, None, FRotator(-p, 0, 0));
		Rope(T, 3, FVector(141, 0, 129), CityOddParts(k)[1].At + FRotator(p, 0, 0).RotateVector(FVector(188, 0, -27)), 2); if (O.Tgt2 == 1 && O.A < .94f) { O.Tgt2 = 0; if (T.Mag > 0) Lob(Mouth(1, FVector(315, 0, 0)), O.At, 1, 380, 1.5f); } break;
	}
	case 8:
	{
		// Both ends of the swing are looked at. The fuller one gets it.
		const FVector E(0, 0, 330); O.B = FMath::Fmod(O.B + Dt * 1.9f, 2 * PI); const float s = FMath::Sin(O.B); if (T.Think <= 0) { T.Think = .5f; int32 n = 0; const FVector P = Crowd(E, D.Range, 520, n); O.Mode = n; if (n) O.At = P; }
		if (O.Mode && T.Mag > 0 && T.Cool <= 0 && FMath::Abs(s) > .93f)
		{
			const FVector2D V = FVector2D(O.At - Out(E)).GetSafeNormal(), S = FVector2D(-V.Y, V.X) * (s > 0 ? 260 : -260); auto Num = [&](const FVector2D& P) { int32 n = 0; for (int32 m = 0; m < AWCMobs::Max; ++m) n += Mobs->Live(m) && FVector2D::DistSquared(FVector2D(Mobs->At(m)), P) < 480. * 480; return n; };
			const FVector2D A = FVector2D(O.At) + S; if (const int32 a = Num(A); a > 0 && a >= Num(FVector2D(O.At) - S)) { T.Cool = 1.4f; Lob(Mouth(2, FVector(103, 0, 0)), FVector(A, 0), 0, 480, 1.9f); }
		}
		Mv(1, None, FRotator(0, 0, -s * 26)); Mv(2, None, FRotator(40, 0, 0)); break;
	}
	case 9:
	{
		const FVector E(0, 0, 323); if (T.Think <= 0 || !Mobs->Live(T.Target)) { T.Think = .25f; T.Target = T.Mag > 0 ? Find(E, D.Range, -40, 12) : -1; } const bool bT = Mobs->Live(T.Target); if (bT)
		{
			const FVector P = Mobs->Chest(T.Target); T.Pitch = FMath::FInterpTo(T.Pitch, PitchTo(E, P), Dt, 8); if (Turn(T.Aim, YawTo(E, P), 160) < 5 && T.Cool <= 0 && T.Mag > 0)
			{
				--T.Mag; T.Cool = .14f; OddShot(T, Mouth(1, FVector(122, 0, 0)), P, 24 * Pow, 1, 8, .03f, 1.8f); TArray<int32> No{T.Target}; if (const int32 m = Mobs->Nearest(P, 650, No); m >= 0) { Fx->Tracer(P, Mobs->Chest(m), FLinearColor(1, .8f, .35f), 1.8f); T.Kills += Mobs->Damage(m, 24 * Pow, P); }
			}
		}
		O.Aim2 = FMath::Fmod(O.Aim2 + Dt * (bT && T.Mag > 0 ? 900 : 40), 360.f); Mv(1, None, FRotator(FMath::Clamp(T.Pitch, -40.f, 12.f), T.Aim, 0)); Mv(2, None, FRotator(-O.Aim2, 0, 0)); Mv(3, None, FRotator(-O.Aim2, 0, 0)); break;
	}
	case 10:
	{
		// Save up, press, tip.
		const FVector E(186, 0, 272); const float Full = FMath::Clamp(float(T.Mag) / Cap, 0.f, 1.f);
		if (T.Think <= 0 && Full >= 1 && !O.Mode) { T.Think = .7f; int32 n = 0; const FVector P = Crowd(E, D.Range, 450, n); if (n >= 2 || (n && O.bAsk)) { O.At = P; O.Mode = 1; O.B = 0; O.bAsk = false; Fx->Play(TEXT("Wall_Hit"), 3, Out(E), .6f, .1f, 5000); } }
		if (O.Mode == 1 && (O.B += Dt * 1.3f) >= 1)
		{
			const FVector W = Out(E); const FVector2D V = FVector2D(O.At - W).GetSafeNormal(), To = FVector2D(O.At) - V * FMath::Min(350., FVector::Dist2D(O.At, W) * .3); T.Mag = 0; ++T.Shot; Noise(1.2f); Launch(T, W, FVector(To, Field->DriveAt(To.X, To.Y) + 50), 2, 260 * Pow, 190, 1.1f, 380); O.Mode = 2;
		}
		else if (O.Mode == 2 && (O.B -= Dt * .6f) <= 0) O.Mode = 0;
		const float b = O.Mode ? FMath::Clamp(O.B, 0.f, 1.f) : 0; Mv(1, FVector(0, 0, -110 * FMath::Square(Full) * (1 - b)), Flat); Mv(2, None, FRotator(-58 * b, 0, 0)); Lit(3, Full >= 1); break;
	}
	case 11:
	{
		const FVector E(0, 0, 236); if (bTick)
		{
			TArray<int32> C; for (int32 m = 0; m < AWCMobs::Max; ++m) if (Mobs->Live(m)) { const FVector L = In(Mobs->Chest(m)); if (L.X > 190 && L.X < D.Range && FMath::Abs(L.Y) < 120 + L.X * .75) C.Add(m); }
			O.Mode = T.Mag >= 8 && (O.Mode ? C.Num() > 0 : C.Num() >= (O.bAsk ? 1 : 3) && T.Mag >= Cap / 2); if (C.Num()) O.At = Mobs->Chest(C[0]);
			if (O.Mode)
			{
				O.bAsk = false; T.Mag -= 8; Noise(1.4f); ++T.Shot; const FVector W = Mouth(3, FVector(150, 0, -76)); const FVector2D V = CityTurn(FVector2D(1, 0), T.Yaw + F.Yaw); for (int32 n = 0; n < C.Num() && n < 24; ++n) { Mobs->LetGo(C[n]); Mobs->Shove(C[n], V, 70); T.Kills += Mobs->Damage(C[n], 7 * Pow, W); }
				for (int32 n = 0; n < 9; ++n) Fx->Puff(W + FVector(CityTurn(FVector2D(0, Rng.FRandRange(-100.f, 100.f)), T.Yaw + F.Yaw), 0), FVector(CityTurn(V, Rng.FRandRange(-26.f, 26.f)) * Rng.FRandRange(700.f, 1300.f), Rng.FRandRange(-260.f, 60.f)), 26, .9f, FLinearColor(.75f, .55f, .2f, .6f)); Fx->Play(TEXT("Rounds_Pour"), 4, W, .6f, .15f, 7000);
			}
		}
		if (O.Mode) Turn(T.Aim, FMath::Clamp(YawTo(E, O.At), -45.f, 45.f), 60); O.Pitch2 = FMath::FInterpTo(O.Pitch2, O.Mode ? 1400.f : 30.f, Dt, 2); O.Aim2 = FMath::Fmod(O.Aim2 + O.Pitch2 * Dt, 360.f); Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(0, 0, O.Aim2)); break;
	}
	case 12:
	{
		const float Ar = FMath::DegreesToRadians(T.Aim); const FVector E(45 + 177 * FMath::Cos(Ar), 177 * FMath::Sin(Ar), 273); if (T.Think <= 0 || !Mobs->Live(T.Target)) { T.Think = Mobs->Live(T.Target) ? 1.6f : .4f; T.Target = Find(FVector(150, 0, 273), D.Range, -62, 28); }
		if (Mobs->Live(T.Target)) { const FVector P = Mobs->Chest(T.Target); Turn(T.Aim, FMath::Clamp(YawTo(FVector(45, 0, 273), P), -80.f, 80.f), 45); T.Pitch = FMath::FInterpTo(T.Pitch, FMath::Clamp(PitchTo(E, P), -62.f, 28.f), Dt, 3); }
		if (bTick) { const FVector W = Out(E); int32 n = 0; for (int32 m = 0; m < AWCMobs::Max && n < 30; ++m) if (Mobs->Awake(m)) { const FVector P = Mobs->Chest(m); if (FVector::DistSquared(P, W) < D.Range * D.Range && FMath::Abs(Norm(YawTo(E, P) - T.Aim)) < 7) { Mobs->Tag(m, 2.6f, 1); ++n; } } O.Mode = n; }
		Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(T.Pitch, 0, 0)); const FVector La = CityOddParts(k)[2].At + FRotator(T.Pitch, 0, 0).RotateVector(FVector(-72, 40, -29)); if (FMath::Abs(T.Pitch - O.Pitch2) > .3f || O.Tgt2 < 0) { O.Pitch2 = T.Pitch; O.Tgt2 = 0; Bend(T, 5, FVector(-11, 57, 34), FVector(-60, 64, 60), La + FVector(-50, 6, -20), La, 3.5f); } break;
	}
	case 13:
	{
		const float Sweep = FMath::Sin(float(Time) * 1.3f + T.Seed); if (bTick)
		{
			int32 n = 0; for (int32 m = 0; m < AWCMobs::Max; ++m) if (Mobs->Live(m)) { const FVector L = In(Mobs->Chest(m)); if (L.X > 120 && L.X < D.Range && FMath::Abs(L.Y) < 420 && L.Z < 20) { Mobs->Slow(m, .9f, .3f); if (Rng.FRand() < .05f) Mobs->LetGo(m); ++n; } } O.Mode = n;
			if (n) for (int32 q = 0; q < 9; ++q) Fx->Puff(Out(FVector(q & 1 ? 280 : 236, Rng.FRandRange(-90.f, 90.f), 160)), F.DirOut(FVector(CityTurn(FVector2D(Rng.FRandRange(0.f, 140.f), Rng.FRandRange(-60.f, 60.f)), T.Yaw), -260)), 24, .9f, FLinearColor(.8f, .9f, .9f, .6f));
		}
		O.A = FMath::FInterpTo(O.A, O.Mode ? 1.f : 0.f, Dt, 2); Mv(1, None, FRotator(0, Sweep * 9 * O.A, 0)); Mv(2, None, FRotator(O.A * 170, 0, 0)); if (O.Tgt2 < 0) { O.Tgt2 = 0; Bend(T, 3, FVector(20, -53, 172), FVector(20, -53, 235), FVector(8, -8, 205), FVector(51.4, 0, 186), 4.4f); } break;
	}
	case 14:
	{
		// Fourteen seconds of names. The voice walks away from the ship and they walk after it.
		if (O.Mode == 0 && T.Think <= 0)
		{
			T.Think = .5f; int32 n = 0; const FVector C = Out(FVector(900, 0, -350)); for (int32 m = 0; m < AWCMobs::Max; ++m) n += Mobs->OnFoot(m) && Mobs->Awake(m) && FVector::DistSquared2D(Mobs->At(m), C) < 900. * 900;
			if (n >= 4 || (O.bAsk && n)) { O.Mode = 1; O.T = 0; O.B = 0; O.At = C; O.Dir = CityTurn(FVector2D(1, 0), T.Yaw + F.Yaw); ++T.Shot; Fx->Play(TEXT("Terminal_On"), 1, Out(FVector(0, 0, 360)), .5f); } O.bAsk = false;
		}
		if (O.Mode == 1)
		{
			const FVector2D P = FVector2D(O.At) + O.Dir * 150 * Dt; O.At = FVector(P, Field->DriveAt(P.X, P.Y)); if ((O.B -= Dt) <= 0) { O.B = .7f; Mobs->Lure(O.At, 1.1f, 24); Fx->Beam(O.At + FVector(0, 0, 20), O.At + FVector(0, 0, 190), FLinearColor(1, .65f, .25f) * .5f, 4, .5f); }
			Turn(T.Aim, YawTo(FVector(0, 0, 360), O.At), 90); if (O.T > 14) { O.Mode = 2; O.T = 0; }
		}
		else if (O.Mode == 2 && O.T > 9) O.Mode = 0;
		O.Aim2 = FMath::Fmod(O.Aim2 + Dt * (O.Mode == 1 ? 160 : O.Mode == 2 ? -900 : 0), 360.f); Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(O.Aim2, 0, 0)); Mv(3, None, FRotator(O.Aim2, 0, 0)); if (O.Tgt2 < 0) { O.Tgt2 = 0; Bend(T, 5, FVector(-58.4, 49, 168), FVector(-105, 45, 185), FVector(-90, 8, 250), FVector(-43.4, 0, 254), 3); } Lit(4, O.Mode == 1 && FMath::Fmod(O.T, 1.f) < .6f); break;
	}
	case 15: case 16: case 17:
	{
		// One of each in the country, and a long wait for it to come round again.
		const FVector E = k == 16 ? FVector(180, 0, 231) : FVector(127, 0, 320), W = k == 17 ? Mouth(2, FVector(127, 0, 0)) : Out(E), Ahead = F.DirOut(FVector(CityTurn(FVector2D(1, 0), T.Yaw), 0)); if (O.Mode == 0) T.Pace = FMath::Min(1.f, T.Pace + Dt / (k == 15 ? 40.f : k == 16 ? 50.f : 32.f));
		auto InView = [&](int32 m) { if (!Mobs->Awake(m)) return false; const FVector P = Mobs->Chest(m); return FVector::DistSquared2D(P, W) < D.Range * D.Range && (k == 15 || In(P).X > 150) && FMath::Abs(YawTo(E, P)) <= D.Trav && (k != 17 || ClearShot(W, P, i)); };
		// Look where they are, whether or not there is anything to say to them yet.
		if (O.Mode == 0 && O.Cool2 <= 0) { O.Cool2 = 1; int32 n = 0; const FVector P = Crowd(E, D.Range, 500, n); if (n) O.Dir = FVector2D(P); O.Leg = n > 0; }
		if (O.Leg && O.Mode == 0) { const FVector P(O.Dir, W.Z - 400); Turn(T.Aim, FMath::Clamp(YawTo(FVector(0, 0, 330), P), k == 16 ? -38.f : -50.f, k == 16 ? 38.f : 50.f), 14); T.Pitch = FMath::FInterpTo(T.Pitch, k == 17 ? FMath::Clamp(PitchTo(FVector(0, 0, 330), P), -30.f, 10.f) : 0.f, Dt, 1); }
		if (O.Mode == 0 && T.Pace >= 1 && T.Think <= 0)
		{
			T.Think = .5f; int32 n = 0; if (k == 16) { const FVector P = Crowd(E, D.Range, 520, n); if (n) O.At = P; }
			else { O.Who.Reset(); O.Was.Reset(); for (int32 m = 0; m < AWCMobs::Max && O.Who.Num() < 160; ++m) if (InView(m) && (k == 17 || Mobs->OnFoot(m))) { O.Who.Add(m); O.Was.Add(Mobs->At(m)); } n = O.Who.Num(); }
			if (n >= (k == 16 ? 6 : 10) || (O.bAsk && n))
			{
				O.Mode = 1; O.T = 0; O.B = 0; T.Pace = 0; ++T.Shot; Fx->Play(k == 16 ? TEXT("Wall_Breach") : TEXT("Unlock_Chime"), 1, W, .7f, .1f, 9000); if (k == 17) Fx->Flash(W, Ahead, 5, true);
				if (k == 16) { O.Dir = FVector2D(O.At - W).GetSafeNormal(); O.At = FVector(FVector2D(W) + O.Dir * 260, 0); }
			}
			O.bAsk = false;
		}
		if (k == 15 && O.Mode == 1 && O.T > 7)
		{
			// Back where they were. What has happened to them since stays happened.
			int32 n = 0; for (int32 q = 0; q < O.Who.Num(); ++q) if (const int32 m = O.Who[q]; Mobs->OnFoot(m) && F.In(O.Was[q]).Size2D() > F.In(Mobs->At(m)).Size2D())
			{
				const FVector A = Mobs->At(m); Mobs->PutBack(m, FVector2D(O.Was[q])); if (++n < 26) Fx->Beam(A + FVector(0, 0, 90), O.Was[q] + FVector(0, 0, 90), FLinearColor(.6f, 1, .9f), 3, .35f);
			}
			T.Mag = n; O.Mode = 0; Fx->Play(TEXT("Lift_Arrive"), 1, W, .7f);
		}
		if (k == 16 && O.Mode == 1)
		{
			// A trough, from the hull outwards. What was in it lies along both edges.
			const FVector2D S(-O.Dir.Y, O.Dir.X); while (O.B < O.T * 1700 && O.B < 3900)
			{
				const FVector2D C = FVector2D(O.At) + O.Dir * O.B; O.B += 100; double Got = 0;
				for (float s = -150; s <= 150; s += 100) { const FVector2D Q = C + S * s; const int32 x = AWCField::IX(Q.X), y = AWCField::IY(Q.Y); if (Field->In(x, y)) Got += Field->Take(x, y, Field->Raw(x, y) * .75f, nullptr); }
				for (float s : {-260.f, 260.f}) { const FVector2D Q = C + S * s; const int32 x = AWCField::IX(Q.X), y = AWCField::IY(Q.Y); if (Field->In(x, y)) Field->Pour(x, y, float(Got / 2)); }
				if (int32(O.B) % 300 == 0) { Fx->Dust(FVector(C, Field->DriveAt(C.X, C.Y)), 220); const int32 x = AWCField::IX(C.X), y = AWCField::IY(C.Y); Field->Settle(x - 4, y - 4, x + 4, y + 4); }
				for (int32 m = 0; m < AWCMobs::Max; ++m) if (Mobs->Live(m)) if (const FVector2D V = FVector2D(Mobs->At(m)) - C; FMath::Abs(V | O.Dir) < 60 && FMath::Abs(V | S) < 230) { Mobs->Shove(m, S * ((V | S) < 0 ? -1 : 1), 330); Mobs->Slow(m, 3, .4f); T.Kills += Mobs->Damage(m, 70 * Pow, W); }
			}
			if (O.T > 3.2f) O.Mode = 0;
		}
		if (k == 17 && O.Mode == 1 && O.T > 2.4f)
		{
			Fx->Flash(W, Ahead, 5, true); Fx->Play(TEXT("Unlock_Chime"), 1, W, .8f); int32 n = 0; for (int32 q = 0; q < O.Who.Num(); ++q)
			{
				// Two metres and a half in two and a half seconds is a shuffle. Anything faster is a blur, and lives.
				const int32 m = O.Who[q]; if (!InView(m) || FVector::Dist2D(Mobs->At(m), O.Was[q]) > 340) continue; const FVector P = Mobs->Chest(m); T.Kills += Mobs->Damage(m, 900 * Pow, W); if (++n < 30) Fx->Puff(P, FVector(0, 0, 60), 60, .7f, FLinearColor(1, 1, 1, .7f));
			}
			T.Mag = n; O.Mode = 0;
		}
		if (k == 15) { Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(0, 0, -90 + (O.Mode ? O.T / 7 * 360 : -T.Pace * 360))); Mv(3, None, FRotator(0, 0, FMath::Sin(float(Time) * 2.2f) * 9)); }
		else if (k == 16)
		{
			const float b = O.Mode ? FMath::Sin(O.T * 5) * 24 * FMath::Exp(-O.T * .8f) : 0; Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(b, 0, 0)); Mv(3, None, FRotator(-1.75f * b, 0, 0));
			if (O.Mode || O.Tgt2 < 0) { O.Tgt2 = 0; for (int32 q = 0; q < 2; ++q) { const float g = q ? 1 : -1; Rope(T, 5 + q, FVector(252, 36 * g, 248), FVector(180, 0, 230) + FRotator(b, 0, 0).RotateVector(FVector(60, 58 * g, -77.7)), 2.4f); } }
		}
		else
		{
			const float t = O.Mode ? FMath::Min(1.f, O.T * 3) : 0; Mv(1, None, FRotator(0, T.Aim, 0)); Mv(2, None, FRotator(T.Pitch, 0, 0)); Mv(3, FVector(4 * t, 0, 0), FRotator(0, 0, 45 * t));
			if (O.Tgt2 < 0 || FMath::Abs(O.Pitch2 - T.Pitch) > .3f) { O.Tgt2 = 0; O.Pitch2 = T.Pitch; for (int32 q = 0; q < 2; ++q) { const float g = q ? 1 : -1; auto Cm = [&](double X, double Y, double Z) { return FVector(0, 0, 213) + FRotator(T.Pitch, 0, 0).RotateVector(FVector(X, Y * g, Z)); }; Bend(T, 5 + 4 * q, FVector(-140, 147 * g, 184), FVector(-140, 145 * g, 290), Cm(-150, 125, 90), Cm(-112, 76.2, 33), 3.4f); } }
		}
		Lit(4, T.Pace >= 1 || O.Mode); break;
	}
	default: break;
	}
}
