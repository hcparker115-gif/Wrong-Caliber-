// Guns the player builds: what the parts do, what they cost, bolting them on, and how the result behaves.
#include "City/CityForge.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "City/CityUpstairs.h"
#include "Game/WCFx.h"
using namespace wc;
using FM = FCityMake;
static float Norm(float A) { return FRotator::NormalizeAxis(A); }

// ---------------------------------------------------------------- the parts
static const FCityPartDef GCells[6] = {
	{TEXT("Survey"), TEXT("Careful, hard shots that go through two of them. Sees far"), 7, 0}, {TEXT("Witness"), TEXT("Quicker than a Survey and still goes through two. Slow to change its mind"), 10, 2},
	{TEXT("Cistern"), TEXT("Water jacket. Runs cool for as long as you feed it. Turns like a cistern"), 7, 0}, {TEXT("Water Works"), TEXT("Faster than a Cistern and cooler still. The neighbours will hear"), 10, 2},
	{TEXT("Handbill"), TEXT("Two bores, one after the other, then somebody else gets a turn"), 7, 0}, {TEXT("Print Run"), TEXT("Five barrels. Half a second to wake up, then it works down the queue"), 10, 2}};
static const FCityPartDef GParts[FM::Socks - 1][3] = {
	{{TEXT("Steady"), TEXT("Slow to turn, a little quicker to shoot"), 4, 0}, {TEXT("Brake"), TEXT("Locks onto one direction. A fifth faster while it stays there"), 4, 1}, {TEXT("Snap"), TEXT("Turns fastest, takes longer to stop wobbling"), 3, 2}},
	{{TEXT("Lever"), TEXT("Checks before every shot. Slower, much cooler"), 1, 0}, {TEXT("Cam"), TEXT("Threes, then a look round"), 2, 0}, {TEXT("Governor"), TEXT("Runs hard, and stops itself before it cooks"), 1, 1}},
	{{TEXT("Scope"), TEXT("A fifth more reach, and it takes its time over a new target"), 2, 0}, {TEXT("Twin eye"), TEXT("Whoever is nearest, at once"), 1, 0}, {TEXT("Scanner"), TEXT("Marked targets first and harder. Short-sighted about the rest"), 1, 1}},
	{{TEXT("Stick"), TEXT("Sixty rounds, changed in a blink. Light"), 1, 0}, {TEXT("Drum"), TEXT("Two hundred and forty rounds. Changing it is a job"), 3, 0}, {TEXT("Box"), TEXT("A hundred and twenty, topped up as it fires"), 2, 1}},
	{{TEXT("Fins"), TEXT("No moving parts, no opinions"), 1, 0}, {TEXT("Loop"), TEXT("Nearly twice the cooling, and heavier to swing"), 3, 1}, {TEXT("Sink"), TEXT("Swallows the first long burst whole, then wants a rest"), 2, 2}},
	{{TEXT("Short"), TEXT("Quicker round, less reach"), 0, 0}, {TEXT("Standard"), TEXT("As drawn"), 0, 0}, {TEXT("Extended"), TEXT("More reach, slower round"), 0, 0}},
	{{TEXT("Plain"), TEXT("A hole"), 1, 0}, {TEXT("Brake"), TEXT("Settles in half the time. Half as loud again"), 2, 0}, {TEXT("Inductor"), TEXT("The first shot after a rest hits twice and a half as hard"), 2, 1}}};
const FCityPartDef& FM::Part(int32 S, int32 k) { return S == Cell ? GCells[FMath::Clamp(k, 0, 5)] : GParts[FMath::Clamp(S - 1, 0, Socks - 2)][FMath::Clamp(k, 0, 2)]; }
const TCHAR* FM::RowName(int32 R) { static const TCHAR* N[Rows] = {TEXT("Action"), TEXT("Mount"), TEXT("Trip"), TEXT("Sight"), TEXT("Feed"), TEXT("Cooling"), TEXT("Barrel"), TEXT("Muzzle"), TEXT("Bearing"), TEXT("Jacket"), TEXT("Charge")}; return N[FMath::Clamp(R, 0, Rows - 1)]; }
const TCHAR* FM::TuneName(int32 t, int32 v)
{
	static const TCHAR* N[Tunes][5] = {{TEXT("Very tight"), TEXT("Tight"), TEXT("As issued"), TEXT("Loose"), TEXT("Very loose")}, {TEXT("Very thin"), TEXT("Thin"), TEXT("As issued"), TEXT("Thick"), TEXT("Very thick")}, {TEXT("Very quick"), TEXT("Quick"), TEXT("As issued"), TEXT("Long"), TEXT("Very long")}}; return N[FMath::Clamp(t, 0, Tunes - 1)][FMath::Clamp(v + Notch, 0, 4)];
}
FString FM::Name() const { return FString::Printf(TEXT("%s No. %d"), GCells[FMath::Min<int32>(K[Cell], 5)].Name, Id); }

// ---------------------------------------------------------------- what they add up to
FCityWork::FCityWork(const FM& M)
{
	struct FCell { float Hit, Range, Rate, Heat, Turn, Settle; int32 Pierce, Burst; float Wind, Noise; }; static const FCell C[6] = {{1.7f, 1.15f, .85f, 1.4f, .95f, .08f, 1, 1, 0, 1}, {1.75f, 1.10f, 1, 1.3f, 1, .10f, 1, 1, 0, 1}, {1.25f, .95f, 1, .62f, .8f, .05f, 0, 1, 0, 1}, {1.35f, .95f, 1.18f, .55f, .8f, .05f, 0, 1, 0, 1.25f}, {1.1f, .87f, 1.12f, 1.05f, 1.15f, .03f, 0, 2, 0, 1}, {1.2f, .82f, 1.3f, 1.05f, 1.15f, .03f, 0, 6, .35f, 1.1f}};
	const FCell& c = C[M.K[FM::Cell]]; Hit = c.Hit; Range = c.Range; Rate = c.Rate; Heat *= c.Heat; Turn *= c.Turn; Settle = c.Settle; Pierce = c.Pierce; Burst = c.Burst; Wind = c.Wind; Noise = c.Noise; bSweep = M.Branch() == 2;
	switch (M.K[FM::Mount]) { case 0: Turn *= .7f; Rate *= 1.06f; break; case 1: Turn *= .85f; Held = 1.2f; break; default: Turn *= 1.35f; Settle += .05f; }
	switch (M.K[FM::Trip]) { case 0: Rate *= .92f; Heat *= .7f; break; case 1: Burst = FMath::Max(Burst, 3); Rate *= 1.03f; Heat *= .92f; bSweep = true; break; default: Rate *= 1.1f; bGov = true; }
	switch (M.K[FM::Sight]) { case 0: Range *= 1.2f; Settle += .08f; break; case 1: bNear = true; Turn *= 1.08f; break; default: bTags = true; Range *= .92f; }
	switch (M.K[FM::Feed]) { case 0: Mag = 60; Swap = .5f; Turn *= 1.1f; break; case 1: Mag = 240; Swap = 2.6f; break; default: Mag = 120; Swap = 1.2f; bLive = true; }
	switch (M.K[FM::Cool]) { case 0: break; case 1: Cool = 16; Turn *= .85f; break; default: Sink = 90; }
	if (M.Ports() < 2) { if (M.K[FM::Length] == 0) { Range *= .87f; Turn *= 1.15f; } if (M.K[FM::Length] == 2) { Range *= 1.13f; Turn *= .87f; } }
	if (M.K[FM::End] == 1) { Settle *= .5f; Noise *= 1.5f; } if (M.K[FM::End] == 2) { First = 2.5f; Heat *= 1.08f; }
	Turn *= 1 + .1f * M.Tune[0]; Settle *= 1 + .15f * M.Tune[0]; Cool *= 1 + .1f * M.Tune[1]; Rate *= 1 - .04f * M.Tune[1]; Range *= 1 + .05f * M.Tune[2]; Rate *= 1 - .04f * M.Tune[2];
	Range = FMath::Clamp(Range, .7f, 1.4f); Rate = FMath::Clamp(Rate, .7f, 1.4f);
}
double FCityWork::Keeps(double PerSec) const
{
	// The slower of what the cooling allows and what the feed allows.
	const double R = PerSec * Rate; double q = FMath::Min(R, double(Cool) / Heat); if (!bLive) q = q * Mag / (Mag + Swap * q); return q;
}

// ---------------------------------------------------------------- the ship's side of it
FCityThing* AWCCity::MadeGun(int32 Id) { if (Id > 0) for (auto* L : {&Things, &Upper}) for (auto& T : *L) if (T.Is(ECityThing::Gun) && T.Make.Id == Id) return &T; return nullptr; }
void AWCCity::IssueFrame() { FCityBuilt B; B.R = Round::R762; B.Make.Id = ++Frames; B.Make.K[FM::Length] = 1; Rack.Add(B); }
bool AWCCity::CanMake(int32 Sock, int32 k, FString* Why) const
{
	if (Sock != FM::Cell || !(k & 1)) return true; if (Ship::Tier < 1) { if (Why) *Why = TEXT("Second marks come with a bigger ship"); return false; }
	if (Seen[int(Round::R762)] < 300) { if (Why) *Why = TEXT("Sort three hundred 7.62 first. They like to see commitment"); return false; } return true;
}
void AWCCity::MakeCost(const FM& Was, const FM& Want, double& S, double& D) const
{
	S = D = 0; for (int32 s = 0; s < FM::Socks; ++s) if (s != FM::Length && Was.K[s] != Want.K[s] && Loose[s][Want.K[s]] < 1) { S += FM::Part(s, Want.K[s]).S; D += FM::Part(s, Want.K[s]).D; }
	for (int32 t = 0; t < FM::Tunes; ++t) S += FMath::Max(0, FMath::Abs(int32(Want.Tune[t])) - FMath::Abs(int32(Was.Tune[t])));
}
bool AWCCity::Refit(FCityThing& T, const FM& Want, FString* Why)
{
	auto No = [&](const FString& S) { if (Why) *Why = S; return false; }; if (!T.Make.On() || Want.Id != T.Make.Id) return false; for (int32 s = 0; s < FM::Socks; ++s) if (Want.K[s] != T.Make.K[s] && !CanMake(s, Want.K[s], Why)) return false;
	if (Want.Turned() > T.Make.Notches() && Want.Turned() > T.Make.Turned()) return No(FString::Printf(TEXT("This frame has earned %d notch%s. Another at %d kills"), T.Make.Notches(), T.Make.Notches() == 1 ? TEXT("") : TEXT("es"), T.Make.Notches() * 100));
	double S, D; MakeCost(T.Make, Want, S, D); if (Salv.Steel < S) return No(FString::Printf(TEXT("%d more steel. It turns up in the junk, or open a crate at the return bin"), FMath::CeilToInt32(S - Salv.Steel))); if (Salv.Drives < D) return No(FString::Printf(TEXT("%d more drives. Wrecks and crates have them"), FMath::CeilToInt32(D - Salv.Drives)));
	// What comes off goes on the shelf, and the shelf is free.
	Salv.Steel -= S; Salv.Drives -= D; for (int32 s = 0; s < FM::Socks; ++s) if (s != FM::Length && Want.K[s] != T.Make.K[s]) { ++Loose[s][T.Make.K[s]]; if (int32& n = Loose[s][Want.K[s]]; n > 0) --n; }
	FMemory::Memcpy(T.Make.K, Want.K, sizeof(Want.K)); FMemory::Memcpy(T.Make.Tune, Want.Tune, sizeof(Want.Tune)); T.Make.Heat = FMath::Min(T.Make.Heat, 60.f); T.Make.Sunk = 0; Rebuild(T); return true;
}
void AWCCity::Rebuild(FCityThing& T, const FM* Show)
{
	// Show: what somebody is thinking about. It is only for looking at.
	if (!T.Parts.Num()) return; T.Sum = FCityWork(T.Make); if (const int32 n = T.Mag - T.Sum.Mag; n > 0) { T.Mag -= n; T.N += n; } T.Rig.BuildOwn(this, T.Parts[0], FTransform(FVector(0, 0, 155)), Show ? *Show : T.Make); T.Rig.Aim(T.Aim, T.Pitch);
}
bool AWCCity::MakeReady(FCityThing& T, float Dt)
{
	// Heat, and everything else that can keep a finger off the trigger. True: go ahead.
	FM& M = T.Make; const FCityWork& W = T.Sum; T.Idle += Dt; M.Heat = FMath::Max(0.f, M.Heat - W.Cool * Dt); if (W.Sink > 0 && T.Idle > 3) M.Sunk = FMath::Max(0.f, M.Sunk - 22 * Dt); if (M.bHot && M.Heat < (W.bGov ? 45 : 35)) M.bHot = false; return !M.bHot && !T.bHush;
}
void AWCCity::MakeShot(FCityThing& T, float& Dm, int32& Pierce, float& Noisy)
{
	FM& M = T.Make; const FCityWork& W = T.Sum; Dm *= W.Hit * M.Proof(); Pierce = W.Pierce; Noisy = W.Noise; if (W.First > 1 && T.Idle > 1.5f) Dm *= W.First; if (W.bTags && Mobs->Tagged(T.Target)) Dm *= 1.35f; T.Idle = 0;
	float h = W.Heat; if (W.Sink > M.Sunk) { const float g = FMath::Min(h, W.Sink - M.Sunk); M.Sunk += g; h -= g; } M.Heat += h; if (M.Heat >= (W.bGov ? 80 : 100)) { M.bHot = true; Fx->Dust(T.Rig.Muzzle(), 18); Fx->Play(TEXT("Error_Buzz"), 1, T.Rig.Muzzle(), .12f, .05f, 1800); }
	++T.Shot; if (M.Ports() == 2) T.Rig.MuzzleZ = T.Shot & 1 ? 3 : -3;
}
int32 AWCCity::MakePick(const FCityThing& T, const FVector& Eye, float Range, TFunctionRef<bool(const FVector&)> Clear) const
{
	// Some sights have opinions. -1: none here, look the ordinary way.
	const FCityWork& W = T.Sum; auto Good = [&](int32 i) { return Mobs->Live(i) && FVector::Dist(Mobs->Chest(i), Eye) < Range && Clear(Mobs->Chest(i)); };
	if (W.bTags) { int32 B = -1; double Bd = 1e18; for (int32 i = 0; i < AWCMobs::Max; ++i) if (Mobs->Tagged(i)) if (const double d = FVector::DistSquared(Mobs->Chest(i), Eye); d < Bd && Good(i)) { Bd = d; B = i; } if (B >= 0) return B; }
	if (W.bNear) { TArray<int32> No; for (int32 k = 0; k < 4; ++k) { const int32 i = Mobs->Nearest(Eye, FMath::Min(Range, 1600.f), No); if (i < 0) break; if (Good(i)) return i; No.Add(i); } }
	return T.Target >= 0 && Good(T.Target) ? T.Target : -1;
}

// ---------------------------------------------------------------- opening one up
void AWCCityPlayer::SetOpen(int32 Id)
{
	AWCCity* C = GM->City; if (Open) if (auto* T = C->MadeGun(Open)) { T->bHush = false; C->Rebuild(*T); } Open = 0; OpenWhy.Reset(); auto* T = C->MadeGun(Id); if (!T) return;
	SetPlan(false); SetBuild(false); if (bShop) SetShop(false); Open = Id; OpenRow = 0; Want = T->Make; T->bHush = true; T->Target = -1; Look(C->Frame().Yaw + T->Yaw + T->Aim + 118, -14); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}
void AWCCityPlayer::Forge(float Dt)
{
	AWCCity* C = GM->City; auto* T = C->MadeGun(Open); if (!T || Where != ECityWhere::Aboard) { SetOpen(0); return; } auto Is = [&](const FKey& A, const FKey& B) { return Pressed(A) || Pressed(B); };
	const int32 Step = int32(Is(EKeys::S, EKeys::Down) || Pressed(EKeys::MouseScrollDown)) - int32(Is(EKeys::W, EKeys::Up) || Pressed(EKeys::MouseScrollUp)), Side = int32(Is(EKeys::D, EKeys::Right)) - int32(Is(EKeys::A, EKeys::Left));
	if (Step) { OpenRow = (OpenRow + Step + FM::Rows) % FM::Rows; if (OpenRow == FM::Length && Want.Ports() > 1) OpenRow += Step; GM->Fx->PlayUI(TEXT("XP_Tick"), .15f); }
	if (Side)
	{
		if (OpenRow < FM::Socks) { const int32 n = FM::Kinds(OpenRow); Want.K[OpenRow] = uint8((Want.K[OpenRow] + Side + n) % n); if (OpenRow == FM::Cell && Want.Ports() > 1) Want.K[FM::Length] = 1; }
		else { int8& t = Want.Tune[OpenRow - FM::Socks]; t = int8(FMath::Clamp(int32(t) + Side, -FM::Notch, FM::Notch)); }
		OpenWhy.Reset(); if (OpenRow == FM::Cell) C->CanMake(FM::Cell, Want.K[FM::Cell], &OpenWhy); C->Rebuild(*T, &Want); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f);
	}
	if (Pressed(EKeys::X)) { Want = T->Make; OpenWhy.Reset(); C->Rebuild(*T); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); }
	if (Pressed(EKeys::E) && Act <= 0 && !Want.Same(T->Make)) { OpenWhy.Reset(); if (C->Refit(*T, Want, &OpenWhy)) { Want = T->Make; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .6f); Act = .2f; } else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); }
	if (Pressed(EKeys::RightMouseButton)) { SetOpen(0); return; }
	// Round it, a little to one side, so that the list does not stand in front of it.
	const FVector At = T->Rig.Pitch ? T->Rig.Pitch->GetComponentLocation() + T->Rig.Pitch->GetForwardVector() * 12 : C->Frame().Out(FVector(T->P, 605)); const FRotator R(FMath::Clamp(Norm(float(GetControlRotation().Pitch)), -70.f, 25.f), GetControlRotation().Yaw, 0); WantFov = 52; Camera->SetWorldLocationAndRotation(At - R.Vector() * 185 - FRotationMatrix(R).GetScaledAxis(EAxis::Y) * 20, R);
}
