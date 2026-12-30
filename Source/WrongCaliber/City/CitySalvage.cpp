// Breaking down, pressing, and what a treated round does when it arrives.
#include "City/CitySalvage.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityRigs.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Game/WCFx.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
using namespace wc;
using FS = FCitySalvage;

static const FCityTreat GTreats[6][3] = {
	{{TEXT("File"), TEXT("Through two of them")}, {TEXT("Pin"), TEXT("Breaks a visor, plain rounds do the rest")}, {TEXT("Chalk"), TEXT("Marks one, everybody shoots at it")}},
	{{TEXT("Fan"), TEXT("Three at once, if they stand close")}, {TEXT("Latch"), TEXT("Makes a climber let go")}, {TEXT("Hush"), TEXT("Half the force, a quarter of the noise")}},
	{{TEXT("Broom"), TEXT("Knocks four of them back")}, {TEXT("Doorstop"), TEXT("Cracks armour and stops the wearer")}, {TEXT("Bell"), TEXT("Rings where it lands. Eight go and look")}},
	{{TEXT("Queue ticket"), TEXT("Through three in a row")}, {TEXT("Receipt"), TEXT("Straight through riot kit, hard on plate")}, {TEXT("Witness mark"), TEXT("The next two hits ignore its armour")}},
	{{TEXT("Rake"), TEXT("One, and the four behind it")}, {TEXT("Rivet"), TEXT("One very large hole, in one thing")}, {TEXT("Brake light"), TEXT("Halves the pace of the big ones")}},
	{{TEXT("Ceiling"), TEXT("Bursts wide over soft crowds")}, {TEXT("Invoice"), TEXT("All of it to one address")}, {TEXT("Stop work"), TEXT("Slows six where it lands")}}};
const FCityTreat& FS::Of(Round R, int32 V) { static const FCityTreat None{TEXT("Plain"), TEXT("As found")}; return V < 1 || V >= Marks || int(R) > 5 ? None : GTreats[int(R)][V - 1]; }
const TCHAR* FS::Mark(int32 V) { static const TCHAR* N[] = {TEXT("Plain"), TEXT("Queue"), TEXT("Punch"), TEXT("Signal")}; return N[FMath::Clamp(V, 0, 3)]; }
FLinearColor FS::Tint(int32 V) { static const FLinearColor C[] = {FLinearColor(.5f, .48f, .42f), FLinearColor(.75f, .09f, .03f), FLinearColor(.03f, .10f, .55f), FLinearColor(.05f, .55f, .50f)}; return C[FMath::Clamp(V, 0, 3)]; }

// ---------------------------------------------------------------- where it all goes
void AWCCity::Shelve(Round R, double N, int32 V)
{
	if (!V) { Stock(int(R), N); return; } if (R == Round::Junk) { if (V == FS::Angle) Salv.Steel += N * FS::PieceS; else Salv.Drives += N * FS::PieceD; return; } Salv.Fine[int(R)][V] += N;
}
void AWCCity::PutBack(Round R, double N, int32 V) { if (V && R != Round::Junk) Salv.Fine[int(R)][V] += N; else if (R != Round::Count) Bins[int(R)] += N; }
void AWCCity::Prefer(FCityThing& T, int32 V, bool bOnly)
{
	if (V != T.Pref && T.Fine > 0) { PutBack(T.R, T.Fine, T.Pref); T.Fine = 0; } T.Pref = V; T.bOnly = bOnly && V; if (T.bOnly) { Bins[int(T.R)] += T.Mag + T.N; T.Mag = 0; T.N = 0; }
}
double AWCCity::FineMax(const FCityThing& T) { return FMath::Max(40, kTurretDefs[int(T.R)].magazine); }
FString AWCCity::LoadName(const FCityThing& T) { return !T.Pref ? FString(TEXT("Plain rounds")) : FString::Printf(TEXT("%s %s%s"), T.bOnly ? TEXT("Only") : TEXT("Prefers"), FS::Of(T.R, T.Pref).Name, T.Fine >= 1 ? *FString::Printf(TEXT(", %d in"), int32(T.Fine)) : TEXT(", none in")); }
bool AWCCity::OpenCrate() { if (Orders.Parts < 1) return false; --Orders.Parts; Salv.Steel += FS::CrateS; Salv.Drives += FS::CrateD; Orders.Touch(); return true; }
bool AWCCity::CutPanel() { int32& n = Spare[int(ECityThing::Panel)]; if (n < 1) return false; --n; Salv.Steel += FS::PanelS; return true; }

// ---------------------------------------------------------------- the hand press
int32 AWCCity::DieSeats() const { return (Sorted >= 100 ? 1 : 0) + (Ship::Tier > 0 ? 1 : 0) + (Orders.Done[int(ECityOrder::Works)] ? 1 : 0); }
int32 AWCCity::DiesIn() const { int32 n = 0; for (auto& T : Things) n += T.Is(ECityThing::Jig) && T.Die >= 0; return n; }
float AWCCity::PressTime() const { return Orders.Done[int(ECityOrder::Works)] ? 2.f : 6.f; }
bool AWCCity::PressLot(FCityThing& T, FString* Why)
{
	auto No = [&](const FString& S) { if (Why) *Why = S; return false; }; if (T.Work >= 0) return No(TEXT("One lot at a time")); if (T.Cold > 0) return No(TEXT("The die is still being fitted")); const int32 r = int(T.R); const FString N = WCA::RoundName(T.R).ToString();
	if (Bins[r] < FS::Lot(T.R)) return No(FString::Printf(TEXT("It takes %d plain %s from the bins"), FS::Lot(T.R), *N)); if (Salv.Steel < FS::NeedS(T.V)) return No(TEXT("Not enough steel. It turns up in the junk, or open a crate at the return bin")); if (Salv.Drives < FS::NeedD(T.V)) return No(TEXT("Not enough drives. Wrecks and crates have them"));
	// Paid for here, once. What comes out is owed until the ram comes down, whatever happens in between.
	Bins[r] -= FS::Lot(T.R); Salv.Steel -= FS::NeedS(T.V); Salv.Drives -= FS::NeedD(T.V); T.Work = 0; T.Owed = FS::Yield(T.R, T.Die == r * 4 + T.V); return true;
}
bool AWCCity::FitDie(FCityThing& T, FString* Why)
{
	auto No = [&](const TCHAR* S) { if (Why) *Why = S; return false; }; const int32 k = int(T.R) * 4 + T.V; if (T.Work >= 0) return No(TEXT("Wait for the ram")); if (T.Die == k) { T.Die = -1; return true; }
	for (auto& O : Things) if (&O != &T && O.Is(ECityThing::Jig) && O.Die == k) return No(TEXT("Another press already has that die"));
	if (T.Die < 0 && DiesIn() >= DieSeats()) return No(DieSeats() ? TEXT("Every die seat is taken. A bigger ship has more") : TEXT("Sort a hundred rounds first, then they trust you with a die")); T.Die = k; T.Cold = 45; return true;
}
void AWCCity::Jigs(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_Jigs); for (auto& T : Things)
	{
		if (T.Is(ECityThing::Returns)) { if ((T.Think -= Dt) <= 0 && T.Sign) { T.Think = .5f; T.Sign->SetText(FText::FromString(FString::Printf(TEXT("STEEL %d<br>DRIVES %d"), int32(Salv.Steel), int32(Salv.Drives)))); } continue; }
		if (!T.Is(ECityThing::Jig)) continue; const int32 r = int(T.R); T.Cold = FMath::Max(0.f, T.Cold - Dt);
		// A stamped die goes on by itself, but never eats what the guns, the board or the courier's reserve have a claim on.
		if (T.Work < 0 && T.Die == r * 4 + T.V && T.Cold <= 0 && Salv.Fine[r][T.V] < FS::Plenty(T.R) && Bins[r] - FS::Lot(T.R) >= Reserve / 2 + Keep[r] + Orders.Need(T.R)) PressLot(T);
		if (T.Work >= 0)
		{
			const float Was = T.Work; T.Work += Dt / PressTime(); if (Was < .5f && T.Work >= .5f) Fx->Play(TEXT("Wall_Hit"), 3, Frame().Out(FVector(T.P, Body().DeckZ + 100)), .16f, .15f, 1500);
			if (T.Work >= 1) { T.Work = -1; Salv.Fine[r][T.V] += T.Owed; Salv.Made += T.Owed; T.Owed = 0; Fx->Play(TEXT("Round_Bin"), 8, Frame().Out(FVector(T.P, Body().DeckZ + 90)), .3f, .1f, 1500); }
		}
		if (T.Moves.Num()) { const float a = T.Work < 0 ? 0 : T.Work, s = a < .35f ? 0 : a < .5f ? FMath::Square((a - .35f) / .15f) : a < .6f ? 1 : FMath::Max(0.f, 1 - (a - .6f) / .3f); T.Moves[0]->SetRelativeLocation(JigHead(s)); }
		// Out onto the belt in front, as long as some gun is asking for exactly this.
		if ((T.Cool -= Dt) <= 0 && T.bOpen && Salv.Fine[r][T.V] >= 1) { T.Cool = .35f; const int32 c = PortOf(T); if (c >= 0 && EdgeRoom(T.R, T.V) > Line.OnEdge(T.R, T.V)) { const float n = float(FMath::Min(double(FCityLine::Lot), FMath::Floor(Salv.Fine[r][T.V]))); if (Line.Pour(c, T.R, n, T.V)) Salv.Fine[r][T.V] -= n; } }
		if ((T.Think -= Dt) <= 0 && T.Sign) { T.Think = .5f; T.Sign->SetText(FText::FromString(FString::Printf(TEXT("%s<br>%s  %d"), *WCA::RoundName(T.R).ToString().ToUpper(), *FString(FS::Of(T.R, T.V).Name).ToUpper(), int32(Salv.Fine[r][T.V])))); T.Sign->SetTextRenderColor(FS::Tint(T.V).ToFColorSRGB()); }
	}
}
FVector AWCCity::JigHead(float Down) { return FVector(0, 0, 89.5 - 28.5 * Down); }
int32 AWCCity::PortOf(const FCityThing& T) const { const int32 c = FCityLine::At(T.P + CityTurn(FVector2D(Port, 0), T.Yaw)); return Line.Is(c) ? c : -1; }

// ---------------------------------------------------------------- what it does on arrival
int32 AWCCity::FireFine(const FCityThing& T, int32 V, const FVector& From, const FVector& To, const FVector& Dir, float Dm, float Range, FVector& End)
{
	// Kills are returned, and End is as far as it got. Everything that is hit counts against the number on the label.
	int32 K = 0; End = From + Dir * FMath::Min(Range, float(FVector::Dist(From, To)) + 300); auto* M = Mobs.Get(); ++Salv.Shot;
	if (T.R == Round::R40mm)
	{
		End = To; if (V == FS::Queue) { Fx->Explosion(To + FVector(0, 0, 120), 300); K = M->HitArea(To, 480, Dm * .95f, 10); }
		else if (V == FS::Punch) { Fx->Explosion(To, 110); if (const int32 i = M->Nearest(To, 260, {}); i >= 0) K = M->Punch(i, Dm * 1.4f, From); }
		else { Fx->Explosion(To, 120); TArray<int32> No; for (int32 n = 0; n < 6; ++n) { const int32 i = M->Nearest(To, 400, No); if (i < 0) break; No.Add(i); M->Slow(i, 4, .6f); K += M->Damage(i, Dm * .5f, From); } } return K;
	}
	TArray<FCityHit> H; M->HitRay(From, Dir, V == FS::Queue && (T.R == Round::R556 || T.R == Round::R762) ? (T.R == Round::R762 ? 3 : 2) : 1, 0, H, 10); if (!H.Num()) { if (V == FS::Signal && T.R == Round::Slug) M->Lure(End, 5); return 0; } End = H.Last().Point; const int32 A = H[0].I; for (auto& h : H) Fx->Blood(h.Point, Dir); Fx->Play(TEXT("Impact_Flesh"), 5, H[0].Point, .4f, .06f, 4000);
	auto Hit = [&](int32 i, float D, bool bHead = false) { K += M->Damage(i, D * (bHead ? 2 : 1), From); }; const FVector At = H[0].Point;
	if (V == FS::Queue) switch (T.R)
	{
	case Round::R9mm: { TArray<int32> No; for (int32 n = 0; n < 3; ++n) { const int32 i = n ? M->Nearest(At, 170, No) : A; if (i < 0) break; No.Add(i); Hit(i, Dm * .65f); } break; }
	case Round::Slug: { TArray<int32> No; for (int32 n = 0; n < 4; ++n) { const int32 i = n ? M->Nearest(At, 210, No) : A; if (i < 0) break; No.Add(i); M->Shove(i, FVector2D(Dir), 150); Hit(i, Dm * .55f); } break; }
	case Round::R50: { Hit(A, Dm, H[0].bHead); TArray<int32> No{A}; for (int32 n = 0; n < 4; ++n) { const int32 i = M->Nearest(At + Dir * 160, 190, No); if (i < 0) break; No.Add(i); Hit(i, Dm * .4f); } break; }
	default: for (int32 n = 0; n < H.Num(); ++n) Hit(H[n].I, Dm * (T.R == Round::R762 ? 1 - .25f * n : n ? .65f : 1.f), H[n].bHead); break;
	}
	else if (V == FS::Punch)
	{
		const float D = Dm * (T.R == Round::R556 ? .9f : T.R == Round::R9mm ? .7f : T.R == Round::Slug ? .85f : T.R == Round::R50 ? 1.1f : 1.f); if (T.R == Round::R9mm) M->LetGo(A); if (T.R == Round::Slug) M->Slow(A, 1, 0); K += M->Punch(A, D * (H[0].bHead ? 2 : 1), From);
	}
	else
	{
		if (T.R == Round::R556) M->Tag(A, 4, 0); if (T.R == Round::R762) M->Tag(A, 5, 2); if (T.R == Round::Slug) M->Lure(At, 5); if (T.R == Round::R50) M->Slow(A, 3, .5f); Hit(A, Dm * .5f, H[0].bHead);
	}
	return K;
}
// Against plate: the first is wasted on it, the second was made for it, the third is polite about it.
float AWCCity::FineOnRig(Round R, int32 V) { return V == FS::Queue ? .25f : V == FS::Signal ? .5f : V == FS::Punch ? (R == Round::R40mm ? 2.f : R == Round::R50 ? 1.75f : R == Round::R762 ? 1.25f : R == Round::Slug ? 1.f : .5f) : 1.f; }
