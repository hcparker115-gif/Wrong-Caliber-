// Planning: placing, drawing, turning and moving everything in the yard, from above or on foot.
#include "Game/WCPlayer.h"
#include "Game/WCFx.h"
#include "Game/WCGameMode.h"
#include "Game/WCPile.h"
#include "Game/WCYard.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
using namespace wc;

static FString Why(Result R, Kind K)
{
	switch (R)
	{
	case Result::TooPoor: return TEXT("Accounts says no"); case Result::Locked: return TEXT("Not approved yet"); case Result::NoWall: return K == Kind::Wall ? TEXT("Must touch the wall you have") : TEXT("Turrets need a wall under them");
	case Result::NotEmpty: return TEXT("Still has ammunition in it. Move it instead."); case Result::Full: return TEXT("The yard is full"); default: return TEXT("Something is in the way");
	}
}
static FIntPoint CellAt(const FVector& G) { return FIntPoint(FMath::FloorToInt32((G.X - kX0) / kCell), FMath::FloorToInt32((G.Y - kY0) / kCell)); }

void AWCPlayer::SetPlan(bool b)
{
	if (b == bPlan || (b && bOnGun)) return;
	bPlan = b; bDrag = false; if (!b) CancelTool();
	if (b) { bShopOpen = false; GetCharacterMovement()->StopMovementImmediately(); GetCharacterMovement()->DisableMovement(); }
	else { GetCharacterMovement()->SetMovementMode(MOVE_Walking); Camera->SetRelativeLocation(FVector(0, 0, 76)); Camera->bUsePawnControlRotation = true; }
	SyncCursor(); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .18f);
}
void AWCPlayer::SetTool(Kind K)
{
	CancelTool(); Tool = K; if (K == Kind::None) return;
	const Rules& R = GM->Rules; bToolFlip = false; ToolRound = Round::Count;
	if (K == Kind::Bay) { for (int32 r = 0; r < int32(Round::Junk); ++r) if (R.LayerOpen(kRoundDefs[r].layer) && R.FindBay(Round(r)) < 0) { ToolRound = Round(r); break; } }
	if (K == Kind::Gate) ToolRound = Round(R.Get().start);
}
void AWCPlayer::CancelTool() { Tool = Kind::None; Held = -1; bDrag = false; PlanNote.Reset(); PlanCount = 0; }
void AWCPlayer::PickUp(int32 Id)
{
	const State& S = GM->Rules.Get(); if (Id < 0 || Id >= S.nThings) return;
	const Thing& T = S.things[Id]; CancelTool(); Held = Id; Tool = T.kind; ToolDir = T.dir; ToolRound = T.round; bToolFlip = T.flip != 0; GM->Fx->Play(TEXT("Purchase_Clunk"), 1, GM->Yard->Where(T), .3f, .1f, 2500);
}
void AWCPlayer::PackHover()
{
	Result R = Result::Blocked; if (Hover >= 0) { Held = -1; R = GM->Rules.Remove(Hover); Hover = -1; } else if (HoverWall >= 0) R = GM->Rules.RemoveWall(HoverWall); else return;
	if (R == Result::Ok) GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .25f, .06f); else { GM->Toast(HoverWall >= 0 && R == Result::Blocked ? TEXT("Only the ends come off, and three stay up") : Why(R, Kind::None)); GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f, .5f); }
}

void AWCPlayer::BeltPath(FIntPoint A, FIntPoint B, TArray<FIntVector>& Out) const
{
	// An L from A to B. Each square carries the direction to the next; the last one leans toward something that will take it.
	const Rules& R = GM->Rules; const State& S = R.Get(); Out.Reset(); FIntPoint P = A; auto Leg = [&](bool bX) { const int32 D = bX ? (B.X > P.X ? 0 : 2) : (B.Y > P.Y ? 1 : 3); while (bX ? P.X != B.X : P.Y != B.Y) { Out.Add(FIntVector(P.X, P.Y, D)); P.X += DX[D]; P.Y += DY[D]; } };
	Leg(!bElbow); Leg(bElbow); int32 D = Out.Num() ? Out.Last().Z : ToolDir;
	if (!Out.Num()) for (int32 d = 0; d < 4; ++d) { const int g = R.At(A.X - DX[d], A.Y - DY[d]); if (g >= 0 && IsLane(S.things[g].kind) && S.things[g].dir == d) { D = d; break; } }
	auto Takes = [&](int32 d) { const int g = R.At(B.X + DX[d], B.Y + DY[d]); return g >= 0 && (S.things[g].kind == Kind::Bay || S.things[g].kind == Kind::Hopper || S.things[g].kind == Kind::Scrap) && !(Out.Num() == 0 && false); };
	const int32 Back = (D + 2) % 4; if (!Takes(D)) for (int32 d : {(D + 1) % 4, (D + 3) % 4}) if (d != Back && Takes(d) && Out.Num()) { D = d; break; }
	Out.Add(FIntVector(B.X, B.Y, D));
}

void AWCPlayer::DrawGhost(const TArray<FIntVector>& Cells, bool bOk)
{
	if (!GhostRoot)
	{
		GhostRoot = NewObject<USceneComponent>(GM->Yard); GhostRoot->SetMobility(EComponentMobility::Movable); GhostRoot->SetupAttachment(GM->Yard->GetRootComponent()); GhostRoot->RegisterComponent();
		UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); auto Make = [&](const FLinearColor& C) { auto* I = WCA::AddInstanced(GM->Yard, GM->Yard->GetRootComponent(), Cube, false, false); I->SetHasPerInstancePrevTransforms(false); if (auto* M = WCA::Mat(TEXT("M_Ghost"))) { auto* D = UMaterialInstanceDynamic::Create(M, I); D->SetVectorParameterValue(TEXT("Color"), C); I->SetMaterial(0, D); } return I; };
		CellsOk = Make(FLinearColor(.25f, .85f, .45f, .5f)); CellsBad = Make(FLinearColor(1.f, .16f, .06f, .6f)); CellsHint = Make(FLinearColor(1.f, .62f, .16f, .34f)); Grid = Make(FLinearColor(.75f, .85f, .9f, .16f));
		TArray<FTransform> Lines; for (int32 x = 2; x <= 48; ++x) Lines.Add(FTransform(FQuat::Identity, FVector(kX0 + x * kCell, 0, 1.5), FVector(.018, GY, .005))); for (int32 y = 0; y <= GY; ++y) Lines.Add(FTransform(FQuat::Identity, FVector(kX0 + 25 * kCell, kY0 + y * kCell, 1.5), FVector(46, .018, .005))); Grid->AddInstances(Lines, false, true, false); if (auto* M = WCA::Mat(TEXT("M_Ghost"))) GhostMat = UMaterialInstanceDynamic::Create(M, this);
	}
	// Flat squares under everything, and the real thing in see-through paint on top.
	TArray<FTransform> T; if (Tool != Kind::None)
	{
		if (Tool == Kind::Wall) { if (Cells.Num()) T.Add(FTransform(FQuat::Identity, FVector(10, SectionY(Cells[0].X), 138), FVector(1.1, 3.96, 2.76))); }
		else if (IsTurret(Tool)) { if (Cells.Num()) T.Add(FTransform(FQuat::Identity, AWCYard::Where(Tool, Cells[0].X, 0, 0) + FVector(0, 0, 2), FVector(.6, .6, .04))); }
		else for (const FIntVector& C : Cells)
		{
			int W, H; Rules::Dims(Tool, C.Z, W, H); T.Add(FTransform(FQuat::Identity, AWCYard::Where(Tool, C.X, C.Y, C.Z) + FVector(0, 0, IsLane(Tool) ? 50 : 3), FVector(W * .94, H * .94, .02)));
			T.Add(FTransform(FRotator(0, C.Z * 90 + 45, 0), AWCYard::Where(Tool, C.X, C.Y, C.Z) + FVector(DX[C.Z] * (W * 50 - 22), DY[C.Z] * (H * 50 - 22), IsLane(Tool) ? 54 : 7), FVector(.22, .22, .03)));      // the way it faces
		}
	}
	CellsOk->ClearInstances(); CellsBad->ClearInstances(); if (T.Num()) (bOk ? CellsOk : CellsBad)->AddInstances(T, false, true, false);
	// Everywhere this could go, and how far a hopper reaches along the wall.
	TArray<FTransform> Hint; const Rules& R = GM->Rules; Grid->SetVisibility(bPlan && Tool != Kind::None && Tool != Kind::Wall && !IsTurret(Tool));
	if (bPlan && Tool == Kind::Wall) { for (int32 k = 0; k < kSections; ++k) if (R.CanPlace(Tool, k, 0, 0) == Result::Ok) Hint.Add(FTransform(FQuat::Identity, FVector(10, SectionY(k), 128), FVector(.5, 3.8, 2.5))); }
	else if (IsTurret(Tool)) { for (int32 m = 0; m < kMounts; ++m) if (R.CanPlace(Tool, m, 0, 0, Held) == Result::Ok) Hint.Add(FTransform(FQuat::Identity, AWCYard::Where(Tool, m, 0, 0) + FVector(0, 0, 3), FVector(.7, .7, .05))); }
	else if (Tool == Kind::Hopper && Cells.Num()) { const FVector At = AWCYard::Where(Tool, Cells[0].X, Cells[0].Y, Cells[0].Z); const double A = FMath::Max(At.Y - kFeedReach, -2400.), B = FMath::Min(At.Y + kFeedReach, 2400.); if (At.X > -1100) { Hint.Add(FTransform(FQuat::Identity, FVector(-182, (A + B) / 2, 5), FVector(.14, (B - A) / 100, .05))); for (double Y : {A, B}) Hint.Add(FTransform(FQuat::Identity, FVector((At.X - 182) / 2, Y, 5), FVector(FMath::Abs(At.X + 182) / 100, .1, .05))); } }
	CellsHint->ClearInstances(); if (Hint.Num()) CellsHint->AddInstances(Hint, false, true, false);
	const int32 Key = Tool == Kind::None || IsLane(Tool) || Tool == Kind::Wall || !Cells.Num() ? -1 : int32(Tool) * 8 + ToolDir;
	if (Key != GhostKey)
	{
		GhostKey = Key; for (int32 i = GhostParts.Num() - 1; i >= 0; --i) if (GhostParts[i]) GhostParts[i]->DestroyComponent();
		GhostParts.Reset();
		if (Key >= 0)
		{
			if (IsTurret(Tool)) { FWCGunRig Rig; Rig.BuildTurret(GM->Yard, GhostRoot, FTransform::Identity, Tool, GM->Rules.Get().tier[TurretIndex(Tool)]); GhostParts.Append({Rig.Root, Rig.Yaw, Rig.Pitch, Rig.Barrel}); GhostParts.Append(Rig.Parts); }
			else { Thing X; X.kind = Tool; GM->Yard->MakeParts(GhostParts, GhostRoot, X, false); }
			for (auto& P : GhostParts) if (auto* M = Cast<UStaticMeshComponent>(P)) { M->SetCastShadow(false); if (GhostMat) for (int32 i = 0; i < M->GetNumMaterials(); ++i) M->SetMaterial(i, GhostMat); }
		}
	}
	if (Key >= 0) { GhostRoot->SetWorldLocationAndRotation(AWCYard::Where(Tool, Cells[0].X, Cells[0].Y, ToolDir), FRotator(0, IsTurret(Tool) ? 0 : ToolDir * 90, 0)); if (GhostMat) GhostMat->SetVectorParameterValue(TEXT("Color"), bOk ? FLinearColor(.35f, .9f, .6f, .35f) : FLinearColor(1, .2f, .1f, .4f)); }
}

void AWCPlayer::AimPlan(const FVector& G, bool bCommit)
{
	Rules& R = GM->Rules; const State& S = R.Get(); TArray<FIntVector> Cells; bPlanOk = false; PlanNote.Reset(); PlanCount = 1; Result Res = Result::Ok;
	if (Tool == Kind::None) { DrawGhost(Cells, true); return; }
	auto Done = [&](Result X) { bPlanOk = X == Result::Ok; if (!bPlanOk) PlanNote = Why(X, Tool); };
	auto Buzz = [&] { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f, .4f); if (!PlanNote.IsEmpty()) GM->Toast(PlanNote); };
	const Result Afford = Held >= 0 ? Result::Ok : R.CanAfford(Tool);
	if (Tool == Kind::Wall || IsTurret(Tool))
	{
		const int32 x = Tool == Kind::Wall ? FMath::Clamp(FMath::FloorToInt32((G.Y + 2400) / 400), 0, kSections - 1) : FMath::Clamp(FMath::RoundToInt32((G.Y + 2300) / 200), 0, kMounts - 1); Cells.Add(FIntVector(x, 0, 0));
		Res = R.CanPlace(Tool, x, 0, 0, Held); Done(Res != Result::Ok ? Res : Afford); DrawGhost(Cells, bPlanOk); if (!bCommit) return;
		if (!bPlanOk) { Buzz(); return; }
		if (Held >= 0) { R.Move(Held, x, 0, 0); CancelTool(); } else { const Kind K = Tool; R.Place(K, x, 0, 0); if (R.CanAfford(K) != Result::Ok || S.phase == Phase::Build && !S.spare[int(K)]) CancelTool(); }
		GM->ToastAge = 100; GM->Fx->Play(TEXT("Purchase_Clunk"), 1, FVector(0, G.Y, 200), .45f, .05f, 5000); return;
	}
	if (Tool == Kind::Belt && Held < 0)
	{
		const FIntPoint To = CellAt(G), From = bDrag ? DragFrom : To; TArray<FIntVector> Path; BeltPath(From, To, Path); TArray<FIntVector> Lay; bool bBad = false;
		for (int32 i = 0; i < Path.Num(); ++i)
		{
			const FIntVector P = Path[i]; const int g = R.At(P.X, P.Y); const bool bEnd = i == 0 || i == Path.Num() - 1;
			if (g >= 0 && IsLane(S.things[g].kind))
			{
				// Starting on the loose end of a belt carries it on; finishing on a belt joins it. Anything else would cut a line in two.
				if (!bEnd) { bBad = true; Lay.Add(P); continue; }
				const Thing& T = S.things[g]; const int a = R.At(T.x + DX[T.dir], T.y + DY[T.dir]); if (i == 0 && Path.Num() > 1 && T.kind == Kind::Belt && (a < 0 || Path.Num() == 1)) Lay.Add(P);
				continue;
			}
			if (R.CanPlace(Kind::Belt, P.X, P.Y, P.Z) != Result::Ok) bBad = true;
			Lay.Add(P);
		}
		PlanCount = Lay.Num(); const double Price = kKindDefs[int(Kind::Belt)].cost * PlanCount; const bool bPoor = S.phase == Phase::Build || S.money + kKindDefs[int(Kind::Belt)].cost * S.spare[int(Kind::Belt)] < Price;
		Done(bBad ? Result::Blocked : bPoor && PlanCount ? (S.phase == Phase::Build ? Result::Locked : Result::TooPoor) : Result::Ok); if (bPlanOk && PlanCount) PlanNote = FString::Printf(TEXT("%d squares, $%d"), PlanCount, int32(Price)); DrawGhost(Lay, bPlanOk); if (!bCommit) return;
		if (!bPlanOk) { Buzz(); return; }
		for (const FIntVector& P : Lay) R.Place(Kind::Belt, P.X, P.Y, P.Z); if (Lay.Num()) { R.Learn(Lesson::Belt); ToolDir = Lay.Last().Z; GM->Fx->Play(TEXT("Purchase_Clunk"), 1, G, .4f, .05f, 5000); } return;
	}
	if (IsLane(Tool) && Held < 0)
	{
		// Gates and splitters drop onto a belt and take its direction. A gate faces the bay beside it.
		const FIntPoint P = CellAt(G); const int g = R.At(P.X, P.Y); int32 D = ToolDir; if (g >= 0 && IsLane(S.things[g].kind)) D = S.things[g].dir;
		if (Tool == Kind::Gate) for (int32 k : {1, 3}) { const int32 d = (D + k) % 4; const int b = R.At(P.X + DX[d], P.Y + DY[d]); if (b >= 0 && S.things[b].kind == Kind::Bay && S.things[b].round != Round::Count) { ToolRound = S.things[b].round; bToolFlip = k == 3; } }
		Cells.Add(FIntVector(P.X, P.Y, D)); Res = R.CanPlace(Tool, P.X, P.Y, D); Done(Res != Result::Ok ? Res : Afford); if (bPlanOk && Tool == Kind::Gate) PlanNote = FString::Printf(TEXT("Kicks %s to the %s"), *WCA::RoundName(ToolRound).ToString(), bToolFlip ? TEXT("left") : TEXT("right")); DrawGhost(Cells, bPlanOk); if (!bCommit) return;
		if (!bPlanOk) { Buzz(); return; }
		R.Place(Tool, P.X, P.Y, D, ToolRound, bToolFlip); if (Tool == Kind::Gate) R.Learn(Lesson::Gate); GM->Fx->Play(TEXT("Purchase_Clunk"), 1, G, .4f, .05f, 5000); return;
	}
	int W, H; Rules::Dims(Tool, ToolDir, W, H); const int32 X = FMath::RoundToInt32((G.X - kX0) / kCell - W * .5), Y = FMath::RoundToInt32((G.Y - kY0) / kCell - H * .5); Cells.Add(FIntVector(X, Y, ToolDir));
	Res = R.CanPlace(Tool, X, Y, ToolDir, Held); Done(Res != Result::Ok ? Res : Afford);
	if (bPlanOk && Tool == Kind::Digger) { const FVector Base = FTransform(FRotator(0, ToolDir * 90, 0), AWCYard::Where(Tool, X, Y, ToolDir)).TransformPosition(FVector(-150, 0, 0)); if (!GM->Pile->HasRoundsNear(Base, 200, 640, R)) { bPlanOk = false; PlanNote = TEXT("The crane cannot reach the pile from here"); } else PlanNote = TEXT("Within reach of the pile"); }
	if (bPlanOk && Tool == Kind::Hopper) { int32 n = 0; const FVector At = AWCYard::Where(Tool, X, Y, ToolDir); for (int32 i = 0; i < S.nThings; ++i) if (IsTurret(S.things[i].kind) && FMath::Abs(MountY(S.things[i].x) - At.Y) <= kFeedReach && At.X > -1100) ++n; PlanNote = n ? FString::Printf(TEXT("%d turret%s in reach"), n, n == 1 ? TEXT("") : TEXT("s")) : FString(TEXT("No turret in reach. It will be lonely.")); }
	if (bPlanOk && Tool == Kind::Bay && ToolRound != Round::Count) PlanNote = FString::Printf(TEXT("For %s"), *WCA::RoundName(ToolRound).ToString());
	DrawGhost(Cells, bPlanOk); if (!bCommit) return;
	if (!bPlanOk) { Buzz(); return; }
	if (Held >= 0) { R.Move(Held, X, Y, ToolDir); CancelTool(); }
	else { const Kind K = Tool; R.Place(K, X, Y, ToolDir, ToolRound); if (K == Kind::Digger) R.Learn(Lesson::Digger); const int32 D = ToolDir; if (R.CanAfford(K) != Result::Ok || K == Kind::Digger || K == Kind::Hopper || (S.phase == Phase::Build && !S.spare[int(K)])) CancelTool(); else { SetTool(K); ToolDir = D; } }
	GM->Fx->Play(TEXT("Purchase_Clunk"), 1, G, .45f, .05f, 5000);
}

void AWCPlayer::Plan(float Dt)
{
	auto* PC = Cast<APlayerController>(GetController()); if (!PC) return; Rules& R = GM->Rules; const State& S = R.Get();
	const float Pace = (Down(EKeys::LeftShift) ? 2600.f : 1500.f) * PlanHigh / 2000 * Dt;
	PlanAt.X += (float(Down(EKeys::W)) - float(Down(EKeys::S))) * Pace; PlanAt.Y += (float(Down(EKeys::D)) - float(Down(EKeys::A))) * Pace; PlanAt.X = FMath::Clamp(PlanAt.X, -4900., -300.); PlanAt.Y = FMath::Clamp(PlanAt.Y, -2100., 2100.);
	if (Pressed(EKeys::MouseScrollUp)) PlanHigh *= .88f;
	if (Pressed(EKeys::MouseScrollDown)) PlanHigh *= 1.13f;
	PlanHigh = FMath::Clamp(PlanHigh, 700.f, 3200.f); Camera->bUsePawnControlRotation = false; const FRotator Look(-56.5f, 0, 0); Camera->SetWorldLocationAndRotation(FMath::VInterpTo(Camera->GetComponentLocation(), FVector(PlanAt.X - PlanHigh * .66, PlanAt.Y, PlanHigh), Dt, 12), FMath::RInterpTo(Camera->GetComponentRotation(), Look, Dt, 12)); WantFov = 70;

	FVector O, D; if (!PC->DeprojectMousePositionToWorld(O, D) || D.Z > -.01) return;
	auto At = [&](float Z) { return O + D * ((Z - O.Z) / D.Z); }; const FVector G = At(IsTurret(Tool) ? AWCYard::ParapetZ : Tool == Kind::Wall ? 100.f : IsLane(Tool) ? 45.f : 0.f);
	// What the pointer is over, tallest first.
	Hover = HoverWall = -1; { const FVector T = At(AWCYard::ParapetZ + 15); if (FMath::Abs(T.X - 16) < 60) { const int32 m = FMath::RoundToInt32((T.Y + 2300) / 200); if (FMath::Abs(T.Y - MountY(m)) < 60) Hover = R.Mount(m); } }
	if (Hover < 0) for (float Z : {150.f, 45.f, 0.f}) { const FIntPoint C = CellAt(At(Z)); Hover = R.At(C.X, C.Y); if (Hover >= 0) { if (Z > 100 && IsLane(S.things[Hover].kind)) { Hover = -1; continue; } break; } }
	if (Hover < 0) { const FVector T = At(120); const int32 k = FMath::FloorToInt32((T.Y + 2400) / 400); if (T.X > -60 && T.X < 90 && R.HasWall(k)) HoverWall = k; }

	if (Pressed(EKeys::R)) { if (Tool == Kind::Belt && bDrag) bElbow = !bElbow; else if (Tool != Kind::None && !IsTurret(Tool) && Tool != Kind::Wall) ToolDir = (ToolDir + 1) % 4; else if (Tool == Kind::None && Hover >= 0 && !IsTurret(S.things[Hover].kind)) { const Thing T = S.things[Hover]; if (R.Move(Hover, T.x, T.y, (T.dir + 1) % 4) != Result::Ok) GM->Toast(TEXT("No room to turn it")); } }
	if (Pressed(EKeys::Q))
	{
		auto Next = [&](Round Q) { for (int32 k = 0; k < kRounds; ++k) { Q = Round((int(Q) + 1) % int(Round::Junk)); if (R.LayerOpen(kRoundDefs[int(Q)].layer)) break; } return Q; };
		if (Tool == Kind::Gate || Tool == Kind::Bay) ToolRound = Next(ToolRound == Round::Count ? Round::Rail : ToolRound); else if (Tool == Kind::None && Hover >= 0) R.SetRound(Hover, Next(S.things[Hover].round == Round::Count ? Round::Rail : S.things[Hover].round));
	}
	if (Down(EKeys::X) && Tool == Kind::None) PackHover();
	if (Pressed(EKeys::RightMouseButton)) { if (bDrag) bDrag = false; else CancelTool(); }
	const bool bPress = Pressed(EKeys::LeftMouseButton), bHold = Down(EKeys::LeftMouseButton);
	if (Tool == Kind::None) { AimPlan(G, false); if (bPress && Hover >= 0) PickUp(Hover); return; }
	if (Tool == Kind::Belt && Held < 0) { if (bPress) { bDrag = true; DragFrom = CellAt(G); } const bool bEnd = bDrag && !bHold; AimPlan(G, bEnd); if (bEnd) bDrag = false; return; }
	AimPlan(G, bPress);
}
