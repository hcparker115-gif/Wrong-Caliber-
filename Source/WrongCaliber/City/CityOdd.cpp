// Eighteen guns with a job each. Six of them never hurt anybody. Drawn by GPT in Docs/GUNS2-GPT.md, built after Docs/GUNS18-KIT.md.
// This file: what they are, what they are made of, how they are fed, and what they throw. What they do is in CityOddTend.cpp.
#include "City/CityOdd.h"
#include "City/CityOddParts.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityRigs.h"
#include "Components/SplineMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
using namespace wc;

const FCityOddDef kCityOdds[kOdds] = {
	{TEXT("GN_Sidestep"), Round::R9mm, 180, 1150, 90, 850, 2500, false, TEXT("Runs along its rail after whoever is climbing. Has to go home to load. 9 mm, or slugs if you ask")},
	{TEXT("GN_Overboard"), Round::Slug, 24, 800, 60, 1100, 3500, false, TEXT("A pod on a rope. Goes over the side and clears what the deck cannot see. Slugs")},
	{TEXT("GN_Bookends"), Round::R9mm, 240, 1200, 80, 1500, 5000, false, TEXT("Two heads on one feed, one for each end of the queue. 9 mm or slugs")},
	{TEXT("GN_Parallax"), Round::R50, 16, 20000, 52, 2400, 9000, false, TEXT("Two eyes. The longer they agree, the harder it hits. .50, two hundred metres")},
	{TEXT("GN_Keel"), Round::R50, 12, 20000, 9, 2900, 12000, true, TEXT("Bolted to the ship and aimed with the ship. Goes through everyone in the line. .50")},
	{TEXT("GN_HighWindow"), Round::R50, 8, 20000, 35, 2600, 10000, false, TEXT("Goes up for a look over whatever is in the way, comes down to load. .50")},
	{TEXT("GN_Bookmark"), Round::R40mm, 20, 9000, 65, 3400, 14000, true, TEXT("Picks a spot and keeps it while you drive past. 40 mm")},
	{TEXT("GN_Fling"), Round::R40mm, 12, 7000, 24, 2900, 13000, true, TEXT("A big spoon. What it throws bounces once. 40 mm")},
	{TEXT("GN_PlumbLine"), Round::R40mm, 16, 8000, 38, 3800, 16000, true, TEXT("Swings. Fires at whichever end of the swing has more of them. 40 mm")},
	{TEXT("GN_SmallChange"), Round::Junk, 120, 3800, 55, 1900, 6000, true, TEXT("Spends junk brass one piece at a time, and each piece twice")},
	{TEXT("GN_BaleOut"), Round::Junk, 240, 3600, 40, 2200, 8000, true, TEXT("Presses junk into a cube and rolls it down the street. The cube stays there for a while")},
	{TEXT("GN_Confetti"), Round::Junk, 160, 1500, 45, 1700, 5500, true, TEXT("Blows shredded brass. Nobody keeps climbing in that")},
	{TEXT("GN_ChalkLight"), Round::Count, 0, 6500, 80, 900, 4000, false, TEXT("Hurts nobody. Whoever it lights up is shot first, and armour does not count")},
	{TEXT("GN_SlowLane"), Round::Count, 0, 950, 40, 1000, 4500, false, TEXT("Hurts nobody. Wets a strip beside the hull. They walk slowly on it and cannot climb out of it")},
	{TEXT("GN_RollCall"), Round::Count, 0, 2800, 95, 1200, 5000, false, TEXT("Hurts nobody. Reads out names and walks the queue away from the ship. Then it has to rewind")},
	{TEXT("GN_SecondHand"), Round::Count, 0, 3800, 180, 0, 0, true, TEXT("Remembers where everybody stood, and puts them back there")},
	{TEXT("GN_LowTide"), Round::Count, 0, 4200, 38, 0, 0, true, TEXT("Rings once, and the ammunition gets out of the way, with everybody in it")},
	{TEXT("GN_Negative"), Round::Count, 0, 4200, 58, 0, 0, true, TEXT("Takes two pictures. Whoever is in the same place in both of them has a problem")}};

// Pivots, from the kit. The first part of each is bolted down.
const TArray<FCityOddPart>& CityOddParts(int32 k)
{
	static const TArray<FCityOddPart> P[kOdds] = {
		{{TEXT("_Rail"), -1, {0, 0, 0}}, {TEXT("_Cart"), -1, {0, 0, 0}}, {TEXT("_Head"), 1, {232.8, 0, 205}}, {TEXT("*Hose"), -1, {0, 0, 0}}, {TEXT("*Hose"), -1, {0, 0, 0}}, {TEXT("*Hose"), -1, {0, 0, 0}}, {TEXT("*Hose"), -1, {0, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Arm"), 0, {0, 0, 106}}, {TEXT("_Pod"), 1, {310, 0, 169}}, {TEXT("_Head"), 2, {0, 0, -99}}, {TEXT("*Rope"), 1, {0, 0, 0}}},
		{{TEXT("_Bridge"), -1, {0, 0, 0}}, {TEXT("_Head_L"), 0, {232.8, -130, 205}}, {TEXT("_Head_R"), 0, {232.8, 130, 205}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Yoke"), 0, {0, 0, 118}}, {TEXT("_Gun"), 1, {0, 0, 102}}, {TEXT("_Barrel"), 2, {201, 0, 0}}, {TEXT("_Eyes"), 2, {0, -39, 93.25}}, {TEXT("_Eyes"), 2, {0, 39, 93.25}}, {TEXT("_Eyes_Lens"), 4, {42, 0, 0}}, {TEXT("_Eyes_Lens"), 5, {42, 0, 0}}},
		{{TEXT("_Frame"), -1, {0, 0, 0}}, {TEXT("_Gun"), 0, {0, 0, 295.5}}, {TEXT("_Barrel"), 1, {178, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Scissor_A"), 0, {0, 0, 80}}, {TEXT("_Scissor_B"), 0, {0, 0, 80}}, {TEXT("_Table"), 0, {0, 0, 112}}, {TEXT("_Gun"), 3, {0, 0, 111}}, {TEXT("_Barrel"), 4, {198, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Sector"), 0, {0, 0, 99}}, {TEXT("_Tube"), 1, {0, 0, 161}}, {TEXT("_Pointer"), 1, {0, 117, 161}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Spoon"), 0, {-48, 0, 158}}, {TEXT("_Weight"), 1, {-91, 0, 0}}, {TEXT("*Rope"), 0, {0, 0, 0}}},
		{{TEXT("_Frame"), -1, {0, 0, 0}}, {TEXT("_Swing"), 0, {0, 0, 378}}, {TEXT("_Tube"), 1, {122, 0, -111}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Head"), 0, {0, 0, 323}}, {TEXT("_Wheel_L"), 1, {0, -48, 0}}, {TEXT("_Wheel_R"), 1, {0, 48, 0}}},
		{{TEXT("_Press"), -1, {0, 0, 0}}, {TEXT("_Ram"), 0, {-53, 0, 298}}, {TEXT("_Skip"), 0, {158, 0, 180}}, {TEXT("_Bale"), 2, {-63, 0, 72}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Head"), 0, {0, 0, 173}}, {TEXT("_Fan"), 1, {-77, 0, 139}}, {TEXT("_Horn"), 1, {84, 0, 139}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Yoke"), 0, {45, 0, 130}}, {TEXT("_Lamp"), 1, {177, 0, 143}}, {TEXT("_Lamp_Lens"), 2, {66, 0, 0}}, {TEXT("*Beam"), 2, {74, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Bar"), 0, {82, 0, 162}}, {TEXT("_Valve"), 0, {71, 130, 100}}, {TEXT("*Hose"), 0, {0, 0, 0}}, {TEXT("*Hose"), 0, {0, 0, 0}}, {TEXT("*Hose"), 0, {0, 0, 0}}, {TEXT("*Hose"), 0, {0, 0, 0}}},
		{{TEXT("_Mast"), -1, {0, 0, 0}}, {TEXT("_Horns"), 0, {0, 0, 275}}, {TEXT("_Reel"), 0, {-22, 77, 166}}, {TEXT("_Reel"), 0, {24, 77, 166}}, {TEXT("_Lamp_Lens"), 0, {64, 49, 169}}, {TEXT("*Hose"), 0, {0, 0, 0}}, {TEXT("*Hose"), 0, {0, 0, 0}}, {TEXT("*Hose"), 0, {0, 0, 0}}, {TEXT("*Hose"), 0, {0, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Ring"), 0, {0, 0, 286}}, {TEXT("_Hand"), 1, {65, 0, 0}}, {TEXT("_Bob"), 1, {-49, 0, 0}}, {TEXT("_Ring_Lens"), 1, {0, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Arm"), 0, {0, 0, 127}}, {TEXT("_Bell"), 1, {180, 0, 230}}, {TEXT("_Clapper"), 2, {0, 0, -38}}, {TEXT("_Bell_Lens"), 2, {0, 0, 0}}, {TEXT("*Rope"), 1, {0, 0, 0}}, {TEXT("*Rope"), 1, {0, 0, 0}}},
		{{TEXT("_Foot"), -1, {0, 0, 0}}, {TEXT("_Yoke"), 0, {0, 0, 119}}, {TEXT("_Camera"), 1, {0, 0, 213}}, {TEXT("_Shutter"), 2, {108, 0, 0}}, {TEXT("_Camera_Lens"), 2, {100, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}, {TEXT("*Hose"), 1, {0, 0, 0}}}};
	return P[k];
}

int32 AWCCity::OddCap(const FCityThing& T)
{
	const int32 k = CityOddOf(T.Kind); if (k < 0) return 0;
	return T.R == Round::Slug && kCityOdds[k].R == Round::R9mm ? kCityOdds[k].Cap / 6 : kCityOdds[k].Cap;
}

void AWCCity::PartsOfOdd(FCityThing& T, USceneComponent* N, bool bGhost)
{
	// Every part gets a place of its own, whether or not the art for it is there yet.
	const int32 k = CityOddOf(T.Kind); const auto& P = CityOddParts(k); TArray<USceneComponent*> S; const FVector2D H = kCityThings[int(T.Kind)].Half;
	for (int32 i = 0; i < P.Num(); ++i)
	{
		USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P[i].On < 0 ? N : S[P[i].On]); C->SetRelativeLocation(P[i].At); C->RegisterComponent();
		S.Add(C); T.Parts.Add(C);
		if (P[i].Name[0] == '*')
		{
			// A star is something that bends or stretches. It is drawn between two points, by Rope and Bend.
			if (P[i].Name[1] == 'R') { auto* R = WCA::AddBox(this, C, FVector::ZeroVector, FRotator::ZeroRotator, FVector(100), TEXT("M_Metal"), true, false); T.Parts.Add(R); continue; }
			if (P[i].Name[1] == 'B')
			{
				if (bGhost) continue; auto* L = NewObject<USpotLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(9000); L->SetAttenuationRadius(6500); L->SetInnerConeAngle(3); L->SetOuterConeAngle(8); L->SetLightColor(FLinearColor(1, .93f, .78f)); L->SetCastShadows(false); L->SetVolumetricScatteringIntensity(4); L->SetupAttachment(C); L->RegisterComponent(); AddInstanceComponent(L); T.Parts.Add(L); continue;
			}
			USplineMeshComponent* Hs = NewObject<USplineMeshComponent>(this); Hs->SetMobility(EComponentMobility::Movable); Hs->SetStaticMesh(WCA::Mesh(TEXT("HoseTube"))); if (auto* Mt = WCA::Mat(TEXT("M_Hose"))) Hs->SetMaterial(0, Mt); Hs->SetForwardAxis(ESplineMeshAxis::Z, false); Hs->SetCollisionEnabled(ECollisionEnabled::NoCollision); Hs->bAffectDistanceFieldLighting = false; Hs->SetupAttachment(C); Hs->RegisterComponent(); AddInstanceComponent(Hs); T.Parts.Add(Hs); continue;
		}
		const FString M = FString(kCityOdds[k].Mesh) + P[i].Name;
		if (WCA::Mesh(M)) T.Parts.Add(WCA::AddMesh(this, C, M, FTransform::Identity));
		else T.Parts.Add(WCA::AddBox(this, C, i ? FVector(20, 0, 0) : FVector(0, 0, 35), FRotator::ZeroRotator, i ? FVector(90, 34, 34) : FVector(H.X * 2, H.Y * 2, 70), i ? TEXT("M_Hazard") : TEXT("M_Metal"), true, false));
	}
	T.Moves.Reset(); T.Odd.Tgt2 = -1; if (!bGhost) for (auto* C : S) T.Moves.Add(C);
}

void AWCCity::Rope(FCityThing& T, int32 n, const FVector& A, const FVector& B, float R)
{
	if (!T.Moves.IsValidIndex(n) || !T.Moves[n]) return; const FVector V = B - A; const double L = FMath::Max(1., V.Size()); T.Moves[n]->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromZ(V / L).ToQuat(), (A + B) / 2, FVector(R / 50, R / 50, L / 100)));
}
void AWCCity::Bend(FCityThing& T, int32 n, const FVector& A, const FVector& A1, const FVector& B1, const FVector& B, float R)
{
	// Four lengths of hose along one curve.
	auto Pt = [&](double u) { const double v = 1 - u; return A * (v * v * v) + A1 * (3 * v * v * u) + B1 * (3 * v * u * u) + B * (u * u * u); }; auto Tn = [&](double u) { const double v = 1 - u; return ((A1 - A) * (3 * v * v) + (B1 - A1) * (6 * v * u) + (B - B1) * (3 * u * u)) * .25; };
	for (int32 i = 0; i < 4; ++i) if (T.Moves.IsValidIndex(n + i) && T.Moves[n + i]) if (auto* H = Cast<USplineMeshComponent>(T.Moves[n + i]->GetChildComponent(0))) { const float Sc = R / FMath::Max(1.f, float(H->GetStaticMesh() ? H->GetStaticMesh()->GetBounds().BoxExtent.X : 50)); H->SetStartScale(FVector2D(Sc), false); H->SetEndScale(FVector2D(Sc), false); H->SetStartAndEnd(Pt(i * .25), Tn(i * .25), Pt((i + 1) * .25), Tn((i + 1) * .25), true); }
}

void AWCCity::FeedOdd(FCityThing& T, float Dt)
{
	// Off the edge belt if there is one, and slowly up from the bins if there is not. The junk eaters eat from the tray.
	const int32 Cap = OddCap(T); if (Cap <= 0 || T.N >= Cap) return;
	if (T.R != Round::Junk) if (const int32 e = FeedCell(T); e >= 0) if (const float n = Line.Tap(e, T.R); n > 0)
	{
		T.N += n; Sorted += n; Xp += n * kRoundDefs[int(T.R)].xp * .1; Fx->Play(TEXT("Round_Bin"), 8, Frame().Out(FVector(T.P, Body().DeckZ + 60)), .12f, .1f, 1200); return;
	}
	double& Bin = T.R == Round::Junk ? Tray[int(Round::Junk)] : Bins[int(T.R)]; const double g = FMath::Min(Bin, double(Cap) * Dt / (T.R == Round::Junk ? 14 : 45)); if (g > 0) { Bin -= g; T.N += g; }
}

void AWCCity::OddShot(FCityThing& T, const FVector& From, const FVector& To, float Dm, int32 Pierce, float Extra, float Loud, float Wide)
{
	const FVector Dir = (To - From).GetSafeNormal(); const bool bJunk = T.R == Round::Junk; ++ShotsFired; ++T.Shot; Noise(Loud);
	TArray<FCityHit> H; Mobs->HitRay(From, Dir, Pierce, Dm, H, Extra); for (auto& h : H) { Fx->Blood(h.Point, Dir); T.Kills += h.bKilled; } if (H.Num()) Fx->Play(TEXT("Impact_Flesh"), 5, H[0].Point, .4f, .06f, 4000);
	Fx->Tracer(From, H.Num() >= Pierce ? H.Last().Point : To + Dir * 300, WCA::RoundColor(bJunk ? Round::R9mm : T.R) * .4f + FLinearColor(1, .6f, .3f) * .6f, Wide); Fx->Flash(From, Dir, T.R == Round::R50 ? 1.1f : .5f, true);
	if (!bJunk) Fx->Casing(T.R, Frame().Out(FVector(T.P, Body().DeckZ + 130)), FVector(Dir.Y, -Dir.X, .4) * 150, Body().DeckZ);
	Fx->Play(bJunk ? TEXT("Rifle_556") : T.R == Round::R9mm ? TEXT("SMG_9mm") : T.R == Round::Slug ? TEXT("Shotgun") : TEXT("Heavy_50"), T.R == Round::R9mm ? 3 : 4, From, .5f, .035f, 9000);
}

void AWCCity::Launch(const FCityThing& T, const FVector& From, const FVector& To, int32 K, float Dm, float R, float Dur, float Arc)
{
	FCityShell S; S.A = From; S.B = To; S.Kind = K; S.Dmg = Dm; S.R = R; S.Dur = Dur; S.Arc = Arc; S.From = T.P; const TCHAR* M = K == 2 ? TEXT("GN_BaleOut_Bale") : TEXT("Ammo_40mm"); const bool bArt = WCA::Mesh(M) != nullptr;
	S.Part = bArt ? WCA::AddMesh(this, RootComponent, M, FTransform::Identity) : WCA::AddBox(this, RootComponent, FVector::ZeroVector, FRotator::ZeroRotator, FVector(K == 2 ? 110 : 24), TEXT("M_Metal"), true, false);
	if (S.Part) { S.Part->SetAbsolute(true, true, false); S.Part->SetWorldLocation(From); if (bArt && K < 2) S.Part->SetRelativeScale3D(FVector(2.2)); } Air.Add(S);
	Fx->Flash(From, (To - From).GetSafeNormal(), .9f, true); Fx->Play(TEXT("Shotgun"), 4, From, .5f, .05f, 9000);
}

void AWCCity::Shells(float Dt)
{
	auto Credit = [&](const FCityShell& S, int32 n) { if (n) for (auto& T : Things) if (T.P.Equals(S.From, 1)) { T.Kills += n; break; } };
	auto Ground = [&](const FVector2D& Q, float Up) { return FVector(Q, Field->DriveAt(Q.X, Q.Y) + Up); };
	for (int32 i = Air.Num() - 1; i >= 0; --i)
	{
		FCityShell& S = Air[i]; S.T += Dt; const float a = FMath::Clamp(S.T / S.Dur, 0.f, 1.f); FVector P = FMath::Lerp(S.A, S.B, a); FRotator Turned(-a * 540, 0, 0); bool bGone = false; const FVector2D D = FVector2D(S.B - S.A).GetSafeNormal();
		if (S.Kind < 2)
		{
			P.Z += FMath::Sin(a * PI) * S.Arc; if (a >= 1)
			{
				Fx->Explosion(P, S.R * .75f); Credit(S, Mobs->HitArea(P, S.R, S.Dmg, 12)); FVector Fp; if (Rigs && Rigs->Foe(0, Fp) && FVector::Dist2D(Fp, P) < S.R + 500) Rigs->Shot(AWCRigs::Pirate, S.Dmg * .7f, P);
				if (S.Kind == 1 && !S.Leg) { S.A = S.B; S.B = Ground(FVector2D(S.B) + D * 560, 20); S.T = 0; S.Dur = .75f; S.Arc = 260; S.Leg = 1; } else bGone = true;
			}
		}
		else if (S.Leg == 0)
		{
			P.Z += FMath::Sin(a * PI) * S.Arc; if (a >= 1) { S.Leg = 1; S.T = 0; S.Dur = 1.9f; S.A = S.B; S.B = Ground(FVector2D(S.B) + D * 750, 50); Fx->Dust(P, 200); Fx->Play(TEXT("Wall_Hit"), 3, P, .9f, .1f, 8000); Credit(S, Mobs->HitArea(P, 190, S.Dmg, 8)); }
		}
		else if (S.Leg == 1)
		{
			// Rolling. It slows down, they do not.
			const float e = 1 - FMath::Square(1 - a); P = Ground(FVector2D(FMath::Lerp(S.A, S.B, e)), 52); Turned = FRotator(-e * 720, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)), 0);
			if ((S.Tick -= Dt) <= 0) { S.Tick = .12f; Credit(S, Mobs->HitArea(P, 135, S.Dmg * (1 - a * .6f), 5)); Fx->Dust(P, 70); } if (a >= 1) { S.Leg = 2; S.T = 0; S.Dur = 35; S.A = P; S.B = P; }
		}
		else
		{
			// Standing in the road, being in the way, until it remembers that it is only junk.
			P = S.A; Turned = FRotator(0, FMath::Fmod(S.From.X * 7, 90.), 0); if ((S.Tick -= Dt) <= 0)
			{
				S.Tick = .25f; TArray<int32> No; for (int32 n = 0; n < 8; ++n) { const int32 m = Mobs->Nearest(P + FVector(0, 0, 60), 210, No); if (m < 0) break; No.Add(m); FVector2D W = FVector2D(Mobs->At(m) - P); if (W.IsNearlyZero()) W = FVector2D(1, 0); Mobs->Shove(m, W.GetSafeNormal(), 45); Mobs->Slow(m, 1.2f, .45f); }
			}
			if (a >= 1 || CityOverlap({FVector2D(P), FVector2D(60, 60), 0}, HullBlock(Frame(), 40))) { bGone = true; Fx->Dust(P, 160); Fx->Play(TEXT("Rounds_Pour"), 4, P, .7f, .1f, 5000); const int32 x = AWCField::IX(P.X), y = AWCField::IY(P.Y); if (Field->In(x, y)) { Field->Pour(x, y, 40); Field->Settle(x - 2, y - 2, x + 2, y + 2); } }
		}
		if (S.Part) S.Part->SetWorldLocationAndRotation(P, Turned); if (bGone) { if (S.Part) S.Part->DestroyComponent(); Air.RemoveAtSwap(i, EAllowShrinking::No); }
	}
}

void AWCCity::OddUse(FCityThing& T)
{
	const int32 k = CityOddOf(T.Kind); if (k != 0 && k != 2) { T.Odd.bAsk = true; return; }
	// Empty it to its own bin, change the cassette.
	Bins[int(T.R)] += T.Mag + T.N; T.Mag = 0; T.N = 0; T.R = T.R == Round::R9mm ? Round::Slug : Round::R9mm; ++Version;
	if (Toast) Toast(FString::Printf(TEXT("%s wants %s now"), kCityThings[int(T.Kind)].Name, *WCA::RoundName(T.R).ToString()));
}

FString AWCCity::OddSay(const FCityThing& T) const
{
	const int32 k = CityOddOf(T.Kind), Cap = OddCap(T); const FCityOdd& O = T.Odd; FString S = FString(kCityThings[int(T.Kind)].Name) + TEXT(".  "), Do;
	if (Cap > 0) S += T.R == Round::Junk ? FString::Printf(TEXT("%d of %d junk"), T.Mag, Cap) : FString::Printf(TEXT("%d of %d %s, %d waiting"), T.Mag, Cap, *WCA::RoundName(T.R).ToString(), int32(T.N));
	switch (k)
	{
	case 0: case 2: Do = T.R == Round::R9mm ? TEXT("[E] Change it to slugs") : TEXT("[E] Change it to 9 mm"); break;
	case 1: if (O.A > .5f) S += TEXT(".  Over the side"); break;
	case 5: S += O.A > .5f ? TEXT(".  Up") : TEXT(".  Down"); break;
	case 6: if (O.Mode) S += TEXT(".  Your place has been kept"); Do = TEXT("[E] Find another place"); break;
	case 12: S += TEXT("Names will be taken"); break;
	case 13: S += TEXT("No running. Floor wet"); break;
	case 14: S += O.Mode == 1 ? FString::Printf(TEXT("Reading, %d seconds of tape left"), FMath::Max(0, int32(14 - O.T))) : O.Mode == 2 ? FString(TEXT("Rewinding")) : FString(TEXT("Ready")); if (!O.Mode) Do = TEXT("[E] Read the list now"); break;
	case 15: case 16: case 17:
		S += O.Mode ? FString(TEXT("Working")) : T.Pace >= 1 ? FString(TEXT("Charged")) : FString::Printf(TEXT("Charging, %d%%"), int32(T.Pace * 100));
		if (!O.Mode && T.Pace >= 1) Do = k == 15 ? TEXT("[E] Remember this") : k == 16 ? TEXT("[E] Ring it") : TEXT("[E] Hold still, everybody"); break;
	default: break;
	}
	if (T.bDry) S += TEXT(".  Empty"); if (T.Kills) S += FString::Printf(TEXT(".  %d so far"), T.Kills); return Do.IsEmpty() ? S : S + TEXT("     ") + Do;
}
