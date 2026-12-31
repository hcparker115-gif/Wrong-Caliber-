#include "City/CityDrone.h"
#include "City/CityPlaces.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
#include "Game/WCPlayer.h"
#include "GameFramework/PlayerController.h"
using namespace wc;

const TCHAR* FCityDrone::Name(EDroneHead H) { static const TCHAR* N[] = {TEXT("Cargo grab"), TEXT("Survey head"), TEXT("Ammunition crate")}; return N[int(H)]; }
void FCityDrone::Begin(AWCCity* C) { City = C; }
int32 FCityDrone::Cradle() const { for (int32 i = 0; i < City->Things.Num(); ++i) if (City->Things[i].Is(ECityThing::Cradle)) return i; return -1; }
void FCityDrone::Give()
{
	// One comes out of a box and finds a free spot on deck by itself, as far aft as there is room. After that it is yours to move.
	if (S != None) return; S = Packed; if (Cradle() >= 0 || City->Spare[int(ECityThing::Cradle)] > 0) return; for (double x = -City->Body().HalfL + 150; x < City->Body().HalfL - 150; x += 50) for (double y : {0., 150., -150., 300., -300., 450., -450., 550., -550.}) for (float w : {0.f, 90.f}) if (City->CanPut(ECityThing::Cradle, FVector2D(x, y), w)) { City->Put(ECityThing::Cradle, FVector2D(x, y), w); return; }
	++City->Spare[int(ECityThing::Cradle)];
}
FVector FCityDrone::Pad() const { const int32 i = Cradle(); return i < 0 ? City->Frame().Out(FVector(0, 0, City->Body().DeckZ + 400)) : City->Frame().Out(FVector(City->Things[i].P, City->Body().DeckZ + Stand)); }
float FCityDrone::PadYaw() const { const int32 i = Cradle(); return City->Frame().Yaw + (i < 0 ? 0 : City->Things[i].Yaw); }
float FCityDrone::Floor(const FVector& Q, bool bHome) const
{
	// The ground, or the top of whatever stands there. Over the ship it keeps clear of masts and people, except above its own cradle.
	float Z = City->Ground(FVector2D(Q)); auto In = [&](const FCityBlock& B, double Grow) { const FVector2D q = CityTurn(FVector2D(Q) - B.C, -B.Yaw); return FMath::Abs(q.X) < B.Half.X + Grow && FMath::Abs(q.Y) < B.Half.Y + Grow; };
	for (auto& B : City->Walls()) if (B.High > Z && !B.bHollow && In(B, 130)) Z = B.High; Z = FMath::Max(Z, CityPlaces::Floor(Q, 120, 100)); if (In(City->HullBlock(City->Frame()), 130)) { const float Near = float(FVector::Dist2D(Q, Pad())); Z = City->Body().DeckZ + (Near < 60 || bHome ? Stand : 380); } return Z;
}
bool FCityDrone::Start(FString& Why)
{
	if (S == None) { Why = TEXT("Nobody has sent you a drone yet"); return false; } if (Cradle() < 0) { Why = TEXT("Its cradle is in the kit. Stand it on deck  [B]"); return false; } if (Out()) { Why = TEXT("It is still on its way home"); return false; } if (Charge < .25f) { Why = FString::Printf(TEXT("Charging. %.0f%%"), Charge * 100); return false; }
	S = Starting; T = 0; P = Was = Pad(); V = FVector::ZeroVector; Yaw = Want = PadYaw(); return true;
}
void FCityDrone::Swap() { if (S != Parked && S != Starting) return; if (Rounds > 0) City->PutBack(Kind, Rounds, 0); Rounds = 0; Head = EDroneHead((int(Head) + 1) % int(EDroneHead::Count)); City->FxPlay(TEXT("Purchase_Clunk"), P, .5f); }
void FCityDrone::Move(float Dt, const FVector& Go, float Top)
{
	// It leans into where it is going, and takes a moment to stop. Heavier is slower.
	const FVector To = Go.GetClampedToMaxSize(1) * FVector(Top, Top, Top * .45f); V = FMath::VInterpTo(V, To, Dt, Loaded() ? 1.5f : 2.2f); FVector N = P + V * Dt; const bool bHome = S == Homing || S == Landing;
	auto Off = [&](const FCityBlock& B) { FVector2D q = CityTurn(FVector2D(N) - B.C, -B.Yaw); const FVector2D h = B.Half + FVector2D(135, 135); if (FMath::Abs(q.X) >= h.X || FMath::Abs(q.Y) >= h.Y) return; const double px = h.X - FMath::Abs(q.X), py = h.Y - FMath::Abs(q.Y); if (px < py) q.X += q.X > 0 ? px : -px; else q.Y += q.Y > 0 ? py : -py; const FVector2D w = B.C + CityTurn(q, B.Yaw); N.X = w.X; N.Y = w.Y; if (V.Size2D() > 500) City->FxPlay(TEXT("Wall_Hit"), N, .4f); V.X *= .3; V.Y *= .3; };
	for (auto& B : City->Walls()) if (!B.bHollow && N.Z < B.High + 10 && N.Z < B.High - 40 + 60) Off(B);
	if (auto Hit = [](const FVector& X) { return CityPlaces::Stops(X, 100, 70, 105); }; Hit(N) && !Hit(P)) { const FVector X(N.X, P.Y, P.Z), Y(P.X, N.Y, P.Z), U(P.X, P.Y, N.Z); if (V.Size2D() > 500) City->FxPlay(TEXT("Wall_Hit"), N, .4f); N = !Hit(X) ? X : !Hit(Y) ? Y : !Hit(U) ? U : P; V *= .3; } if (!bHome && N.Z < City->Body().DeckZ - 60) Off(City->HullBlock(City->Frame()));
	Under = Floor(N, bHome); const float Low = Under + (S == Landing ? 0 : Loaded() || Head == EDroneHead::Ammo ? 34 : 20), Hi = Under + 7000; if (N.Z < Low) { N.Z = S == Landing ? Low : FMath::Max(N.Z, FMath::FInterpTo(P.Z, double(Low), double(Dt), 9.)); V.Z = FMath::Max(0., V.Z); } if (N.Z > Hi) { N.Z = FMath::Max(double(Hi), N.Z - 600 * Dt); V.Z = FMath::Min(0., V.Z); } P = N;
}
void FCityDrone::Advance(float Dt)
{
	if (S == None) return; if (!Body) Make(); T += Dt; const bool bHas = Cradle() >= 0; if (!Out()) S = bHas ? Parked : Packed; const float Need = S == Starting ? FMath::Min(.62f, T * .4f) : S == Flying || S == Homing ? .74f + .14f * float(FMath::Clamp(V.Z / 500, -.6, 1.)) + (Loaded() ? .1f : 0) + .05f * FMath::Min(1.f, float(V.Size2D()) / 1500) : S == Landing ? .6f : 0;
	Rpm = FMath::FInterpConstantTo(Rpm, Need, Dt, Need > Rpm ? .5f : .22f);      // they take four seconds to stop, as they should
	if (S == Parked)
	{
		P = Was = Pad(); Yaw = Want = PadYaw(); V = FVector::ZeroVector; Charge = FMath::Min(1.f, Charge + Dt / Refill); Under = City->Body().DeckZ;
		// The crate fills itself from the bins with whatever the crew carries.
		if (Head == EDroneHead::Ammo && Kind != Round::Count && Rounds < Crate && City->Bins[int(Kind)] > 200) { const int32 n = FMath::Min(Crate - Rounds, FMath::Max(1, int32(Dt * 160))); Rounds += n; City->Bins[int(Kind)] -= n; }
	}
	else if (S == Starting) { P = Pad(); if (Rpm >= .6f) { S = Flying; T = 0; V = FVector(0, 0, 260); City->FxDust(P, 160); } }
	else if (S == Flying)
	{
		Yaw += FMath::Clamp(FRotator::NormalizeAxis(Want - Yaw) * FMath::Min(1.f, Dt * 5), -140 * Dt, 140 * Dt); FVector Go = FRotator(0, Yaw, 0).RotateVector(Push); if (T < 1.3f) Go = FVector(0, 0, .8f); Move(Dt, Go, Loaded() ? 1150 : 1800); Charge -= Dt / Endure * (City->Rare(10) ? .5f : 1.f) * (Loaded() ? 1.45f : 1) * (.55f + .45f * FMath::Min(1.f, float(V.Size()) / 900)); if (Charge < .1f) { S = Homing; Charge = FMath::Max(Charge, 0.f); }
	}
	else if (S == Homing)
	{
		// Up, across, and down. It always gets there.
		const FVector H = Pad(); const double D = FVector::Dist2D(P, H); const float Clear = float(FMath::Max(H.Z + 450, double(Under) + 700)); FVector Go(0, 0, FMath::Clamp((Clear - P.Z) / 250, -1., 1.)); if (P.Z > FMath::Min(double(Clear), H.Z + 450) - 200 || D < 200) { const FVector2D X = FVector2D(H - P) / FMath::Max(D, 1.) * FMath::Min(1., D / 700); Go.X = X.X; Go.Y = X.Y; if (D > 300) Want = float(FMath::RadiansToDegrees(FMath::Atan2(X.Y, X.X))); }
		if (D < 260) { Go.Z = FMath::Clamp((H.Z + 330 - P.Z) / 250, -1., 1.); Want = PadYaw(); } Yaw += FMath::Clamp(FRotator::NormalizeAxis(Want - Yaw), -110 * Dt, 110 * Dt); Move(Dt, Go, D > 1500 ? 2400 : 1500); if (D < 25 && P.Z < H.Z + 400 && FMath::Abs(FRotator::NormalizeAxis(PadYaw() - Yaw)) < 4) { S = Landing; T = 0; } if (!bHas) { S = Packed; Rounds = 0; } Charge = FMath::Max(0.f, Charge - Dt / Endure * (City->Rare(10) ? .15f : .3f));
	}
	else if (S == Landing)
	{
		const FVector H = Pad(); P.X = FMath::FInterpTo(P.X, H.X, double(Dt), 5.); P.Y = FMath::FInterpTo(P.Y, H.Y, double(Dt), 5.); Yaw = PadYaw(); V = FVector(0, 0, -FMath::Clamp((P.Z - H.Z) * 1.1, 22., 190.)); P.Z = FMath::Max(H.Z, P.Z + V.Z * Dt); Under = City->Body().DeckZ; if (P.Z <= H.Z + .5) { S = Parked; City->FxPlay(TEXT("Purchase_Clunk"), P, .4f); City->FxDust(P, 120); }
	}
	Gear = FMath::FInterpConstantTo(Gear, S == Flying && High() > 260 ? 0.f : S == Homing && High() > 420 ? 0.f : 1.f, Dt, .8f); if (Out() && High() < 420 && (Dust += Dt) > .35f) { Dust = 0; if (Rpm > .5f && Under < City->Body().DeckZ) City->FxDust(FVector(P.X, P.Y, Under + 10), 150); } Show(Dt);
}
void FCityDrone::Make()
{
	Body = City->GetWorld()->SpawnActor<AActor>(); auto Pin = [&](USceneComponent* To, const FVector& At, const FRotator& R = FRotator::ZeroRotator) { auto* C = NewObject<USceneComponent>(Body); C->SetMobility(EComponentMobility::Movable); if (To) C->SetupAttachment(To); else Body->SetRootComponent(C); C->SetRelativeLocationAndRotation(At, R); C->RegisterComponent(); return C; };
	auto Add = [&](USceneComponent* To, const TCHAR* M, const FTransform& X = FTransform::Identity) -> UStaticMeshComponent* { return WCA::Mesh(M) ? WCA::AddMesh(Body, To, M, X) : nullptr; };
	Root = Pin(nullptr, FVector::ZeroVector); if (!Add(Root, TEXT("DR_Frame"))) WCA::AddBox(Body, Root, FVector(0, 0, 70), FRotator::ZeroRotator, FVector(200, 80, 40), TEXT("M_Hazard"), true, false); auto* Nose = Pin(Root, FVector(97, 0, 81)); Add(Nose, TEXT("DR_Nose")); for (float s : {-1.f, 1.f}) Add(Nose, TEXT("DR_Lamp"), FTransform(FVector(32, 17 * s, -6))); Drum = Pin(Root, FVector(0, 0, 99)); Add(Drum, TEXT("DR_WinchDrum"));
	for (int32 i = 0; i < 4; ++i)
	{
		// Front left, front right, back left, back right. Opposite corners turn the same way.
		const float x = i < 2 ? 1 : -1, y = i % 2 ? 1 : -1; auto* Du = Pin(Root, FVector(80 * x, 63 * y, 89), FRotator(0, y > 0 ? 180 : 0, 0)); Ducts.Add(Du); Add(Du, TEXT("DR_Duct")); auto* Fan = Pin(Du, FVector::ZeroVector); Fans.Add(Fan); Add(Fan, i == 0 || i == 3 ? TEXT("DR_Fan") : TEXT("DR_Fan_R")); if (auto* B = Add(Fan, TEXT("DR_FanBlur"))) if (auto* M = WCA::Mat(TEXT("M_RotorBlur"))) { if (!Smear) { Smear = UMaterialInstanceDynamic::Create(M, Body); } B->SetMaterial(0, Smear); B->SetCastShadow(false); }
		auto* Le = Pin(Root, FVector(80 * x, 76 * y, 60), FRotator(0, x > 0 ? 0 : 180, 0)); Legs.Add(Le); Add(Le, TEXT("DR_Leg"), FTransform(FQuat::Identity, FVector::ZeroVector, FVector(1, i == 1 || i == 2 ? -1 : 1, 1)));
	}
	Tool = Pin(Root, FVector(0, 0, 58)); auto Hang = [&](int32 k, UStaticMeshComponent* C) { if (C) Heads[k].Add(C); return C; }; Hang(0, Add(Tool, TEXT("DR_Grab")));
	for (float s : {1.f, -1.f}) { auto* Sl = Pin(Tool, FVector(24 * s, 0, -10), FRotator(0, s > 0 ? 0 : 180, 0)); Hang(0, Add(Sl, TEXT("DR_Slide"))); Jaws.Add(Sl); auto* Fi = Pin(Tool, FVector(36 * s, 0, -10), FRotator(0, s > 0 ? 0 : 180, 0)); Hang(0, Add(Fi, TEXT("DR_Finger"))); Jaws.Add(Fi); }
	Hang(1, Add(Tool, TEXT("DR_Survey"))); Pan = Pin(Tool, FVector(0, 0, -7)); Hang(1, Add(Pan, TEXT("DR_SurveyPan"))); Hang(1, Add(Pan, TEXT("DR_SurveyTilt"), FTransform(FRotator(-35, 0, 0), FVector(0, 0, -22)))); Hang(2, Add(Tool, TEXT("DR_Crate"))); Hang(2, Add(Tool, TEXT("DR_CrateLid"), FTransform(FVector(-43, 0, -5))));
	Goods = {Add(Tool, TEXT("Fuel_Drum"), FTransform(FRotator(0, 0, 90), FVector(0, -45, -46))), Add(Tool, TEXT("Parts_Crate"), FTransform(FRotator(0, 90, 0), FVector(0, 0, -75)))};
	for (float s : {1.f, -1.f}) { auto* X = NewObject<UTextRenderComponent>(Body); X->SetupAttachment(Tool); X->SetRelativeLocationAndRotation(FVector(43.7f * s, 0, -25), FRotator(0, s > 0 ? 0 : 180, 0)); X->SetWorldSize(6.5f); X->SetHorizontalAlignment(EHTA_Center); X->SetVerticalAlignment(EVRTA_TextCenter); X->SetTextRenderColor(FColor(28, 26, 22)); X->SetCastShadow(false); X->RegisterComponent(); Labels.Add(X); }
}
void FCityDrone::Show(float Dt)
{
	Body->SetActorHiddenInGame(S == Packed); if (S == Packed) return; const FVector Now = Dt > 1e-4f && S != Parked ? (P - Was) / Dt : FVector::ZeroVector; Was = P; const FVector Lo = FRotator(0, -Yaw, 0).RotateVector(S == Flying || S == Homing ? Now : FVector::ZeroVector);
	Lean = FMath::Vector2DInterpTo(Lean, FVector2D(FMath::Clamp(-Lo.X * .0095, -15., 15.), FMath::Clamp(Lo.Y * .0095, -13., 13.)), Dt, 4); const float Bobs = S == Flying || S == Homing ? FMath::Sin(T * 2.1f) * 3 : 0; Body->SetActorLocationAndRotation(P + FVector(0, 0, Bobs), FRotator(Lean.X, Yaw, Lean.Y));
	for (int32 i = 0; i < Fans.Num(); ++i) { const double Go = (i == 0 || i == 3 ? -1. : 1.) * Rpm * 2650 * (1 + .03 * i) * Dt; Turned[i] += Go; Fans[i]->SetRelativeRotation(FRotator(0, FMath::Fmod(Turned[i], 360.), 0)); Ducts[i]->SetRelativeRotation(FRotator(float(FMath::Clamp(Lean.X * .45, -7., 7.)) * (i % 2 ? -1 : 1), i % 2 ? 180 : 0, 0)); }
	if (Smear) Smear->SetScalarParameterValue(TEXT("Fade"), .42f * FMath::SmoothStep(.25f, .8f, Rpm));
	for (int32 i = 0; i < Legs.Num(); ++i) Legs[i]->SetRelativeRotation(FQuat(FRotator(0, i < 2 ? 0 : 180, 0)) * FQuat(FRotator(-82 * (1 - FMath::SmoothStep(0.f, 1.f, Gear)), 0, 0)));
	auto See = [](USceneComponent* C, bool b) { if (C && C->IsVisible() != b) C->SetVisibility(b, true); }; for (int32 k = 0; k < 3; ++k) for (auto* C : Heads[k]) See(C, k == int(Head)); See(Goods[0], Carry == 0); See(Goods[1], Carry > 0);
	Grip = FMath::FInterpConstantTo(Grip, Head != EDroneHead::Grab ? 0.f : Carry == 0 ? 20.f : Carry > 0 ? 20.f : Flown() && High() < 420 ? 42.f : 4.f, Dt, 60); if (Jaws.Num() == 4) for (int32 i = 0; i < 4; ++i) Jaws[i]->SetRelativeLocation(FVector((i < 2 ? 1 : -1) * (i % 2 ? 36 + Grip : 24 + Grip / 2), 0, -10)); Pan->SetRelativeRotation(FRotator(0, Out() ? FMath::Fmod(T * 40, 360.f) : 0, 0)); Drum->AddLocalRotation(FRotator(0, 0, 0));
	const int32 L = Head == EDroneHead::Ammo && Rounds > 0 ? int32(Kind) : -1; if (L != LabelShown) { LabelShown = L; for (auto* X : Labels) { X->SetText(L < 0 ? FText::GetEmpty() : WCA::RoundName(Kind)); X->SetVisibility(L >= 0); } }
}

// ---------------------------------------------------------------- the handset
void AWCCityPlayer::SetFly(bool b)
{ if (b) SelfYaw = GetControlRotation().Yaw - (Rides() ? GM->City->Frame().Yaw : 0);
	auto& Q = GM->City->Drone; if (b == bFly) return; if (b) { FString Why; if (Where == ECityWhere::Crane || Where == ECityWhere::Gun || Where == ECityWhere::Helm || (Where == ECityWhere::Cart && FMath::Abs(CartV) > 120) || BoxN > 0 || Rung >= 0) Why = TEXT("Both hands, please"); if (Q.S == FCityDrone::Parked && Q.Rounds <= 0) Q.Kind = Mine(); if (Why.IsEmpty()) Q.Start(Why); if (!Why.IsEmpty()) { GM->Toast(Why); GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); return; } SetPlan(false); SetBuild(false); SetMap(false); CartV = 0; FlyBody = GetController() ? GetController()->GetControlRotation() : FRotator::ZeroRotator; Look(Q.PadYaw(), -12); FlyCam = Q.P; FlyHP = HP; }
	else { Q.Home(); Look(FlyBody.Yaw, float(FRotator::NormalizeAxis(FlyBody.Pitch))); } bFly = b; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .35f);
}
void AWCCityPlayer::Fly(float Dt)
{
	auto& Q = GM->City->Drone; if (!Q.Flown()) { if (Q.S == FCityDrone::Homing) GM->Toast(TEXT("Low battery. It is finding its own way home.")); SetFly(false); return; } const FRotator Vw = GetController() ? GetController()->GetControlRotation() : FRotator::ZeroRotator; Q.Want = Vw.Yaw;
	Q.Push = bShop ? FVector::ZeroVector : FVector(float(Down(EKeys::W)) - float(Down(EKeys::S)), float(Down(EKeys::D)) - float(Down(EKeys::A)), float(Down(EKeys::SpaceBar)) - float(Down(EKeys::C) || Down(EKeys::LeftControl))); if (Pressed(EKeys::V)) bNose = !bNose; if (Pressed(EKeys::Q)) { if (Q.S == FCityDrone::Starting) { if (Q.Rounds <= 0) Q.Kind = Mine(); Q.Swap(); } else GM->Toast(TEXT("Heads are changed in the cradle, before take-off")); }
	const double Far = FVector::Dist2D(Q.P, Feet()); const bool bE = Pressed(EKeys::E) && Act <= 0; const FCityFrame& F = GM->City->Frame(); const FVector l = F.In(Q.P); const bool bShip = FMath::Abs(l.X) < Ship::HalfL + 250 && FMath::Abs(l.Y) < Ship::HalfW + 250; Near = -1; if (HP < FlyHP - 1) { GM->Toast(TEXT("Something is chewing on you. The real you.")); FlyHP = HP; }
	if (Q.S == FCityDrone::Starting) Prompt = FString::Printf(TEXT("Spinning up     %s     [Q] Change head"), FCityDrone::Name(Q.Head));
	else if (Q.Head == EDroneHead::Grab && Q.Carry < 0) { Near = GM->LootNear(Q.P, 330); if (Near >= 0) { const FVector& X = GM->Land->Loot[Near].P; const bool bReach = Q.P.Z - X.Z < 330; Prompt = !bReach ? TEXT("Lower  [C]") : GM->Land->Loot[Near].Kind ? TEXT("[E] Pick up the crate") : TEXT("[E] Pick up the drum"); if (bReach && bE) { Q.Carry = GM->Land->Loot[Near].Kind; GM->TakeLoot(Near); Near = -1; Act = .4f; GM->Fx->Play(TEXT("Purchase_Clunk"), 1, Q.P, .6f, .1f, 4000); } } }
	else if (Q.Head == EDroneHead::Grab)
	{
		const bool bTruck = !bDocked && FVector::Dist2D(Q.P, CartP) < 420, bRoom = Q.Carry == 0 ? Drums() < 1 : Cargo.Num() - Drums() < 2; Prompt = bTruck ? bRoom ? TEXT("[E] Set it down in the truck") : TEXT("The truck is full") : bShip ? TEXT("[E] Set it down aboard") : TEXT("[E] Let go");
		if (bE && (!bTruck || bRoom)) { if (bTruck) Cargo.Add(Q.Carry); else if (bShip) GM->Bring({Q.Carry}); else GM->GiveBack({Q.Carry}, Q.P); Q.Carry = -1; Act = .4f; GM->Fx->Play(TEXT("Purchase_Clunk"), 1, Q.P, .6f, .1f, 4000); }
	}
	else if (Q.Head == EDroneHead::Ammo && Q.Rounds > 0)
	{
		const int32 Want_ = PocketMax() - Pocket; if (Far < 900) { Prompt = Q.Kind != Mine() ? TEXT("Wrong caliber. It does happen.") : Want_ > 0 ? TEXT("[E] Drop yourself some ammunition") : TEXT("Your pockets are full"); if (bE && Q.Kind == Mine() && Want_ > 0) { const int32 n = FMath::Min(Want_, Q.Rounds); Pocket += n; Q.Rounds -= n; Act = .4f; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 2500); } }
	}
	if (Prompt.IsEmpty()) { if (Far > FCityDrone::Range * .85) { Prompt = TEXT("Signal is going. Turn back."); PromptColor = FLinearColor(1, .5f, .3f); } else if (Q.T < 9) Prompt = TEXT("[Space] Up   [C] Down   [V] Nose camera   [N] Send it home"); } if (Far > FCityDrone::Range) { GM->Toast(TEXT("Signal lost. It is on its way home.")); SetFly(false); return; }
	// From just behind it, or out of its own eye.
	const FVector At = Q.P + FVector(0, 0, 90); FlyCam = FMath::VInterpTo(FlyCam, At, Dt, 12); if (FVector::DistSquared(FlyCam, At) > 250000) FlyCam = At; if (bNose) { Camera->SetWorldLocationAndRotation(Q.P + FRotator(0, Q.Yaw, 0).RotateVector(FVector(150, 0, 78)), FRotator(Vw.Pitch, Vw.Yaw, 0)); WantFov = 95; } else { FVector E = FlyCam - Vw.Vector() * 640; E.Z = FMath::Max(E.Z, GM->Field->HeightAt(E.X, E.Y) + 60.); Camera->SetWorldLocationAndRotation(E, (FlyCam + FVector(0, 0, 40) - E).Rotation()); }
}

void AWCCityMode::Flown(float Real)
{
	// Unpack it, spin it up, and prove that the rotors turn: each the right way, faster in a climb, and slowly to a stop at home.
	static float At = 0, T0 = 0, R0 = 0, Hi = 0; static int32 K = 0, k0 = 0; static double A0[4]; static float Ch = 0; At += Real; auto* P = Player(); AWCCity* C = City; if (!P || At < 4) return; auto& Q = C->Drone; P->HP = 100; C->HouseHP = C->HouseMax(); Mobs->Clear(); const FCityFrame& F = C->Frame(); auto Next = [&] { ++K; T0 = At; }; const float S = At - T0; auto Once = [&](float t) { return S >= t && S - Real < t; };
	auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { CityNote(FString::Printf(TEXT("DRONE %s %s | state %d at %.0f %.0f %.0f, %.0f up, rpm %.2f, charge %.2f, carry %d, rounds %d, '%s' %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, int32(Q.S), Q.P.X, Q.P.Y, Q.P.Z, Q.High(), Q.Rpm, Q.Charge, Q.Carry, Q.Rounds, *P->Prompt, *More)); }; auto Tap = [&](const FKey& X) { P->GhostTap.Add(X); };
	auto Cam = [&](const FVector& A, float Fov = 55) { bWatch = true; CineAt = Q.P + FRotator(0, Q.Yaw, 0).RotateVector(A); CineLook = (Q.P + FVector(0, 0, 60) - CineAt).Rotation(); CineFov = Fov; };
	switch (K)
	{
	case 0: Q.Give(); Next(); break;
	case 1: if (Once(1)) Is(TEXT("a cradle finds room on deck"), Q.Cradle() >= 0 && Q.S == FCityDrone::Parked); if (S > 1 && S < 2.5f) Cam(FVector(330, -290, 200)); if (Once(2)) Snap(TEXT("d_parked")); if (Once(2.6f)) { bWatch = false; Is(TEXT("rotors stand still"), Q.Rpm <= 0); for (int32 i = 0; i < 4; ++i) A0[i] = Q.Turned[i]; Tap(EKeys::N); } if (Once(3.4f)) { R0 = Q.Rpm; Is(TEXT("spins up before it lifts"), P->bFly && Q.S == FCityDrone::Starting && Q.Rpm > .1f && FVector::Dist(Q.P, Q.Pad()) < 1); } if (Q.S == FCityDrone::Flying) { const bool b = Q.Turned[0] < A0[0] && Q.Turned[3] < A0[3] && Q.Turned[1] > A0[1] && Q.Turned[2] > A0[2]; Is(TEXT("each corner turns its own way"), b); Next(); } if (S > 9) { Is(TEXT("took off"), false); K = 99; } break;
	// Four frames one after the other, close: the blades have to be somewhere else in each.
	case 2: P->Ghost.Add(EKeys::SpaceBar); Hi = FMath::Max(Hi, Q.Rpm); if (S > 2) Cam(FVector(210, -190, 260), 50); if (k0 < 4 && S > 2.4f + k0 * .37f) Snap(FString::Printf(TEXT("d_spin%d"), k0++)); if (S > 4) { bWatch = false; P->Ghost.Reset(); Is(TEXT("climbs, and works harder at it"), Q.High() > 500 && Hi > .8f, FString::Printf(TEXT("most %.2f"), Hi)); Next(); } break;
	case 3: if (Once(.1f)) P->Look(F.Yaw + 90, -14); P->Ghost.Add(EKeys::W); if (Once(3)) Snap(TEXT("d_chase")); if (S > 3.4f && S < 4.6f) Cam(FVector(40, -480, 40)); if (Once(4)) Snap(TEXT("d_lean")); if (S > 4.6f) bWatch = false; if (S > 5) { P->Ghost.Reset(); Is(TEXT("flies out over the pile"), FMath::Abs(F.In(Q.P).Y) > 2500 && P->Where == ECityWhere::Aboard); Next(); } break;
	case 4: if (Once(.1f)) { int32 b = -1; double Bd = 1e12; for (int32 i = 0; i < Land->Loot.Num(); ++i) if (!Land->Loot[i].bGone && Land->Loot[i].Kind == 0) if (const double d = FVector::Dist2D(Land->Loot[i].P, F.Out(FVector::ZeroVector)); d < Bd) { Bd = d; b = i; } if (b >= 0) { Q.P = Land->Loot[b].P + FVector(60, 0, 700); Q.V = FVector::ZeroVector; } P->Look(F.Yaw, -35); } P->Ghost.Add(EKeys::C); if (P->Near >= 0 && P->Prompt.Contains(TEXT("[E]"))) { P->Ghost.Reset(); Snap(TEXT("d_over")); Tap(EKeys::E); Next(); } if (S > 9) { Is(TEXT("finds the drum"), false); Next(); } break;
	case 5: P->Ghost.Add(EKeys::SpaceBar); if (Once(1)) Is(TEXT("lifts the drum"), Q.Carry == 0); if (S > 1.5f) Cam(FVector(330, -330, 20)); if (Once(2)) Snap(TEXT("d_drum")); if (S > 3) { bWatch = false; P->Ghost.Reset(); Ch = float(C->Fuel); C->Fuel = FMath::Max(0., C->Fuel - 60000); Ch = float(C->Fuel); Q.P = F.Out(FVector(0, 0, C->Body().DeckZ + 900)); Q.V = FVector::ZeroVector; Next(); } break;
	case 6: if (Once(.6f)) Tap(EKeys::E); if (Once(1.2f)) { Is(TEXT("sets it down aboard"), Q.Carry < 0 && C->Fuel > Ch + 1000); Q.P += FVector(0, 3000, 300); Tap(EKeys::N); Next(); } break;
	case 7: if (Q.S == FCityDrone::Landing && FMath::Abs(S - Real) > .1f) { Cam(FVector(330, -290, 200)); static bool b = false; if (!b) { b = true; Snap(TEXT("d_land")); } } if (Q.S == FCityDrone::Parked) { bWatch = false; R0 = Q.Rpm; Is(TEXT("comes home by itself"), !P->bFly && FVector::Dist(Q.P, Q.Pad()) < 2); Is(TEXT("still turning when it lands"), R0 > .3f); Next(); } if (S > 25) { Is(TEXT("comes home by itself"), false); Next(); } break;
	case 8: if (Once(1)) Is(TEXT("winds down slowly"), Q.Rpm < R0 && Q.Rpm > .05f); if (S > 5) { Is(TEXT("and stops"), Q.Rpm <= 0 && Q.Charge > .3f); C->Bins[int(P->Mine())] = 2000; P->Pocket = 0; Tap(EKeys::N); Next(); } break;
	case 9: if (Once(.4f)) Tap(EKeys::Q); if (Once(.7f)) Tap(EKeys::Q); if (Once(1)) { Is(TEXT("changes heads in the cradle"), Q.Head == EDroneHead::Ammo); P->GhostTap.Add(EKeys::N); } if (S > 8 && Q.S == FCityDrone::Parked && Q.Rounds >= FCityDrone::Crate) { static bool bOnce = false; if (!bOnce) Is(TEXT("the crate fills from the bins"), true); bOnce = true; Cam(FVector(260, -120, 90), 45); if (S > 9.5f) { Snap(TEXT("d_crate")); Next(); } } else if (S > 16) { Is(TEXT("the crate fills from the bins"), false); Next(); } break;
	case 10: if (Once(.4f)) P->L = F.In(Q.Pad()) + FVector(250, 0, 0); if (Once(.6f)) { bWatch = false; Tap(EKeys::N); } if (Q.S == FCityDrone::Flying && Q.T > 1.6f && P->Prompt.Contains(TEXT("[E]"))) Tap(EKeys::E); if (P->Pocket > 0) { Is(TEXT("brings you ammunition"), P->Pocket == P->PocketMax() && Q.Rounds < FCityDrone::Crate); CityNote(FString::Printf(TEXT("DRONE done"))); K = 99; } if (S > 14) { Is(TEXT("brings you ammunition"), false); K = 99; } break;
	}
}
