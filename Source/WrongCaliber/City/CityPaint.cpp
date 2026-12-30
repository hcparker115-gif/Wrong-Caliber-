// Painting the ship: ready-made liveries, mixing your own, and handing the result to every part that takes paint.
#include "City/CityPaint.h"
#include "City/CityCrawler.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "Camera/CameraComponent.h"
#include "Game/WCFx.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
using FP = FCityPaint;

struct FCityLivery { const TCHAR* Name; const TCHAR* Note; FColor K[FP::Coats]; uint8 Finish; };
static const FColor GIssued[FP::Coats] = {FColor(70, 89, 79), FColor(189, 140, 50), FColor(206, 199, 170)};
static const FCityLivery GLiveries[] = {
	{TEXT("As issued"), TEXT("Service green. Chosen by a committee, twice"), {GIssued[0], GIssued[1], GIssued[2]}, 1},
	{TEXT("Night shift"), TEXT("Nearly black. Mind the edges"), {FColor(36, 40, 43), FColor(222, 112, 41), FColor(69, 75, 76)}, 1},
	{TEXT("Tea service"), TEXT("Shows everything. That is rather the point of it"), {FColor(216, 206, 174), FColor(121, 46, 40), FColor(130, 121, 101)}, 2},
	{TEXT("Clear skies pending"), TEXT("A cheerful blue, issued in advance of the weather"), {FColor(181, 203, 213), FColor(243, 241, 231), FColor(99, 120, 134)}, 1},
	{TEXT("Municipal property"), TEXT("If found, return to the nearest road"), {FColor(83, 107, 92), FColor(221, 172, 67), FColor(55, 72, 66)}, 1},
	{TEXT("Return to sender"), TEXT("Post office red, after a few winters"), {FColor(134, 62, 53), FColor(227, 213, 175), FColor(70, 62, 58)}, 1},
	{TEXT("Dust included"), TEXT("Forty drums of it were going spare"), {FColor(175, 149, 109), FColor(74, 66, 55), FColor(116, 99, 77)}, 0},
	{TEXT("Last ferry"), TEXT("For a ship that has never met a harbour"), {FColor(50, 75, 99), FColor(225, 187, 99), FColor(114, 133, 137)}, 2},
	{TEXT("Management reserve"), TEXT("Plum. Nobody was consulted"), {FColor(89, 68, 85), FColor(196, 164, 120), FColor(62, 56, 66)}, 2},
	{TEXT("On our way"), TEXT("Orange, so that somebody finds you"), {FColor(175, 82, 37), FColor(229, 217, 186), FColor(66, 75, 74)}, 1},
	{TEXT("Primer is final"), TEXT("The paint was going to follow"), {FColor(117, 124, 125), FColor(45, 56, 58), FColor(80, 92, 96)}, 0},
	{TEXT("Fire station"), TEXT("They will hear you coming, and now they will see you"), {FColor(142, 30, 24), FColor(214, 206, 184), FColor(60, 60, 62)}, 2},
	{TEXT("Wasp"), TEXT("Nobody argues with a wasp this size"), {FColor(40, 38, 36), FColor(226, 168, 22), FColor(226, 168, 22)}, 2},
	{TEXT("Regrettable pink"), TEXT("There was a mix-up at the paint shop. It grew on us"), {FColor(206, 104, 134), FColor(232, 214, 196), FColor(96, 58, 84)}, 2},
};
int32 FP::Liveries() { return UE_ARRAY_COUNT(GLiveries); }
const TCHAR* FP::LiveryName(int32 i) { return i < 0 || i >= Liveries() ? TEXT("Your own") : GLiveries[i].Name; }
const TCHAR* FP::LiveryNote(int32 i) { return i < 0 || i >= Liveries() ? TEXT("Nobody else has this one") : GLiveries[i].Note; }
const TCHAR* FP::CoatName(int32 c) { static const TCHAR* N[] = {TEXT("BODY"), TEXT("TRIM"), TEXT("PANELS")}; return N[FMath::Clamp(c, 0, 2)]; }
const TCHAR* FP::FinishName(int32 f) { static const TCHAR* N[] = {TEXT("Chalky"), TEXT("Service"), TEXT("Satin"), TEXT("Waxed")}; return N[FMath::Clamp(f, 0, Finishes - 1)]; }
FColor FP::Mix(float H, float S, float V) { const FLinearColor Q = FLinearColor(FMath::Clamp(H, 0.f, 1.f) * 359.9f, S, V).HSVToLinearRGB(); auto b = [](float v) { return uint8(FMath::Clamp(FMath::RoundToInt(v * 255), 0, 255)); }; return FColor(b(Q.R), b(Q.G), b(Q.B)); }
FColor FP::Color(int32 k) const { return Mix(C[k][0], C[k][1], C[k][2]); }
void FP::Set(int32 k, FColor Q) { const FLinearColor H = FLinearColor(Q.R / 255.f, Q.G / 255.f, Q.B / 255.f).LinearRGBToHSV(); C[k][0] = H.R / 359.9f; C[k][1] = H.G; C[k][2] = H.B; bOwn[k] = true; }
FP::FCityPaint() { for (int32 k = 0; k < Coats; ++k) { Set(k, GIssued[k]); bOwn[k] = k != Panel; } }      // body and trim always go on, so that every part of her agrees
bool FP::Same(const FP& O) const { if (Finish != O.Finish) return false; for (int32 k = 0; k < Coats; ++k) if (bOwn[k] != O.bOwn[k] || (bOwn[k] && Color(k) != O.Color(k))) return false; return true; }
FP FP::Livery(int32 i) { FP P; if (i <= 0 || i >= Liveries()) return P; for (int32 k = 0; k < Coats; ++k) P.Set(k, GLiveries[i].K[k]); P.Finish = GLiveries[i].Finish; return P; }
int32 FP::Which() const { for (int32 i = 0; i < Liveries(); ++i) if (Same(Livery(i))) return i; return -1; }

void AWCCity::Repaint()
{
	static const FName N[] = {TEXT("Main"), TEXT("Trim"), TEXT("Panel")}; static const float Gloss[] = {1.25f, 1, .72f, .42f};
	auto* M = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/WC/Materials/MPC_Rig.MPC_Rig")); if (!M) return;
	for (int32 k = 0; k < FP::Coats; ++k) { FLinearColor Q = FLinearColor::FromSRGBColor(Paint.Color(k)); Q.A = Paint.bOwn[k] ? 1 : 0; UKismetMaterialLibrary::SetVectorParameterValue(this, M, N[k], Q); }
	UKismetMaterialLibrary::SetScalarParameterValue(this, M, TEXT("Finish"), Gloss[FMath::Min<int32>(Paint.Finish, FP::Finishes - 1)]);
}

// ---------------------------------------------------------------- the paint shop: outside, looking back at her
void AWCCityPlayer::SetPaint(bool b)
{
	AWCCity* C = GM->City; C->bPaintAsk = false; if (b == bPaint) return; if (b && Where != ECityWhere::Aboard) { GM->Toast(TEXT("The paint is on the deck. Step aboard first")); return; }
	if (b) { SetOpen(0); SetPlan(false); SetBuild(false); if (bShop) SetShop(false); PaintRow = 0; PaintWas = C->Paint; PaintFar = 1.25f; PaintHeld = 0; Look(C->Frame().Yaw + 142, -20); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } else Look(C->Frame().Yaw + 160, -4);
	bPaint = b;
}
void AWCCityPlayer::Painting(float Dt)
{
	AWCCity* C = GM->City; FP& Q = C->Paint; if (Where != ECityWhere::Aboard) { SetPaint(false); return; } auto Is = [&](const FKey& A, const FKey& B) { return Pressed(A) || Pressed(B); }; auto Hold = [&](const FKey& A, const FKey& B) { return Down(A) || Down(B); };
	const int32 Step = int32(Is(EKeys::S, EKeys::Down)) - int32(Is(EKeys::W, EKeys::Up)), Side = int32(Is(EKeys::D, EKeys::Right)) - int32(Is(EKeys::A, EKeys::Left)), Lean = int32(Hold(EKeys::D, EKeys::Right)) - int32(Hold(EKeys::A, EKeys::Left));
	if (Step) { PaintRow = (PaintRow + Step + FP::Rows) % FP::Rows; PaintHeld = 0; GM->Fx->PlayUI(TEXT("XP_Tick"), .15f); }
	bool bNew = false;
	if (PaintRow == 0 && Side) { const int32 n = FP::Liveries(), w = Q.Which(); Q = FP::Livery(w < 0 ? (Side > 0 ? 0 : n - 1) : (w + Side + n) % n); bNew = true; }
	else if (PaintRow == FP::Rows - 1 && Side) { Q.Finish = uint8((Q.Finish + Side + FP::Finishes) % FP::Finishes); bNew = true; }
	else if (PaintRow > 0 && PaintRow < FP::Rows - 1)
	{
		// One tap is one step. Held down it runs, faster the longer it is held.
		const int32 k = (PaintRow - 1) / 3, a = (PaintRow - 1) % 3; PaintHeld = Lean ? PaintHeld + Dt : 0; const float By = Side * .01f + (Lean && PaintHeld > .3f ? Lean * Dt * FMath::Min(.45f, .12f + PaintHeld * .12f) : 0.f);
		if (By != 0) { float& v = Q.C[k][a]; v = a == 0 ? FMath::Frac(v + By + 1) : FMath::Clamp(v + By, a == 2 ? .06f : 0.f, a == 2 ? .92f : 1.f); Q.bOwn[k] = true; bNew = true; }
	}
	if (Pressed(EKeys::X)) { Q = PaintWas; bNew = true; } if (bNew) { C->Repaint(); if (Side) GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); }
	if (Pressed(EKeys::MouseScrollUp)) PaintFar = FMath::Max(.55f, PaintFar * .88f); if (Pressed(EKeys::MouseScrollDown)) PaintFar = FMath::Min(2.6f, PaintFar / .88f);
	if (Pressed(EKeys::E) || Pressed(EKeys::RightMouseButton)) { if (!Q.Same(PaintWas)) { GM->Fx->PlayUI(TEXT("Unlock_Chime"), .4f); GM->Toast(FString::Printf(TEXT("%s. Mind the wet bits."), FP::LiveryName(Q.Which()))); } SetPaint(false); return; }
	const FCityFrame& F = C->Frame(); FRotator R = GetControlRotation(); R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(float(R.Pitch)), -75.f, -5.f); R.Roll = 0; if (auto* PC = GetController()) PC->SetControlRotation(R);
	const float Far = FMath::Max(Ship::HalfL, Ship::HalfW) * 1.7f * PaintFar; WantFov = 52; Camera->SetWorldLocationAndRotation(F.Out(FVector(0, 0, 420)) - R.Vector() * Far - FRotationMatrix(R).GetScaledAxis(EAxis::Y) * Far * .15f, R);
}
