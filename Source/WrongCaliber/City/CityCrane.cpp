#include "City/CityCrane.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCFx.h"
#include "Materials/MaterialInstanceDynamic.h"
using namespace wc;

static float Norm(float A) { return FRotator::NormalizeAxis(A); }
bool FCityCrane::Liftable(ECityThing K) { return K >= ECityThing::Kiosk && K <= ECityThing::Bus; }
FVector FCityCrane::Half(int32 i) const { const auto& D = kCityThings[int(Finds[i].Kind)]; return FVector(D.Half, D.High); }

void FCityCrane::Build()
{
	if (bOn || !Ship::bBig) return; bOn = true; AWCCity* C = City; USceneComponent* Root = C->GetRootComponent(); const float DZ = C->Body().DeckZ;
	auto Pin = [&](USceneComponent* P) { auto* N = NewObject<USceneComponent>(C); N->SetMobility(EComponentMobility::Movable); N->SetupAttachment(P); N->RegisterComponent(); C->AddInstanceComponent(N); return N; };
	const bool bLong = Ship::Tier > 1; X0 = bLong ? -1900 : -1300; X1 = bLong ? 700 : 100; Reach = bLong ? 2400 : 1800; PostY = bLong ? 729.7f : 757; Legs = bLong ? 6 : 4; LegHalf = bLong ? FVector2D(42, 16) : FVector2D(24, 12); X = FMath::Clamp(X, X0, X1); Lift = Pin(Root); Own.Add(Lift);
	if (!bLong) { Own.Add(WCA::AddMesh(C, Root, TEXT("BW2_Crane_Stands"), FTransform::Identity)); Own.Add(WCA::AddMesh(C, Root, TEXT("BW2_Crane_Jacks"), FTransform::Identity)); WCA::AddMesh(C, Lift, TEXT("BW2_Crane_Rods"), FTransform::Identity); }
	else for (float s : {-1.f, 1.f}) { for (int32 i = 0; i < Legs; ++i) { const FTransform At(FRotator(0, s > 0 ? 0 : 180, 0), FVector(PostX(i), s * 728, DZ)); Own.Add(WCA::AddMesh(C, Root, TEXT("BW3_Crane_Leg"), At)); WCA::AddMesh(C, Lift, TEXT("BW3_Crane_Rod"), At); } for (float x : {-1997.f, 797.f}) WCA::AddMesh(C, Lift, TEXT("BW3_Crane_Stop"), FTransform(FVector(x, s * Rail, Run))); }
	Rails = WCA::AddInstanced(C, Lift, WCA::Mesh(TEXT("BW2_Crane_Rail")), false, true); Rails->SetHasPerInstancePrevTransforms(false); TArray<FTransform> T; for (float s : {-1.f, 1.f}) for (int32 i = 0; i < RailN(); ++i) T.Add(FTransform(FVector(TileX(i), s * Rail, i % (RailN() - 1) ? 840 : 839.6)));
	Rails->AddInstances(T, false, false, false);      // joints fall so that a gap can open halfway between two legs
	Bridge = Pin(Lift); WCA::AddMesh(C, Bridge, TEXT("BW2_Crane_Bridge2"), FTransform::Identity); Boom = Pin(Bridge); WCA::AddMesh(C, Boom, bLong ? TEXT("BW3_Crane_Sleeve") : TEXT("BW2_Crane_Boom"), FTransform::Identity); BoomTip = nullptr; if (bLong) { BoomTip = Pin(Bridge); WCA::AddMesh(C, BoomTip, TEXT("BW3_Crane_Boom_Tip"), FTransform::Identity); } Head = Pin(Bridge); WCA::AddMesh(C, Head, TEXT("BW2_Crane_Head"), FTransform::Identity); HookPart = Pin(Root); WCA::AddMesh(C, HookPart, TEXT("BW2_Crane_Hook"), FTransform::Identity); Own.Add(HookPart); BuildGrab(Pin);
	for (auto& R : Rope) R = WCA::AddBox(C, Root, FVector::ZeroVector, FRotator::ZeroRotator, FVector(4, 4, 100), TEXT("M_Metal"), true, false); for (auto& R : Chain) R = WCA::AddBox(C, Root, FVector::ZeroVector, FRotator::ZeroRotator, FVector(4, 4, 100), TEXT("M_Metal"), false, false);
	if (auto* M = WCA::Mat(TEXT("M_Ghost"))) MarkMat = UMaterialInstanceDynamic::Create(M, C); for (auto& R : Mark) { R = WCA::AddBox(C, Root, FVector::ZeroVector, FRotator::ZeroRotator, FVector(100, 9, 5), TEXT("M_Ghost"), false, false); if (MarkMat) R->SetMaterial(0, MarkMat); R->SetCastShadow(false); }
	for (auto* R : Rope) Own.Add(R); for (auto* R : Chain) Own.Add(R); for (auto* R : Mark) Own.Add(R);
	// Legs to walk round. Whatever stood there goes back in the kit; the control house and anything stolen shuffle over.
	for (int32 i = 0; i < Legs; ++i) for (float s : {-1.f, 1.f})
	{
		const FCityBlock Leg{FVector2D(PostX(i), s * PostY), LegHalf, 0, 420}; for (int32 k = C->Things.Num() - 1; k >= 0; --k) if (!C->Things[k].Is(ECityThing::Pad) && CityOverlap(Leg, C->Foot(C->Things[k])))
		{
			const ECityThing Kd = C->Things[k].Kind; if (Kd != ECityThing::House && !Liftable(Kd)) { C->Pack(k); continue; } const FVector2D P = C->Things[k].P; bool b = false; for (float r = 50; r < 900 && !b; r += 50) for (int32 a = 0; a < 16 && !b; ++a) { const FVector2D Q = P + CityTurn(FVector2D(r, 0), a * 22.5f); bool bLeg = false; for (int32 j = 0; j < Legs * 2; ++j) bLeg |= CityOverlap({FVector2D(PostX(j / 2), j & 1 ? PostY : -PostY), LegHalf, 0}, {Q, kCityThings[int(Kd)].Half, C->Things[k].Yaw}); if (!bLeg && C->CanPut(Kd, Q, C->Things[k].Yaw, k)) { C->Move(k, Q, C->Things[k].Yaw); b = true; } }
		}
		C->Fixed.Add(Leg); for (float x : {-1.f, 1.f}) for (float y : {-1.f, 1.f}) if (const int32 q = FCityLine::At(Leg.C + FVector2D(x, y) * (LegHalf - FVector2D(1, 1))); C->Line.Is(q) && CityOverlap(Leg, {FCityLine::Mid(q), FVector2D(47, 43), 0}) && !C->Line.Skirt(q)) C->Line.Take(q);
	}
	Up = CanFold(X) ? 0 : 1; Draw(0);
}
void FCityCrane::Strip()
{
	// Off it comes, before the deck under it changes size.
	if (!bOn) return; bOn = bManned = false; Y = Drop = 0; V = FVector::ZeroVector; Swing = SwingV = FVector2D::ZeroVector; Near = -1; for (int32 g = 0; g < 2; ++g) { Gate[g] = 0; GateI[g] = -1; }
	for (auto* R : Own) if (R) { TArray<USceneComponent*> All; R->GetChildrenComponents(true, All); for (auto* Q : All) Q->DestroyComponent(); R->DestroyComponent(); } Own.Reset(); Rails = nullptr; GrabPart = nullptr; bAuto = bBite = bSpill = false; Jaw = JawTo = SwapT = 0; HoleAt = FVector2D::ZeroVector; City->Fixed.RemoveAll([](const FCityBlock& B) { return B.High == 420; });
}

// ---------------------------------------------------------------- what is in the way
FCityBlock FCityCrane::Under() const
{
	const FVector T = Tip(); if (Load < 0) return {FVector2D(T), bGrab ? GrabHalf() : FVector2D(26, 26), 0, 0}; const FVector H = Half(Load); return {FVector2D(T), FVector2D(H), LoadYaw, float(H.Z)};
}
float FCityCrane::Bottom() const { if (bGrab && Load < 0) return float(Tip().Z) + Seat - Low(); return float(Tip().Z) - (Load < 0 ? 4 : Slack + float(Half(Load).Z)); }
bool FCityCrane::OverDeck() const { return CityOverlap(Under(), {FVector2D::ZeroVector, FVector2D(Ship::HalfL, Ship::HalfW), 0}); }
bool FCityCrane::Blocked(const FCityBlock& B, float Zb) const { return Floor(B) > Zb + 2; }
float FCityCrane::Floor(const FCityBlock& B) const
{
	// The highest thing under this footprint, in ship coordinates.
	AWCCity* C = City; const float DZ = C->Body().DeckZ; float Z = 0; const FCityBlock Hull{FVector2D::ZeroVector, FVector2D(Ship::HalfL, Ship::HalfW), 0};
	if (CityOverlap(B, Hull))
	{
		bool bIn = true; for (float x : {-1.f, 1.f}) for (float y : {-1.f, 1.f}) { const FVector2D Q = B.C + CityTurn(FVector2D(B.Half.X * x, B.Half.Y * y), B.Yaw); bIn &= FMath::Abs(Q.X) < Ship::HalfL - 30 && FMath::Abs(Q.Y) < Ship::HalfW - 30; } Z = DZ + (bIn ? 0 : 112);
		for (auto& T : C->Things) if (!T.Is(ECityThing::Pad) && CityOverlap(B, C->Foot(T))) Z = FMath::Max(Z, DZ + kCityThings[int(T.Kind)].High + C->Lift(T));
		for (auto& S : C->Fixed) if (CityOverlap(B, S)) Z = FMath::Max(Z, DZ + (S.High > 400 ? S.High + Rise * Ease() : S.High)); for (auto& h : C->Hoists) if (CityOverlap(B, {h.P, FVector2D(46, 46), h.Yaw})) Z = FMath::Max(Z, DZ + 210);
		for (float x = -1; x <= 1; x += .5f) for (float y = -1; y <= 1; y += .5f) { const FVector2D Q = B.C + CityTurn(FVector2D(B.Half.X * x, B.Half.Y * y), B.Yaw); const int32 i = FCityLine::At(Q); if (C->Line.Is(i)) Z = FMath::Max(Z, DZ + (C->Line.C[i].bPicker ? 134.f : 50.f)); } return Z;
	}
	const FCityFrame& F = C->Frame(); const FVector2D W(F.Out(FVector(B.C, 0))); FCityBlock Wb = B; Wb.C = W; Wb.Yaw = B.Yaw + F.Yaw; for (auto& K : C->Walls()) if (K.High > 0 && CityOverlap(Wb, K)) Z = FMath::Max(Z, K.High); return FMath::Max(Z, C->Ground(W) - (bGrab && Load < 0 ? 32 : 10));
}
bool FCityCrane::CanFold(float At) const
{
	// Folded down it is only four metres off the deck. A silo is taller than that, and a shop is taller than the hook.
	for (auto& T : City->Things)
	{
		const float Hi = kCityThings[int(T.Kind)].High; if (Hi <= 250 || T.Is(ECityThing::Pad)) continue; const FCityBlock B = City->Foot(T, 10); if (CityOverlap(B, {FVector2D(At, 0), FVector2D(50, 40), 0})) return false; if (Hi <= 410) continue;
		if (CityOverlap(B, {FVector2D(At, 0), FVector2D(112, 800), 0})) return false; for (float s : {-1.f, 1.f}) if (CityOverlap(B, {FVector2D((X0 + X1) / 2, s * Rail), FVector2D((X1 - X0) / 2 + 100, 45), 0})) return false;
	}
	return true;
}

// ---------------------------------------------------------------- picking up and putting down
int32 FCityCrane::Tiles() const { return Rails ? Rails->GetInstanceCount() : 0; }
int32 FCityCrane::Aboard(ECityThing K) const { int32 n = 0; for (auto& T : City->Things) n += T.Is(K); return n; }
void FCityCrane::Wall(int32 i)
{
	FCityFind& F = Finds[i]; const FVector H = Half(i); if (F.Block < 0) return; if (F.S == FCityFind::Street) City->SetWall(F.Block, {FVector2D(F.P), FVector2D(H), F.Yaw, float(F.P.Z + (H.Z > 200 && F.Kind != ECityThing::Bus ? FMath::Max(H.Z, 301.) : H.Z))}); else City->SetWall(F.Block, {FVector2D(-1e6, -1e6), FVector2D(1, 1), 0, 0});
}
void FCityCrane::Stand(int32 i, const FVector& P, float Yaw)
{
	FCityFind& F = Finds[i]; F.P = P; F.Yaw = Yaw; for (auto* C : {F.Part, F.Lens}) if (C) C->SetWorldLocationAndRotation(P + FVector(0, 0, F.Up), FRotator(0, Yaw, 0));
}
void FCityCrane::Relocate(int32 i, const FVector2D& P, float Yaw) { if (!Finds.IsValidIndex(i) || Finds[i].S != FCityFind::Street) return; Stand(i, FVector(P, 0), Yaw); Wall(i); }
void FCityCrane::Flatten(int32 i) { FCityFind& F = Finds[i]; F.S = FCityFind::Gone; Wall(i); if (F.Part) { F.Part->SetMobility(EComponentMobility::Movable); F.Part->SetRelativeScale3D(FVector(1.05f, 1.1f, .16f)); F.Part->SetWorldLocation(F.P + FVector(0, 0, F.Up * .16f)); } }
void FCityCrane::Crushed(int32 b) { for (auto& F : Finds) if (F.Block == b && F.S == FCityFind::Street) F.S = FCityFind::Gone; }
void FCityCrane::Hook(int32 i)
{
	FCityFind& F = Finds[i]; const FCityFrame& Fr = City->Frame(); if (F.S == FCityFind::Aboard) { for (int32 k = 0; k < City->Things.Num(); ++k) if (City->Things[k].Find == i) { F.P = Fr.Out(FVector(City->Things[k].P, City->Body().DeckZ)); F.Yaw = City->Things[k].Yaw + Fr.Yaw; City->Drop(k); break; } }
	else if (F.Kind <= ECityThing::Pawn && F.P.Z < 1) City->Pit(FVector2D(F.P), F.Yaw);
	F.S = FCityFind::Hooked; Wall(i); for (auto* C : {F.Part, F.Lens}) if (C) C->SetVisibility(true, true); Load = i; LoadYaw = Norm(F.Yaw - Fr.Yaw); const FVector T = Tip(); Slack = FMath::Clamp(float(T.Z - F.P.Z - Half(i).Z), 4.f, Sling); V = FVector::ZeroVector; Blend = Fr.In(F.P) - FVector(T.X, T.Y, Bottom()); BlendYaw = 0; ++Lifted; City->FxPlay(TEXT("Purchase_Clunk"), Fr.Out(T), .9f); City->FxDust(F.P, 160); City->Noise(6);
}
bool FCityCrane::CanSet(FVector2D* At, float* Yaw)
{
	// Over the deck it settles square to the ship on a quarter-metre rhythm, like everything else here.
	const FVector T = Tip(); const float R = 90 * FMath::RoundToFloat(LoadYaw / 90), Yw = Norm(FMath::Abs(Norm(LoadYaw - R)) < 14 ? R : 15 * FMath::RoundToFloat(LoadYaw / 15)); FVector2D P(FMath::RoundToDouble(T.X / 25) * 25, FMath::RoundToDouble(T.Y / 25) * 25); if (Liftable(Finds[Load].Kind) && Finds[Load].Kind <= ECityThing::Pawn) for (auto& Q : City->Plots) if (FVector2D::Distance(Q.P, FVector2D(T)) < 70) P = Q.P; if (At) *At = P; if (Yaw) *Yaw = Yw; Why.Reset(); return City->CanPut(Finds[Load].Kind, P, Yw, -1, &Why);
}
bool FCityCrane::Act()
{
	if (bGrab) return GrabAct(); if (SwapT > 0) return true; if (Load < 0) { if (Near < 0) { Why = TEXT("Lower the hook onto a roof first"); return false; } Hook(Near); Near = -1; return true; }
	FCityFind& F = Finds[Load]; const FCityFrame& Fr = City->Frame(); const float Zb = Bottom(), Fl = Floor(Under());
	if (OverDeck())
	{
		FVector2D P; float Yw = 0; if (!CanSet(&P, &Yw)) return false; if (Zb > City->Body().DeckZ + 45) { Why = TEXT("Lower it to the deck first"); return false; }
		F.S = FCityFind::Aboard; for (auto* C : {F.Part, F.Lens}) if (C) C->SetVisibility(false, true); const int32 k = City->Put(F.Kind, P, Yw); City->Things[k].Find = Load; Load = -1; City->Forget(); City->FxPlay(TEXT("Wall_Hit"), Fr.Out(FVector(P, 430)), .9f); City->FxDust(Fr.Out(FVector(P, 430)), 150); return true;
	}
	FCityBlock W = Under(); W.C = FVector2D(Fr.Out(FVector(W.C, 0))); W.Yaw += Fr.Yaw; for (auto& K : City->Walls()) if (K.High > 0 && CityOverlap(W, K)) { Why = TEXT("Not on top of that"); return false; }
	const FVector T = Tip(); Stand(Load, Fr.Out(FVector(T.X, T.Y, Zb)), LoadYaw + Fr.Yaw); F.S = FCityFind::Falling; Dropping = Load; FallV = 0; FallFrom = Zb - Fl; Load = -1; Blend = FVector::ZeroVector; City->FxPlay(TEXT("Purchase_Clunk"), F.P, .9f); return true;
}
void FCityCrane::Fall(float Dt)
{
	if (Dropping < 0) return; FCityFind& F = Finds[Dropping]; FallV += 980 * Dt; FVector P = F.P; P.Z -= FallV * Dt; const float G = FMath::Max(0.f, City->Ground(FVector2D(P)) - 10); if (P.Z > G) { Stand(Dropping, P, F.Yaw); return; }
	P.Z = G; Stand(Dropping, P, F.Yaw); F.S = FCityFind::Street; Wall(Dropping); if (FallFrom > 60)
	{
		// Whoever was standing there is not.
		const FVector H = Half(Dropping); const float R = float(FMath::Max(H.X, H.Y)) + 60; const int32 K = City->Mob()->HitArea(P + FVector(0, 0, 20), R, 150 + FallFrom * 5, 60); Squashed += K; City->FxDust(P, 340); City->FxPlay(TEXT("Wall_Breach"), P, 1); City->Noise(10); if (K && City->Toast) City->Toast(K == 1 ? FString(TEXT("Somebody was standing there")) : FString::Printf(TEXT("%d of them were standing there"), K));
	}
	else City->FxDust(P, 180); Dropping = -1;
}
void FCityCrane::Scrap(int32 k)
{
	FCityThing& T = City->Things[k]; const bool bBus = T.Is(ECityThing::Bus); if (Finds.IsValidIndex(T.Find)) Finds[T.Find].S = FCityFind::Gone; const int32 n = bBus ? 3 : 1; City->Orders.Parts += n; City->Money += bBus ? 280 : 90; City->Spare[int(ECityThing::Panel)] += n; City->FxDust(City->Frame().Out(FVector(T.P, 470)), 260); City->Drop(k); City->Sound(TEXT("Unlock_Chime"));
	if (City->Toast) City->Toast(bBus ? TEXT("Three crates of parts, three armour panels and $280. No survivors to tip the driver.") : TEXT("One crate of parts, one armour panel and $90"));
}

// ---------------------------------------------------------------- moving
void FCityCrane::Advance(float Dt)
{
	if (!bOn) return; Fall(Dt); GrabStep(Dt); const FCityFrame& Fr = City->Frame(); FVector Go = FVector::ZeroVector; const FVector Was = V; Clank = FMath::Max(0.f, Clank - Dt); Near = -1;
	if (bManned) Go = bAuto && Up >= 1 ? Errand(Dt) : Push; else
	{
		// Nobody at the controls: reel in, come inboard, fold down.
		Go.Z = Drop > 1 ? 1 : 0; if (Drop < 30) { Go.Y = FMath::Clamp(-Y / 60, -1.f, 1.f); if (Load < 0 && FMath::Abs(Y) < 5) { if ((FoldIn -= Dt) <= 0) { FoldIn = .5f; FoldX = X; for (float d = 0; d < X1 - X0 && !CanFold(FoldX); d += 50) for (float s : {-1.f, 1.f}) if (const float x = X + s * d; x > X0 && x < X1 && CanFold(x)) { FoldX = x; break; } } if (CanFold(FoldX)) Go.X = FMath::Clamp((FoldX - X) / 60, -1.f, 1.f); } }
	}
	const bool bRest = !bManned && Load < 0 && FMath::Abs(Y) < 6 && Drop < 2 && CanFold(X), bUpWas = Up > 0 && Up < 1; Up = FMath::FInterpConstantTo(Up, bRest ? 0.f : 1.f, Dt, .22f); if (Up > 0 && Up < 1) { if (Clank <= 0) { Clank = .5f; City->FxPlay(TEXT("Purchase_Clunk"), Fr.Out(FVector(X, 0, 700)), .35f); } Go = FVector::ZeroVector; } else if (bUpWas) City->FxPlay(TEXT("Wall_Hit"), Fr.Out(FVector(X, 0, 700)), .5f);
	if (Up < 1 || SwapT > 0 || bBite) Go = FVector::ZeroVector;
	// Past the rail the ropes need a gap: a metre of rail folds away under the bridge, but only for a hook that is all the way up.
	const float Ay = FMath::Abs(Y), Sy = Y < 0 ? -1 : 1; const bool bCross = Ay > 600 && Ay < 800, bToward = Go.Y * Sy * (Rail - Ay) > 0, bLine = bGrab && !bCross && bToward && Ay < 830 + GrabHalf().Y && Ay > 570 - GrabHalf().Y;      // a wide bucket lines itself up with the gap before it gets there if (bCross && Drop > 8 && Go.Y != 0 && bToward) { Go.Z = 1; Go.X = 0; }
	if (Load >= 0 && Slack < Sling) Go.X = Go.Y = 0;      // take up the chains before anything else
	V.X = FMath::FInterpTo(V.X, Go.X * 270 * Quick(), Dt, 3.2f); V.Y = FMath::FInterpTo(V.Y, Go.Y * 340 * Quick(), Dt, 3.2f); V.Z = FMath::FInterpTo(V.Z, Go.Z * 300 * Quick(), Dt, 5); Gates(Dt);
	auto Try = [&](float Nx, float Ny) { FCityBlock B = Under(); const FCityBlock Now = B; B.C += FVector2D(Nx - X, Ny - Y); const float Zb = Bottom(); if (Blocked(B, Zb) && !(Blocked(Now, Zb) && Floor(B) <= Floor(Now))) { if (!bThud && V.Size2D() > 90) City->FxPlay(TEXT("Wall_Hit"), Fr.Out(FVector(B.C, Zb)), .35f); bThud = true; bool bLeg = false; for (auto& S : City->Fixed) bLeg |= S.High > 400 && CityOverlap(B, S); StuckT = 1; Stuck = bLeg && bGrab ? TEXT("A crane leg is in the way. Go between them.") : bLeg ? TEXT("A crane leg is in the way. Turn the load with Q or R, or go between them.") : Drop < 1 ? TEXT("Too tall to go over. Go around it.") : TEXT("Lift it higher"); return false; } return true; }; bThud = false;
	if (bCross || bLine) { float Tile = FMath::Clamp(100 * FMath::RoundToFloat(X / 100), X0 + 100, X1 - 100); if (Load < 0) for (int32 i = 0; i < Legs; ++i) if (const float d = Tile - PostX(i), Gap = LegHalf.X + (bGrab ? float(GrabHalf().X) + 8 : 34); FMath::Abs(d) < Gap) Tile = PostX(i) + (d >= 0 ? 1 : -1) * (50 + 100 * FMath::CeilToFloat((Gap - 50) / 100));      /* an empty hook never picks the gap beside a leg */ const float Nx = FMath::FInterpConstantTo(X, Tile, Dt, 130); if (Try(Nx, Y)) X = Nx; V.X = 0; if (bLine && FMath::Abs(X - Tile) > 4) V.Y = 0; }
	else if (const float Nx = FMath::Clamp(X + float(V.X) * Dt, X0, X1); Try(Nx, Y)) X = Nx; else V.X = 0;
	float Ny = FMath::Clamp(Y + float(V.Y) * Dt, -Reach, Reach); if (FMath::Abs(Ny) >= Reach) V.Y = 0; const int32 g = Sy > 0; if (((Ay <= 645) != (FMath::Abs(Ny) <= 645) || (Ay >= 755) != (FMath::Abs(Ny) >= 755)) && FMath::Abs(FMath::Abs(Ny) - Rail) < 56 && (Gate[g] < .97f || Drop > 8)) { Ny = Y; V.Y = 0; } if (Try(X, Ny)) Y = Ny; else V.Y = 0;
	const float D0 = Drop; Drop = FMath::Max(0.f, Drop - float(V.Z) * Dt); if (bCross && Drop > D0 && Ay > 630 && Ay < 770) Drop = D0; if (Load >= 0 && Drop < D0) Slack = FMath::Min(Sling, Slack + D0 - Drop); if (Drop > D0) { const float Fl = Floor(Under()), Zb = Bottom(); if (Zb < Fl) { Drop = FMath::Max(0.f, FMath::Min(Drop, FMath::Max(D0, Drop - (Fl - Zb)))); if (Bottom() < Fl - 60) Drop = D0; V.Z = 0; } }
	if (Load >= 0 && Twist != 0) { const float Y0 = LoadYaw; const FCityBlock Now = Under(); LoadYaw = Norm(LoadYaw + Twist * 48 * Dt); if (Blocked(Under(), Bottom()) && !Blocked(Now, Bottom())) LoadYaw = Y0; }
	// A weight on a rope. It answers late and overshoots.
	const FVector2D A = Dt > 0 ? FVector2D(V - Was) / Dt : FVector2D::ZeroVector; const float L = FMath::Max(260.f, Drop + 240), k = Load >= 0 ? .75f : 1.1f; const FVector2D S0 = Swing; SwingV += (-Swing * (980 / L) - A * .55 - SwingV * k) * Dt; Swing += SwingV * Dt; if (const double m = Swing.Size(); m > L * .3) { Swing *= L * .3 / m; SwingV *= .5; }
	if (bCross) { Swing = FMath::Vector2DInterpTo(Swing, FVector2D::ZeroVector, Dt, 6); SwingV *= FMath::Exp(-6 * Dt); } if (Load >= 0 && Bottom() - Floor(Under()) < 25) { Swing = FMath::Vector2DInterpTo(Swing, FVector2D::ZeroVector, Dt, 4); SwingV *= FMath::Exp(-5 * Dt); }
	if (Blocked(Under(), Bottom())) { const FVector2D S1 = Swing; Swing = S0; if (!Blocked(Under(), Bottom())) SwingV *= -.3; else Swing = S1; }
	Blend *= FMath::Exp(-5 * Dt); HitIn -= Dt; StuckT -= Dt;
	if (Load >= 0 && !OverDeck())
	{
		// A shop on a rope is also a wrecking ball.
		const FVector2D Vh = FVector2D(V) + SwingV; const FVector T = Tip(), W = Fr.Out(FVector(T.X, T.Y, Bottom())); if (Vh.Size() > 110 && W.Z < City->Ground(FVector2D(W)) + 130 && HitIn <= 0) { HitIn = .12f; const FVector H = Half(Load); const int32 K = City->Mob()->HitArea(W, float(FMath::Max(H.X, H.Y)) + 45, float(Vh.Size()) * 1.6f, 8); Squashed += K; if (K) { City->FxPlay(TEXT("Impact_Flesh"), W, .9f); City->FxDust(W, 120); } }
	}
	if (bManned && Load < 0 && Up >= 1 && !bGrab)
	{
		const FVector T = Fr.Out(Tip()); double Bd = 125; for (int32 i = 0; i < Finds.Num(); ++i)
		{
			FVector P = Finds[i].P; if (Finds[i].S == FCityFind::Aboard) { bool b = false; for (auto& Q : City->Things) if (Q.Find == i) { P = Fr.Out(FVector(Q.P, City->Body().DeckZ)); b = true; } if (!b) continue; } else if (Finds[i].S != FCityFind::Street) continue; if (FMath::Abs(T.Z - P.Z - Half(i).Z) > 104) continue; if (const double d = FVector::Dist2D(T, P); d < Bd) { Bd = d; Near = i; }
		}
	}
	Draw(Dt);
}
void FCityCrane::Gates(float Dt)
{
	for (int32 g = 0; g < 2; ++g)
	{
		const float s = g ? 1 : -1, y = Y * s; const bool bWant = Up >= 1 && y > 600 && y < 800; const int32 Ti = FMath::Clamp(FMath::RoundToInt32((X - X0 + 100) / 100), 2, RailN() - 3), At = bWant && FMath::Abs(X - TileX(Ti)) < 4 ? Ti : -1; const float To = At >= 0 && (GateI[g] < 0 || GateI[g] == At || Gate[g] <= 0) && Drop < 9 ? 1 : 0; if (To > 0 && GateI[g] < 0) { GateI[g] = At; City->FxPlay(TEXT("Purchase_Clunk"), City->Frame().Out(FVector(X, s * Rail, 1240)), .7f); }
		if (GateI[g] < 0 || Gate[g] == To) { if (To == 0) GateI[g] = -1; continue; } Gate[g] = FMath::FInterpConstantTo(Gate[g], To, Dt, 2.4f); const float a = 158 * FMath::SmoothStep(0.f, 1.f, Gate[g]), r = FMath::DegreesToRadians(a); const float x = TileX(GateI[g]);
		Rails->UpdateInstanceTransform(g * RailN() + GateI[g], FTransform(FRotator(a, 0, 0), FVector(x + 50 - 50 * FMath::Cos(r), s * Rail, 840 - 50 * FMath::Sin(r))), false, true, true); if (Gate[g] <= 0) GateI[g] = -1;
	}
}
void FCityCrane::Draw(float Dt)
{
	const float U = Rise * Ease(); Lift->SetRelativeLocation(FVector(0, 0, U)); Bridge->SetRelativeLocation(FVector(X, 0, Run)); const float s = FMath::Max(0.f, FMath::Abs(Y) - Rail) * (Y < 0 ? -1 : 1); if (BoomTip) { Boom->SetRelativeLocation(FVector(0, s * 1100 / 1700, 0)); BoomTip->SetRelativeLocation(FVector(0, s, 0)); } else Boom->SetRelativeLocation(FVector(0, s, 0)); Head->SetRelativeLocation(FVector(0, Y, 0)); const FVector T = Tip(), Piv = T + FVector(0, 0, Seat), Top(X, Y, Run + U + 25), D = Top - Piv;
	auto Line = [](UStaticMeshComponent* M, const FVector& A, const FVector& B, float W) { const FVector d = B - A; const double l = d.Size(); M->SetVisibility(l > 3); if (l > 3) M->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromZ(d).ToQuat(), (A + B) / 2, FVector(W / 100, W / 100, l / 100))); };
	const FQuat Lean = D.SizeSquared() > 25 ? FRotationMatrix::MakeFromZX(D, FVector::ForwardVector).ToQuat() : FQuat::Identity; HookPart->SetRelativeLocationAndRotation(Piv, Lean); for (int32 i = 0; i < 2; ++i) { const float x = i ? 23.1f : -23.1f; Line(Rope[i], Piv + Lean.RotateVector(FVector(x, 0, 0)), Top + FVector(x, 0, 0), 3.4f); } DrawGrab(Piv, Lean);
	const bool b = Load >= 0; if (b)
	{
		const FVector H = Half(Load), P = FVector(T.X, T.Y, Bottom()) + Blend; const FCityFrame& Fr = City->Frame(); Stand(Load, Fr.Out(P), LoadYaw + Fr.Yaw); const bool bShop = H.Z > 280; const FVector2D E = bShop ? FVector2D(90, 110) : FVector2D(H.X > 250 ? 320 : 130, FMath::Min(H.Y - 30, 110.)); for (int32 i = 0; i < 4; ++i) { const FVector2D q = CityTurn(FVector2D(i & 1 ? E.X : -E.X, i & 2 ? E.Y : -E.Y), LoadYaw); Line(Chain[i], T + FVector(0, 0, 6), P + FVector(q, bShop ? 273 : H.Z - 4), 4.5f); }
	}
	else for (auto* M : Chain) M->SetVisibility(false);
	// Where it will land, painted on whatever is underneath.
	const bool bM = bManned && Up >= 1; for (auto* M : Mark) M->SetVisibility(bM); if (!bM) return; FCityBlock B = Under(); bool bGood = bGrab ? OverDeck() ? InGrab() < 1 || OverBin() : InGrab() < 1 : Near >= 0; float Z = 0; if (b) { if (OverDeck()) { FVector2D P; float Yw; bGood = CanSet(&P, &Yw); B.C = P; B.Yaw = Yw; Z = FMath::Min(Floor(B), City->Body().DeckZ + 50); } else { bGood = true; Z = Floor(B); } } else Z = Floor(B);
	const float Hw[2] = {float(B.Half.X), float(B.Half.Y)}; for (int32 i = 0; i < 4; ++i) { const float q = i & 1 ? 1 : -1; const bool bY = i > 1; const FVector2D O = CityTurn(bY ? FVector2D(0, q * Hw[1]) : FVector2D(q * Hw[0], 0), B.Yaw); Mark[i]->SetRelativeTransform(FTransform(FRotator(0, B.Yaw + (bY ? 0 : 90), 0), FVector(B.C + O, Z + 14), FVector((bY ? Hw[0] : Hw[1]) * .02f, .09f, .05f))); } if (MarkMat) MarkMat->SetVectorParameterValue(TEXT("Color"), b && !bGood ? FLinearColor(1, .2f, .1f, .5f) : bGood ? FLinearColor(.35f, .9f, .6f, .5f) : FLinearColor(1, .6f, .15f, .45f));
}
