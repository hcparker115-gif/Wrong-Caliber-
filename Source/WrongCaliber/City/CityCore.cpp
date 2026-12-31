// Phase 16. Something from the middle: a light in an open cradle, and no more fuel. Three cradles fit it, and changing your mind is free.
#include "City/CityCrawler.h"
#include "City/CityLand.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
using namespace wc;

namespace
{
	struct FBit { const TCHAR* Mesh; int8 On; FVector At; };
	const TArray<FBit>& Bits(int32 d)
	{
		static const TArray<FBit> B[3] = {
			{{TEXT("FN_TideClock_Bed"), -1, {0, 0, 0}}, {TEXT("FN_TideClock_Outer"), -1, {0, 0, 310}}, {TEXT("FN_TideClock_Inner"), 1, {0, 0, 0}}, {TEXT("FN_TideClock_Ball"), -1, {0, 0, 310}}, {TEXT("FN_TideClock_Lens"), 3, {0, 0, 0}}},
			{{TEXT("FN_LongDraw_Bed"), -1, {0, 0, 0}}, {TEXT("FN_LongDraw_Leaf"), -1, {-153, 0, 155}}, {TEXT("FN_LongDraw_Leaf"), -1, {-102, 0, 155}}, {TEXT("FN_LongDraw_Leaf"), -1, {-51, 0, 155}}, {TEXT("FN_LongDraw_Leaf"), -1, {0, 0, 155}}, {TEXT("FN_LongDraw_Leaf"), -1, {51, 0, 155}}, {TEXT("FN_LongDraw_Leaf"), -1, {102, 0, 155}}, {TEXT("FN_LongDraw_Leaf"), -1, {153, 0, 155}}, {TEXT("FN_LongDraw_Lens"), -1, {0, 0, 155}}},
			{{TEXT("FN_DeadWeight_Davit"), -1, {0, 0, 0}}, {TEXT("FN_DeadWeight_Drum"), -1, {-350, 0, 84}}, {TEXT("FN_DeadWeight_Chain"), -1, {179, 0, 451}}, {TEXT("FN_DeadWeight_Bob"), -1, {179, 0, 397}}, {TEXT("FN_DeadWeight_Safety"), -1, {-70, 0, 449}}, {TEXT("FN_DeadWeight_Lens"), -1, {179, 0, 87}}}};
		return B[d];
	}
	int32 Which(const FCityThing& T) { return FMath::Clamp(T.V - 1, 0, 2); }
	const FLinearColor Cold(.55f, 1.f, .86f);
}
const TCHAR* AWCCity::CradleName(int32 v) { static const TCHAR* const N[] = {TEXT("Tide Clock"), TEXT("Long Draw"), TEXT("Dead Weight")}; return N[(v % 3 + 3) % 3]; }
void AWCCity::PartsOfCore(FCityThing& T, USceneComponent* N, bool bGhost)
{
	TArray<USceneComponent*> S; for (auto& B : Bits(Which(T)))
	{
		USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(B.On < 0 ? N : S[B.On]); C->SetRelativeLocation(B.At); C->RegisterComponent(); S.Add(C); T.Parts.Add(C); T.Parts.Add(WCA::AddMesh(this, C, B.Mesh, FTransform::Identity));
	}
	T.Moves.Reset(); if (bGhost) return; for (auto* C : S) T.Moves.Add(C);
	auto* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0); L->SetAttenuationRadius(1300); L->SetSourceRadius(60); L->SetLightColor(Cold); L->SetCastShadows(false); L->SetupAttachment(N); L->SetRelativeLocation(FVector(Which(T) == 2 ? 179 : 0, 0, Which(T) == 0 ? 310 : 190)); L->RegisterComponent(); AddInstanceComponent(L); T.Parts.Add(L); T.Moves.Add(L);
}
void AWCCity::NextCradle(FCityThing& T)
{
	T.V = T.V % 3 + 1; DropParts(T); MakeParts(T, RootComponent, false); ++Version; const FVector W = Frame().Out(FVector(T.P, Body().DeckZ + 200)); if (Fx) { Fx->Dust(W, 260); Fx->Play(TEXT("Purchase_Clunk"), 1, W, .7f); } if (Toast) Toast(FString::Printf(TEXT("%s. It does the same work. It looks different doing it"), CradleName(T.V - 1)));
}
FString AWCCity::CoreSay(const FCityThing& T) const { return FString::Printf(TEXT("Power cradle, %s.  Drawing %.0f%%.  Do not lick     [E] Try the %s"), CradleName(T.V - 1), CoreLoad * 100, CradleName(T.V)); }

void AWCCity::Hearts(float Dt)
{
	// How far in the ship has ever been. The catalogue gets a page longer at two rings from the end.
	if (const int32 R = CityLand::Ring(Frame().P); R > Deepest) { Deepest = R; if (R >= 2 && Orders.Done[int(ECityOrder::Upstairs)] && !Orders.Done[int(ECityOrder::Middle)]) { Orders.Next(); if (Announce) Announce(TEXT("FOUR KILOMETRES FROM THE GLOW"), TEXT("The catalogue at the dock has a page it did not have yesterday")); } }
	const bool bWas = bCore; bCore = false; for (auto& T : Things) bCore |= T.Is(ECityThing::Core); if (bCore && !bWas && Time > 3 && Announce) Announce(TEXT("NO MORE FUEL"), TEXT("The ship runs on whatever this is. The drums are yours to keep")); if (!bCore) { CoreLoad = 0; return; }
	Fuel = FMath::Min(FuelMax, Fuel + Dt * FuelMax / 90); static int64 ShotsWas = 0; static float Busy = 0; Busy = FMath::FInterpTo(Busy, FMath::Min(1.f, float(FMath::Max<int64>(0, int64(ShotsFired) - ShotsWas)) / FMath::Max(Dt, .001f) / 45), Dt, 1.5f); ShotsWas = int64(ShotsFired);
	const float Want = FMath::Clamp(.1f + (Moving() ? .25f + .2f * FMath::Min(1.f, FMath::Abs(Drive.V) / Body().Speed) : 0) + (InTray() > 60 ? .15f : 0) + .35f * Busy, 0.f, 1.f), Was = CoreLoad; CoreLoad = FMath::FInterpTo(CoreLoad, Want, Dt, Want > CoreLoad ? 1.6f : .5f);
	const float Tm = float(Time), Roll = FMath::Sin(Tm * .7f) * 5 + (Moving() ? FMath::Sin(Tm * 1.9f) * 5 : 0) + (Drive.bFacing ? 6 : 0), L = CoreLoad;
	for (auto& T : Things) if (T.Is(ECityThing::Core) && T.Moves.Num())
	{
		auto Mv = [&](int32 n, const FVector& Add, const FRotator& R, const FVector& Sc = FVector(1)) { if (T.Moves.IsValidIndex(n) && T.Moves[n]) T.Moves[n]->SetRelativeTransform(FTransform(R, Bits(Which(T))[n].At + Add, Sc)); }; const FVector O = FVector::ZeroVector; const FRotator F = FRotator::ZeroRotator;
		switch (Which(T))
		{
		case 0: T.Turn = FMath::Fmod(T.Turn + Dt * (6 + 60 * L), 360.f); Mv(1, O, FRotator(0, 0, Roll)); Mv(2, O, FRotator(0, 47 * (1 - L), 0)); Mv(3, O, FRotator(0, T.Turn, 0), FVector(1, 1, 1 - .02f * L)); break;
		case 1: for (int32 i = 0; i < 7; ++i) { const float X = (i - 3) * (51 + 16 * FMath::Clamp(L + .03f * FMath::Sin(Tm * 5 + i), 0.f, 1.f)); Mv(1 + i, FVector(X - Bits(1)[1 + i].At.X, 0, 0), F); } break;
		default:
		{
			const float d = 42 * L, p = Roll * .5f, a = FMath::DegreesToRadians(p); const FVector H(179, 0, 451), Bob = H + FRotator(p, 0, 0).RotateVector(FVector(0, 0, -54 - d)), Pt = Bob + FRotator(p, 0, 0).RotateVector(FVector(0, 0, -254)), Q(179, 0, 87), V = Pt - Q; Mv(1, O, FRotator(-70 * L, 0, 0)); Mv(2, O, FRotator(p, 0, 0), FVector(1, 1, (54 + d) / 54)); Mv(3, Bob - Bits(2)[3].At, FRotator(p, 0, 0)); Mv(4, O, FRotator(0, 0, Roll * .6f));
			if (T.Moves.IsValidIndex(5) && T.Moves[5]) T.Moves[5]->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromZ(V.GetSafeNormal()).ToQuat(), Q, FVector(1 + L, 1 + L, FMath::Max(.05, V.Size() / 56)))); break;
		}
		}
		if (auto* Li = Cast<UPointLightComponent>(T.Moves.Last())) Li->SetIntensity((60 + 520 * L) * (1 + .06f * FMath::Sin(Tm * 23) * L));
		// The hairline. It crosses, and then there is more of everything.
		if ((T.Cool -= Dt) <= 0 && Want - Was > .22f && Fx) { T.Cool = 4; auto W = [&](double X, double Z) { return Frame().Out(FVector(T.P + CityTurn(FVector2D(X, 0), T.Yaw), Body().DeckZ + Z)); }; const double Z = Which(T) == 0 ? 310 : 190; Fx->Beam(W(-240, Z), W(240, Z), FLinearColor(3, 4, 3.6f), 1.2f, .35f); Fx->Play(TEXT("Terminal_On"), 1, W(0, Z), .25f); }
	}
}

// ---------------------------------------------------------------- the check   -wcfrom=16 -wccore
void AWCCityMode::Middle(float Real)
{
	static float At = 0, T0 = 0; static int32 K = 0, Me = -1; static double F0 = 0; At += Real; auto* P = Player(); if (!P || At < 5) return; AWCCity* C = City; auto& O = C->Orders; const FCityFrame& F = C->Frame(); const float D = C->Body().DeckZ, S = At - T0; P->HP = 100; C->HouseHP = C->HouseMax(); Mobs->bPressure = false; Mobs->Clear();
	auto On = [&](float t) { return S >= t && S - Real < t; }; auto Next = [&] { ++K; T0 = At; }; auto Is = [&](const TCHAR* N, bool b, const FString& More = FString()) { CityNote(FString::Printf(TEXT("CORE %s %s | %s '%s'"), b ? TEXT("ok  ") : TEXT("FAIL"), N, *More, *P->Prompt)); }; const int32 Mid = int32(ECityOrder::Middle);
	switch (K)
	{
	case 0: if (!O.Done[int(ECityOrder::Upstairs)]) { O.Done[int(ECityOrder::Upstairs)] = true; C->Reward(ECityOrder::Upstairs); C->Attic.Finish(); } C->Deepest = 1; Is(TEXT("not for sale out here"), !O.Open(Mid)); C->Deepest = 2; Is(TEXT("on the page further in"), O.Open(Mid)); O.At = Mid; for (int32 k = 0; k < 3; ++k) O.Load[Mid][k] = O.Now().Wants[k].N; K = 20; T0 = At; break;
	case 20: { static float Tick = 0; if (At < Tick) break; Tick = At + 1; O.At = Mid; for (int32 k = 0; k < 3; ++k) O.Load[Mid][k] = O.Now().Wants[k].N; FString W; if (const bool b = O.Full() && O.Pull(&W); b || S > 70) { Is(TEXT("order goes"), b, W); K = 1; T0 = At; } break; }
	case 1: if (O.Flight == FCityOrders::Landed || S > 90) { Is(TEXT("a cradle in the box"), O.OpenBox() && C->Spare[int(ECityThing::Core)] == 1); for (int32 i = C->Things.Num() - 1; i >= 0; --i) if (CityPlotted(C->Things[i].Kind)) C->Pack(i); Next(); } break;
	case 2: if (S > .5f)
	{
		FString W, W2; Is(TEXT("not on one plot"), !C->CanPut(ECityThing::Core, C->Plots[0].P, 0, -1, &W), W); FVector2D At2; bool b = false; for (auto& Q : C->Plots) if (C->Paired(Q.P + FVector2D(250, 0)) && C->CanPut(ECityThing::Core, Q.P + FVector2D(250, 0), 0, -1, &W2)) { At2 = Q.P + FVector2D(250, 0); b = true; if (At2.X > -400) break; }
		Is(TEXT("lies across two"), b, W2); if (!b) { K = 99; break; } Me = C->Put(ECityThing::Core, At2, 0); --C->Spare[int(ECityThing::Core)]; C->Fuel = 5000; Next();
	} break;
	case 3: case 4: case 5:
	{
		auto& T = C->Things[Me]; bCam = true; const float g = T.P.Y > 0 ? -1 : 1; CineAt = F.Out(FVector(T.P + FVector2D(-520, 900 * g), D + 330)); CineLook = (F.Out(FVector(T.P, D + 230)) - CineAt).Rotation(); CineFov = 62; C->bHand = false; if (S > 4) { C->Tray[0] = 900; C->ShotsFired += 1; }
		if (On(3)) Snap(FString::Printf(TEXT("n%d_calm"), T.V)); if (On(9)) { Snap(FString::Printf(TEXT("n%d_work"), T.V)); Is(TEXT("it moves with the work"), C->CoreLoad > .2f, FString::Printf(TEXT("%s, %.2f, parts %d"), AWCCity::CradleName(T.V - 1), C->CoreLoad, T.Moves.Num())); }
		if (S > 10) { bCam = false; const FVector2D In(0, T.P.Y > 0 ? -1 : 1); P->Where = ECityWhere::Aboard; P->L = FVector(T.P + In * 330, D + 3); P->Look(F.Yaw + (In.Y < 0 ? 90 : -90), -6); } if (On(11)) { Is(TEXT("says what it is"), P->Prompt.Contains(TEXT("cradle"))); F0 = T.V; P->GhostTap.Add(EKeys::E); } if (On(11.6f)) { Is(TEXT("another cradle for the asking"), C->Things[Me].V != int32(F0)); C->Tray[0] = 0; Next(); } break;
	}
	case 6: if (On(.1f)) { F0 = C->Fuel; for (int32 i = 0; i < 40; ++i) C->Drive.Gone += 0; C->bGo = true; if (!C->Beacons()) C->AddStake({F.P + CityTurn(FVector2D(5000, 0), F.Yaw), F.Yaw}); } if (S > 12) { Is(TEXT("drives without drinking"), C->bCore && C->Fuel >= F0, FString::Printf(TEXT("fuel %.0f to %.0f, speed %.0f, load %.2f"), F0, C->Fuel, C->Drive.V, C->CoreLoad)); C->bGo = false; Next(); } break;
	case 7: { const int32 v = C->Things[Me].V; C->Pack(Me); Is(TEXT("packs up like anything else"), C->Spare[int(ECityThing::Core)] == 1, FString::FromInt(v)); Next(); break; }
	case 8: if (S > 1) { Is(TEXT("back to fuel without it"), !C->bCore); K = 98; } break;
	case 98: K = 99; CityNote(TEXT("CORE done")); break; default: break;
	}
}
