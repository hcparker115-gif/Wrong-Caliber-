// The other thing that hangs on the crane: a bucket with teeth. In a quiet spell it eats a hole in the street and empties it into the drop hopper, which feeds the sorter from under the deck.
#include "City/CityCrane.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCFx.h"
using namespace wc;

static double Sum(const FCityLot& L) { double n = 0; for (double v : L) n += v; return n; }
double FCityCrane::InGrab() const { return Sum(Held); }
double FCityCrane::InBunk() const { return Sum(Bunk); }
int32 FCityCrane::Fitted() const { return City->Level[7]; }
double FCityCrane::GrabMax() const { static const double N[] = {1500, 2400, 2400, 3200}; return N[FMath::Clamp(Fitted(), 0, 3)]; }
float FCityCrane::Low() const { const bool b = Wide(); return FMath::Lerp(b ? 286.f : 256.f, b ? 245.f : 224.f, Jaw); }      // from the ropes to the teeth
FVector2D FCityCrane::GrabHalf() const { const bool b = Wide(); return FVector2D(b ? 111 : 73, FMath::Lerp(b ? 108.f : 88.f, b ? 177.f : 144.f, Jaw)); }
int32 FCityCrane::Bin() const { for (int32 i = 0; i < City->Things.Num(); ++i) if (City->Things[i].Is(ECityThing::DropBin)) return i; return -1; }
bool FCityCrane::OverBin() const { const int32 i = Bin(); return i >= 0 && FVector2D::Distance(FVector2D(Tip()), City->Things[i].P) < 78; }

void FCityCrane::BuildGrab(TFunctionRef<USceneComponent*(USceneComponent*)> Pin)
{
	AWCCity* C = City; GrabPart = Pin(C->GetRootComponent()); Own.Add(GrabPart); WCA::AddMesh(C, GrabPart, TEXT("SV_Grab_Head"), FTransform::Identity); JawShown = -1;
	for (int32 k = 0; k < 2; ++k) { JawPin[k] = Pin(GrabPart); JawMesh[k] = nullptr; }
	for (int32& s : HeldSlot) s = -1; for (int32& s : BunkSlot) s = -1;
}
void FCityCrane::GiveBin()
{
	// The hopper comes with the crane. It goes where the crane can reach and as near the sorter as there is room.
	bGiven = true; if (Bin() >= 0 || City->Spare[int(ECityThing::DropBin)] > 0) return; FVector2D Best; double Bd = 1e9;
	for (double x = X0 + 50; x <= X1; x += 50) for (double y = -450; y <= 450; y += 50) { const FVector2D P(x, y); const double d = FVector2D::Distance(P, FVector2D(Ship::DepotX, 0)); if (d < Bd && City->CanPut(ECityThing::DropBin, P, 0)) { Bd = d; Best = P; } }
	if (Bd < 1e8) City->Put(ECityThing::DropBin, Best, 0); else ++City->Spare[int(ECityThing::DropBin)];
}
bool FCityCrane::CanSwap() const { return Load < 0 && SwapT <= 0 && InGrab() < 1 && Drop < 60 && FMath::Abs(Y) < 600 && Up >= 1; }
bool FCityCrane::Swap()
{
	if (Load >= 0) { Why = TEXT("Put that down first"); return false; } if (InGrab() >= 1) { Why = TEXT("Empty the bucket first"); return false; } if (!CanSwap()) { Why = TEXT("Bring it up and over the deck to change heads"); return false; }
	SwapT = 1.5f; bAuto = false; V = FVector::ZeroVector; City->FxPlay(TEXT("Purchase_Clunk"), City->Frame().Out(Tip()), .8f); return true;
}
bool FCityCrane::GrabAct()
{
	Why.Reset(); if (SwapT > 0 || bBite || bSpill) return true; const FCityFrame& Fr = City->Frame();
	if (InGrab() >= 1)
	{
		if (OverDeck()) { if (Bin() < 0) { Why = TEXT("Nothing to empty it into. Stand the drop hopper on deck  [B]"); return false; } if (!OverBin()) { Why = TEXT("Not on the deck. Somebody has to sweep that."); return false; } if (InBunk() > BunkMax - 60) { Why = TEXT("The hopper is full. The sorter is behind."); return false; } }
		bSpill = true; JawTo = 1; City->FxPlay(TEXT("Purchase_Clunk"), Fr.Out(Tip()), .7f); return true;
	}
	if (Jaw < .5f) { JawTo = 1; City->FxPlay(TEXT("Purchase_Clunk"), Fr.Out(Tip()), .5f); return true; }
	if (OverDeck()) { JawTo = 0; return true; }
	const FVector2D W(Fr.Out(FVector(FVector2D(Tip()), 0))); if (Bottom() > City->Ground(W) + 55) { Why = TEXT("Lower it into the pile first"); return false; }
	bBite = true; JawTo = 0; HoleAt = FVector2D(Tip()); City->FxPlay(TEXT("Purchase_Clunk"), Fr.Out(FVector(W, 0)), .8f); return true;
}
void FCityCrane::Bite()
{
	// A bowl out of the pile, deepest in the middle. What lies deeper is heavier, so the same hole twice is worth more than two holes.
	const FCityFrame& Fr = City->Frame(); const FVector2D H = GrabHalf(), Rad(H.X + 62, Wide() ? 190 : 158); const FVector2D C(Fr.Out(FVector(FVector2D(Tip()), 0))); AWCField* F = City->Field; double Room = GrabMax() - InGrab(), Got = 0;
	struct FCut { int32 x, y; float d; }; TArray<FCut> Cuts; const int32 cx = AWCField::IX(C.X), cy = AWCField::IY(C.Y);
	for (int32 y = cy - 3; y <= cy + 3; ++y) for (int32 x = cx - 3; x <= cx + 3; ++x) if (F->In(x, y)) { const FVector2D l = CityTurn(AWCField::Mid(x, y) - C, -Fr.Yaw); const float d = float(FMath::Square(l.X / Rad.X) + FMath::Square(l.Y / Rad.Y)); if (d < 1) Cuts.Add({x, y, d}); }
	Cuts.Sort([](const FCut& A, const FCut& B) { return A.d < B.d; }); const float Deep = Wide() ? 260 : 220;
	for (int32 k = 0; k < 2 && Room > 1; ++k) for (auto& Q : Cuts) { if (Room <= 1) break; const double n = F->Take(Q.x, Q.y, float(FMath::Min(Room, double(Deep * (1 - .55f * Q.d)) * (k ? .6 : 1))), &Held); Got += n; Room -= n; }
	F->Settle(cx - 5, cy - 5, cx + 5, cy + 5); Scooped += Got; ++Bites; const FVector W(C, City->Ground(C) + 60); City->FxDust(W, 260); City->Fx->Play(TEXT("Rounds_Pour"), 4, W, .9f, .1f, 6000); City->Noise(5);
	const int32 K = City->Mob()->HitArea(W, float(Rad.Y) - 20, 420, 14); Squashed += K; Caught += K; if (!City->Toast) return;
	if (Got < 60) City->Toast(TEXT("Mostly road. Try where it is deeper.")); else if (K) City->Toast(K == 1 ? FString(TEXT("One of them was standing in it. The sorter will find a bin.")) : FString::Printf(TEXT("%d of them were standing in it"), K));
}
void FCityCrane::Send() { if (!bGrab || SwapT > 0) return; bAuto = !bAuto; Trip = InGrab() >= 1 ? 0 : 3; AutoT = 0; if (!bAuto) return; if (Trip == 0 && Bin() < 0) { bAuto = false; if (City->Toast) City->Toast(TEXT("Stand the drop hopper on deck first  [B]")); } if (Trip == 3 && HoleAt.IsNearlyZero()) { bAuto = false; if (City->Toast) City->Toast(TEXT("Dig a hole first, then it knows the way")); } }
FVector FCityCrane::Errand(float Dt)
{
	// Up, across, open, and back to the same hole. You still do the digging.
	AutoT += Dt; if (AutoT > 40) { bAuto = false; return FVector::ZeroVector; } const int32 b = Bin(); if (b < 0) { bAuto = false; return FVector::ZeroVector; } const FVector2D To = Trip < 3 ? City->Things[b].P : HoleAt; FVector Go = FVector::ZeroVector;
	auto Fly = [&]
	{
		double Tx = To.X, Ty = To.Y; const bool bIn = FMath::Abs(Ty) < 600, bAt = FMath::Abs(Y) < 600; if (FVector2D::Distance(To, FVector2D(X, Y)) > 60 && Drop > 5 && !(FMath::Abs(Y) > 600 && FMath::Abs(Y) < 800)) { Go.Z = 1; if (Drop > 160) return false; }
		if (bIn && !bAt) Tx = X; if (!bIn && FMath::Abs(Tx - X) > 60 && (FMath::Abs(Y) < 380 || Ty * Y < 0)) Ty = FMath::Abs(Y) > 600 ? 0 : Y; Go.X = FMath::Clamp((Tx - X - V.X * .3) / 50, -1., 1.); Go.Y = FMath::Clamp((Ty - Y - V.Y * .3) / 50, -1., 1.); return FVector2D::Distance(To, FVector2D(X, Y)) < 32 && V.Size2D() < 45 && Swing.Size() < 40;
	};
	if (Trip == 0) { if (Fly()) Trip = 1; }
	else if (Trip == 1) { if (InBunk() > BunkMax - 60) { AutoT = 0; return Go; } if (Bottom() > City->Body().DeckZ + 330) Go.Z = -1; else { Trip = 2; GrabAct(); } }
	else if (Trip == 2) { if (!bSpill) { if (InGrab() >= 1) Trip = 1; else { Trip = 3; JawTo = 0; } } }
	else if (Trip == 3) { if (Fly()) { Trip = 4; JawTo = 1; } }
	else { const float G = City->Ground(FVector2D(City->Frame().Out(FVector(FVector2D(Tip()), 0)))); if (Bottom() > G + 130) Go.Z = -1; else bAuto = false; }
	return Go;
}
void FCityCrane::GrabStep(float Dt)
{
	if (!bGiven) GiveBin(); if (!bManned && FMath::Abs(City->Drive.V) > 5) HoleAt = FVector2D::ZeroVector;
	if (SwapT > 0) { const float Was = SwapT; SwapT -= Dt; if (Was > .75f && SwapT <= .75f) { bGrab = !bGrab; Jaw = JawTo = 0; const FVector P = City->Frame().Out(Tip()); City->FxDust(P, 120); City->FxPlay(TEXT("Wall_Hit"), P, .5f); } }
	// The hopper's screw feeds the sorter as long as there is room in its tray.
	if (const double In = InBunk(); In > 0) { const double n = FMath::Min3(In, 340. * Dt, FMath::Max(0., City->TrayMax() - City->InTray())); if (n > 0) for (int32 r = 0; r < kRounds; ++r) { const double q = In - n < .01 ? Bunk[r] : Bunk[r] * n / In; Bunk[r] -= q; City->Tray[r] += q; } }
	if (!bGrab) return; if (!bManned) { bAuto = false; if (!bBite && !bSpill) JawTo = 0; }
	const float J0 = Jaw; Jaw = FMath::FInterpConstantTo(Jaw, JawTo, Dt, bBite ? 1.2f : 1.7f);
	if (bBite) { if (J0 > .45f && Jaw <= .45f) Bite(); if (Jaw <= 0) { bBite = false; City->FxPlay(TEXT("Wall_Hit"), City->Frame().Out(Tip()), .5f); } }
	if (!bSpill || Jaw < .3f) return; const FCityFrame& Fr = City->Frame(); const bool bDeck = OverDeck(); const double Has = InGrab(); double n = FMath::Min(Has, 1500. * Dt); if (bDeck) n = OverBin() ? FMath::Min(n, FMath::Max(0., BunkMax - InBunk())) : 0; const FVector Tp = Tip(), From(Tp.X, Tp.Y, Bottom() + 20); const float To = bDeck ? City->Body().DeckZ + 70 : City->Ground(FVector2D(Fr.Out(FVector(Tp.X, Tp.Y, 0))));
	for (int32 r = 0; r < kRounds && Has > 0; ++r) { const double q = Has - n < .01 ? Held[r] : Held[r] * n / Has; Held[r] -= q; if (bDeck) Bunk[r] += q; }
	if (!bDeck && n > 0) { const FVector2D W(Fr.Out(FVector(FVector2D(Tp) + FVector2D(FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(-90.f, 90.f)), 0))); City->Field->Pour(AWCField::IX(W.X), AWCField::IY(W.Y), float(n)); if ((SpillIn -= Dt) <= 0) { SpillIn = .15f; const float Hi = float(From.Z) - To; const int32 K = City->Mob()->HitArea(FVector(W, To + 40), 150, 20 + Hi * .16f, 10); Squashed += K; const int32 ix = AWCField::IX(W.X), iy = AWCField::IY(W.Y); City->Field->Settle(ix - 4, iy - 4, ix + 4, iy + 4); City->FxDust(FVector(W, To + 40), 120); } }
	if (n > 0) { City->Fx->Play(TEXT("Rounds_Pour"), 4, Fr.Out(From), .8f, .18f, 6000); for (int32 k = 0; k < 7; ++k) { float u = FMath::FRand() * float(FMath::Max(1., InGrab() + n)); int32 r = 0; for (; r < kRounds - 1 && (u -= float(Held[r])) > 0; ++r) {} const FVector O(FMath::FRandRange(-50.f, 50.f), FMath::FRandRange(-40.f, 40.f), 0); City->Toss(Round(r), From + O, FVector(Tp.X, Tp.Y, To) + O * 1.3, FMath::Clamp(FMath::Sqrt(FMath::Max(10.f, float(From.Z) - To) / 490), .2f, 1.4f), 0); } }
	if (InGrab() < .5) { for (double& v : Held) v = 0; bSpill = false; } else if (n <= 0) { bSpill = false; JawTo = 0; }
}
void FCityCrane::DrawGrab(const FVector& Piv, const FQuat& Lean)
{
	if (!GrabPart) return; if (JawShown != int32(Wide())) { JawShown = Wide(); for (int32 k = 0; k < 2; ++k) { if (JawMesh[k]) JawMesh[k]->DestroyComponent(); JawMesh[k] = WCA::AddMesh(City, JawPin[k], Wide() ? TEXT("SV_Grab_JawL") : TEXT("SV_Grab_Jaw"), FTransform::Identity); } }
	const float a = SwapT > 0 ? FMath::Sin(PI * SwapT / 1.5f) * 95 : 0; const FVector P = Piv + FVector(0, 0, a); GrabPart->SetVisibility(bGrab, true); HookPart->SetVisibility(!bGrab, true); HookPart->AddRelativeLocation(FVector(0, 0, a)); GrabPart->SetRelativeLocationAndRotation(P, Lean); for (int32 k = 0; k < 2; ++k) JawPin[k]->SetRelativeLocationAndRotation(FVector(0, k ? -16 : 16, -112), FRotator(0, k ? 180 : 0, -46 * Jaw));
}
void FCityCrane::Heap(FWCInstPool* Pool, const FTransform& W)
{
	// What is in the bucket and what is in the hopper, a handful drawn for every few dozen.
	if (!bOn) return; auto Pile = [&](const FCityLot& L, double Most, int32* Slot, uint8* Kind, int32 N, TFunctionRef<FTransform(FRandomStream&, float)> At)
	{
		const double All = Sum(L); const int32 Want = All < 1 ? 0 : FMath::Clamp(int32(N * FMath::Sqrt(All / Most)), 3, N); FRandomStream R(77); static const float Sz[] = {2.1f, 2.4f, 1.9f, 1.9f, 1.4f, 1.6f, 1.5f, 2.f};
		for (int32 i = 0; i < N; ++i) { const FTransform T = At(R, i / float(N)); double u = FMath::Frac(i * .618034) * All; int32 r = 0; for (; r < kRounds - 1 && (u -= L[r]) > 0; ++r) {} if (i >= Want) { Slot[i] = -1; continue; } if (Kind[i] != r) { Kind[i] = uint8(r); Slot[i] = -1; } if (r < 8) Pool[r].Add(Slot[i], FTransform(T.GetRotation(), T.GetLocation(), FVector(Sz[r] * 1.15f)) * W); }
	};
	if (bGrab && GrabPart) { const bool w = Wide(); const FTransform G = GrabPart->GetRelativeTransform(); const FVector Hf(w ? 92 : 56, w ? 60 : 48, 0); const float Z0 = w ? -258 : -228, Full = w ? 62 : 54; Pile(Held, GrabMax(), HeldSlot, HeldKind, 110, [&](FRandomStream& R, float a) { const float z = a * Full, k = .55f + .45f * a; return FTransform(FRotator(R.FRandRange(-30.f, 30.f), R.FRandRange(0.f, 360.f), 0), FVector(R.FRandRange(-1.f, 1.f) * Hf.X, R.FRandRange(-1.f, 1.f) * Hf.Y * k, Z0 + z)) * G; }); }
	if (const int32 b = Bin(); b >= 0) { const FTransform G(FRotator(0, City->Things[b].Yaw, 0), FVector(City->Things[b].P, City->Body().DeckZ)); Pile(Bunk, BunkMax, BunkSlot, BunkKind, 130, [&](FRandomStream& R, float a) { const float k = 42 + 54 * a; return FTransform(FRotator(R.FRandRange(-25.f, 25.f), R.FRandRange(0.f, 360.f), 0), FVector(R.FRandRange(-k, k), R.FRandRange(-k, k) * .9f, 46 + a * 66)) * G; }); }
}
FString FCityCrane::Tell(bool& bWarn)
{
	// The one line at the bottom while the bucket is on.
	bWarn = false; if (SwapT > 0) return TEXT("Changing heads"); if (bAuto) return Trip < 3 ? InBunk() > BunkMax - 60 ? TEXT("Waiting for the sorter     [R] Take over") : TEXT("Going home to empty     [R] Take over") : TEXT("Back to the hole     [R] Take over"); if (bBite) return TEXT("Biting"); if (bSpill) return TEXT("Emptying");
	if (InGrab() >= 1) { if (OverDeck()) return OverBin() ? TEXT("[E] Empty it into the hopper") : TEXT("The drop hopper is over there"); return TEXT("[R] Send it home     [E] Drop it here"); }
	if (OverDeck()) { FString T = CanSwap() ? TEXT("[Q] Change to the hook") : TEXT(""); if (!HoleAt.IsNearlyZero()) T += T.IsEmpty() ? TEXT("[R] Back to the last hole") : TEXT("     [R] Back to the last hole"); return T.IsEmpty() ? FString(TEXT("Take it over the side")) : T; } if (Jaw < .5f) return TEXT("[E] Open the jaws");
	return Bottom() <= City->Ground(FVector2D(City->Frame().Out(FVector(FVector2D(Tip()), 0)))) + 55 ? TEXT("[E] Bite") : TEXT("Lower it into the pile");
}
