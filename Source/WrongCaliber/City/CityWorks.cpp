// The manufactory: a press hall that turns what you have too much of into what you lack, and a shop that builds turrets to taste.
#include "City/CityCrawler.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Game/WCFx.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
using namespace wc;

const FCityBarrel kCityBarrels[3] = {{TEXT("Plain barrel"), TEXT(""), 1, 1, 1, 0}, {TEXT("Short barrel"), TEXT(" short"), .75f, 1, 1.4f, 120}, {TEXT("Long barrel"), TEXT(" long"), 1.35f, 1.3f, .8f, 180}};
static constexpr float Turns = 2.25f, BuildFor = 14;      // seconds for one press to go round; seconds to build a gun
static constexpr double Bite = 2.6, Kept = .75, OreMax = 120;      // dollars of metal in one stroke; what survives the furnace; what the hopper holds

// ---------------------------------------------------------------- where they stand
bool AWCCity::Paired(const FVector2D& P) const { return Bolted(P - FVector2D(250, 0)) && Bolted(P + FVector2D(250, 0)); }
bool AWCCity::StandsOn(const FCityThing& T, const FVector2D& Plot) const
{
	if (T.Is(ECityThing::Press)) return FMath::Abs(FMath::Abs(T.P.X - Plot.X) - 250) < 1 && FMath::Abs(T.P.Y - Plot.Y) < 1;
	return (FCityCrane::Liftable(T.Kind) || CityPlotted(T.Kind)) && FVector2D::Distance(T.P, Plot) < 1;
}
FVector2D AWCCity::SnapPlot(ECityThing K, const FVector2D& P) const
{
	FVector2D Best = P; double Bd = 260; for (auto& Q : Plots) { const FVector2D C = Q.P + FVector2D(K == ECityThing::Press ? 250 : 0, 0); if (K == ECityThing::Press && !Paired(C)) continue; if (const double d = FVector2D::Distance(C, P); d < Bd) { Bd = d; Best = C; } } return Best;
}

// ---------------------------------------------------------------- the press hall
bool AWCCity::PressPort(const FCityThing& T, const FVector2D& P) { const FVector2D L = CityTurn(P - T.P, -T.Yaw); return L.X < -380 && FMath::Abs(L.Y) < 50; }
Round AWCCity::Pressing(const FCityThing& T) const
{
	// Left to itself it makes whatever is running out. Nobody needs as many forties as nines, so each caliber is measured against its own idea of enough.
	if (T.R != Round::Count) return T.R; static const double Enough[] = {1, 1, 1, 1, .5, .2}; int32 B = 0; double Bd = 1e18; for (int32 r = 0; r < 6; ++r) if (Known[r]) if (const double v = (Stocked(Round(r)) - Orders.Need(Round(r))) / Enough[r]; v < Bd) { Bd = v; B = r; } return Round(B);
}
bool AWCCity::Press(FCityThing& T, Round R, double N)
{
	const Round To = Pressing(T); if (R == To) { if (T.OutR != R || T.Out > 160) return false; T.Out += N; return true; }      // already what it should be: straight through
	if (T.Ore >= OreMax) return false; T.Ore += N * Price(R) * Kept; if (R != Round::Junk) { Sorted += N; Xp += N * kRoundDefs[int(R)].xp * .1; } return true;
}
void AWCCity::Shopfloor(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_Works); const float DZ = Body().DeckZ;
	for (auto& T : Things)
	{
		if (T.Is(ECityThing::Press))
		{
			// Three rams a third of a turn apart. A round exists when the die meets the anvil, not before.
			if ((T.Think -= Dt) <= 0 || T.OutR == Round::Count) { T.Think = 2; const Round To = Pressing(T); if (To != T.OutR) { if (T.OutR != Round::Count) Bins[int(T.OutR)] += T.Out; T.Out = 0; T.OutR = To; } if (T.Sign) T.Sign->SetText(FText::FromString((T.R == Round::Count ? FString(TEXT("TODAY: ")) : FString(TEXT("ONLY: "))) + WCA::RoundName(To).ToString().ToUpper())); }
			const double Each = Price(T.OutR); const bool bRun = T.Ore >= FMath::Max(.3, Each) && T.Out < 200; T.Pace = FMath::FInterpTo(T.Pace, bRun ? 1.f : 0.f, Dt, bRun ? 1.6f : .9f); const float Was = T.Turn; T.Turn += Dt * T.Pace / Turns;
			for (int32 k = 0; k < 3; ++k)
			{
				const float a = FMath::Frac(T.Turn + k / 3.f), b = FMath::Frac(Was + k / 3.f); if (b < .5f && a >= .5f && bRun) { const double n = FMath::Floor((FMath::Min(Bite, T.Ore) + T.Rest) / Each); const double Used = FMath::Min(Bite, T.Ore); T.Ore -= Used; T.Rest += Used - n * Each; T.Out += n; Pressed += n; Fx->Play(TEXT("Wall_Hit"), 3, Frame().Out(FVector(T.P, DZ + 90)), .13f, .2f, 1700); }
				const float s = a < .32f ? 0 : a < .5f ? FMath::Square((a - .32f) / .18f) : a < .58f ? 1 : FMath::SmoothStep(0.f, 1.f, FMath::Clamp(1 - (a - .58f) / .36f, 0.f, 1.f)); static const float X[] = {-188, 25, 238}; if (T.Moves.Num() > 6) { T.Moves[k]->SetRelativeLocation(FVector(X[k], 56, 230 - 60 * s)); T.Moves[3 + k]->SetRelativeRotation(FRotator(-360 * a, 0, 0)); }
			}
			T.Aim = FMath::Fmod(T.Aim + Dt * T.Pace * 55, 360.f); if (T.Moves.Num() > 6) T.Moves[6]->SetRelativeRotation(FRotator(0, 0, T.Aim));
			if ((T.Cool -= Dt) <= 0 && T.Out >= 1)
			{
				// Out by belt if there is one. Otherwise down the pipe to the bins, which nobody has ever seen but everybody relies on.
				T.Cool = .25f; const int32 c = FCityLine::At(T.P + CityTurn(FVector2D(550, 0), T.Yaw)); const float n = float(FMath::Min(double(FCityLine::Lot), FMath::Floor(T.Out))); if (!Line.Is(c)) { Bins[int(T.OutR)] += T.Out; T.Out = 0; } else if (Line.Pour(c, T.OutR, n)) { T.Out -= n; Toss(T.OutR, FVector(T.P + CityTurn(FVector2D(400, 0), T.Yaw), DZ + 50), FVector(T.P + CityTurn(FVector2D(545, 0), T.Yaw), DZ + 50), 1.4f, 0); }
			}
		}
		else if (T.Is(ECityThing::Assembly) && T.Moves.Num() > 5)
		{
			// Receiver, barrel, drum, and then suddenly a gun.
			const bool bAt = T.Work >= 0 && T.Work < BuildFor; if (bAt) T.Work += Dt; const float q = T.Work < 0 ? 0 : T.Work / BuildFor; T.Turn += Dt * (bAt ? 1.f : 0.f);
			T.Moves[2]->SetVisibility(bAt && q < .8f && T.Barrel != 2 && q > .3f); T.Moves[3]->SetVisibility(bAt && q < .8f && T.Barrel == 2 && q > .3f); T.Moves[4]->SetVisibility(bAt && q < .8f); T.Moves[5]->SetVisibility(bAt && q < .8f && q > .55f);
			if (q >= .8f && !T.Rig.Root) { T.Rig.BuildTurret(this, T.Parts[0], FTransform(FVector(0, 0, 95)), Kind(int(Kind::T556) + int(T.R)), FMath::Min(2, Level[2])); T.Rig.Fit(this, T.Barrel); Fx->Play(TEXT("Purchase_Clunk"), 1, Frame().Out(FVector(T.P, DZ + 120)), .5f, .1f, 2500); }
			const float Y = bAt ? 30 + 18 * FMath::Sin(T.Turn * 1.9f) : 10, P = bAt ? 9 * FMath::Sin(T.Turn * 3.1f + 1) : 0; T.Aim = FMath::FInterpTo(T.Aim, Y, Dt, 6); T.Pitch = FMath::FInterpTo(T.Pitch, P, Dt, 6); T.Moves[0]->SetRelativeRotation(FRotator(0, T.Aim, 0)); T.Moves[1]->SetRelativeRotation(FRotator(T.Pitch, 0, 0));
			if (bAt && (T.Cool -= Dt) <= 0) { T.Cool = .09f + Rng.FRand() * (Rng.FRand() < .15f ? .9f : .12f); Fx->Flash(T.Moves[1]->GetComponentTransform().TransformPosition(FVector(0, 0, -128)), FVector(0, 0, 1), .16f, true); }
			if (bAt && T.Work >= BuildFor) { T.Work = BuildFor; Sound(TEXT("Unlock_Chime")); if (Toast) Toast(FString::Printf(TEXT("Some assembly, completed: %s"), *Built(T).Name())); }
		}
	}
}

// ---------------------------------------------------------------- the assembly shop
FString FCityBuilt::Name() const { return Make.On() ? Make.Name() : WCA::RoundName(R).ToString() + kCityBarrels[Barrel].Tag; }
FCityBuilt AWCCity::Built(const FCityThing& T) { return {T.R, T.Barrel, T.Trigger, T.Oddity, T.Make}; }
double AWCCity::BuildCost(const FCityThing& T) const { static const double C[] = {120, 100, 140, 350, 950, 1300}; return C[FMath::Min(int(T.R), 5)] + kCityBarrels[T.Barrel].Cost + (T.Trigger != ECityTrigger::Direct ? 160 : 0) + (T.Oddity != ECityOddity::None ? 260 : 0); }
void AWCCity::Choose(FCityThing& T, int32 What)
{
	// Only what has been brought home at least once can be copied.
	if (T.Work >= 0) return; if (What == 0) { int32 r = int(T.R); do r = (r + 1) % 6; while (!Known[r]); T.R = Round(r); } if (What == 1) T.Barrel = (T.Barrel + 1) % 3;
	if (What == 2) { int32 k = int32(T.Trigger); do k = (k + 1) % int32(ECityTrigger::Count); while (k && !(Found >> (k - 1) & 1)); T.Trigger = ECityTrigger(k); } if (What == 3) { int32 k = int32(T.Oddity); do k = (k + 1) % int32(ECityOddity::Count); while (k && !(Found >> (k + 1) & 1)); T.Oddity = ECityOddity(k); }
	Fx->PlayUI(TEXT("XP_Tick"), .4f);
}
bool AWCCity::StartBuild(FCityThing& T, FString* Why)
{
	auto No = [&](const TCHAR* S) { if (Why) *Why = S; return false; }; if (T.Work >= 0) return No(TEXT("The bench is taken")); if (Orders.Parts < 1) return No(TEXT("It takes one crate of parts. Break up a wreck, or ask the guild")); if (Money < BuildCost(T)) return No(TEXT("Not enough in the till"));
	--Orders.Parts; Money -= BuildCost(T); T.Work = 0; T.Turn = 0; Sound(TEXT("Purchase_Clunk")); return true;
}
bool AWCCity::TakeBuilt(FCityThing& T) { if (T.Work < BuildFor) return false; Rack.Add(Built(T)); T.Rig.Destroy(); T.Work = -1; Sound(TEXT("Purchase_Clunk")); return true; }
void AWCCity::Dress(int32 i, const FCityBuilt& B) { Dress(Things[i], B); }
void AWCCity::Dress(FCityThing& T, const FCityBuilt& B) { T.Barrel = B.Barrel; T.Trigger = B.Trigger; T.Oddity = B.Oddity; T.Make = B.Make; DropParts(T); MakeParts(T, RootComponent, false); }
void AWCCity::PartsOfWorks(FCityThing& T, USceneComponent* N, bool bGhost)
{
	auto Mesh = [&](const TCHAR* M, const FTransform& At, USceneComponent* P = nullptr) { auto* C = WCA::AddMesh(this, P ? P : N, M, At); T.Parts.Add(C); return C; };
	auto Lamp = [&](const FVector& At, float Power, float Far) { auto* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(N); L->SetRelativeLocation(At); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Power); L->SetLightColor(FLinearColor(1, .78f, .5f)); L->SetAttenuationRadius(Far); L->SetSourceRadius(12); L->SetCastShadows(false); L->SetSpecularScale(.4f); L->MaxDrawDistance = 5000; L->MaxDistanceFadeRange = 800; L->RegisterComponent(); AddInstanceComponent(L); T.Parts.Add(L); };
	if (T.Is(ECityThing::Press))
	{
		Mesh(TEXT("WK_Press"), FTransform::Identity); static const float X[] = {-188, 25, 238}; for (int32 k = 0; k < 6; ++k) { auto* C = Mesh(k < 3 ? TEXT("WK_Press_Ram") : TEXT("WK_Press_Wheel"), FTransform(FVector(X[k % 3], k < 3 ? 56 : 151, k < 3 ? 230 : 263))); if (!bGhost) T.Moves.Add(C); } auto* W = Mesh(TEXT("WK_Pocket"), FTransform(FVector(-405, 0, 190))); if (bGhost) return; T.Moves.Add(W); Mesh(TEXT("WK_Press_Lens"), FTransform::Identity);
		for (float s : {-450.f, 450.f}) { Mesh(TEXT("BW_Belt100"), FTransform(FVector(s, 0, 0))); auto* B = Mesh(TEXT("BW_Belt100_Surface"), FTransform(FVector(s, 0, 0))); if (auto* D = B->CreateDynamicMaterialInstance(0)) D->SetScalarParameterValue(TEXT("Speed"), 1.f); }
		auto* S = NewObject<UTextRenderComponent>(this); S->SetupAttachment(N); S->SetRelativeLocationAndRotation(FVector(0, 199, 350), FRotator(0, 90, 0)); S->SetWorldSize(20); S->SetHorizontalAlignment(EHTA_Center); S->SetVerticalAlignment(EVRTA_TextCenter); S->SetTextRenderColor(FColor(235, 214, 160)); S->RegisterComponent(); AddInstanceComponent(S); T.Sign = S; T.Parts.Add(WCA::AddBox(this, N, FVector(0, 196, 350), FRotator::ZeroRotator, FVector(250, 3, 30), TEXT("M_Metal"), true, false)); Lamp(FVector(-190, 205, 330), 26, 520); Lamp(FVector(190, 205, 330), 26, 520);
	}
	else
	{
		Mesh(TEXT("WK_Assembly"), FTransform::Identity); auto* A = Mesh(TEXT("WK_Assembly_Arm"), FTransform(FRotator(0, 10, 0), FVector(-79, -94, 260))); auto* F = Mesh(TEXT("WK_Assembly_Fore"), FTransform(FVector(126, 0, 0)), A); if (bGhost) return; T.Moves = {A, F}; Mesh(TEXT("WK_Assembly_Lens"), FTransform::Identity);
		T.Moves.Add(Mesh(TEXT("WK_Barrel_Short"), FTransform(FQuat::Identity, FVector(24, 0, 109.5), FVector(.5f)))); T.Moves.Add(Mesh(TEXT("WK_Barrel_Long"), FTransform(FQuat::Identity, FVector(24, 0, 109.5), FVector(.5f)))); T.Moves.Add(Mesh(TEXT("WK_Receiver"), FTransform(FQuat::Identity, FVector(-10, 0, 95), FVector(.5f)))); T.Moves.Add(Mesh(TEXT("WK_Drum"), FTransform(FQuat::Identity, FVector(-14, 34, 112.5), FVector(.5f)))); for (int32 k = 2; k < 6; ++k) T.Moves[k]->SetVisibility(false); T.Aim = 10; Lamp(FVector(60, 0, 290), 22, 420);
	}
}
