#include "City/CityLine.h"
#include "City/CityCrawler.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
using namespace wc;

int32 FCityLine::Outlet(int32 k) { return At(FVector2D(50 + Ship::Sx, k ? -300 : 300)); }
static float YawOf(int32 d) { return 90.f * (d & 3); }

void FCityLine::Setup(AWCCity* InCity)
{
	City = InCity; static const TCHAR* N[] = {TEXT("BW_Belt100"), TEXT("BW_Belt100_Surface"), TEXT("BW_BeltLeft"), TEXT("BW_BeltLeft_Surface"), TEXT("BW_BeltRight"), TEXT("BW_BeltRight_Surface"), TEXT("BW_BeltEnd"), TEXT("BW_Edge100"), TEXT("BW_Edge100_Surface"), TEXT("BW_EdgeTurn"), TEXT("BW_EdgeTurn_Surface"), TEXT("BW_Picker"), TEXT("BW_Picker_Head"), TEXT("BW_Picker_Lens"),
		TEXT("BW2_Edge2_100"), TEXT("BW2_Edge2_100_Surface_A"), TEXT("BW2_Edge2_100_Surface_B"), TEXT("BW2_Edge2_Turn"), TEXT("BW2_Edge2_Turn_Surface_A"), TEXT("BW2_Edge2_Turn_Surface_B"), TEXT("BW2_Edge2_Turn"), TEXT("BW2_Edge2_Turn_Surface_A"), TEXT("BW2_Edge2_Turn_Surface_B")};
	for (int32 k = 0; k < Kinds; ++k)
	{
		const bool bTop = FString(N[k]).Contains(TEXT("_Surface")); auto* M = WCA::Mesh(N[k]); Set[k] = WCA::AddInstanced(City, City->GetRootComponent(), M, false, !bTop); Set[k]->SetHasPerInstancePrevTransforms(k == Heads); if (k >= TwinL) Set[k]->SetRelativeScale3D(FVector(1, -1, 1));      // the art only bends right, so left is its mirror image
		if (bTop && M) if (auto* D = Set[k]->CreateDynamicMaterialInstance(0)) D->SetScalarParameterValue(TEXT("Speed"), 1.f);
	}
	for (int32 k = 0; k < 3; ++k) { Pale[k] = WCA::AddInstanced(City, City->GetRootComponent(), WCA::Mesh(N[k * 2]), false, false); Pale[k]->SetHasPerInstancePrevTransforms(false); }
}

FVector FCityLine::Spot(const FLineCell& Q, int32 i, float S, FVector2D* Way, float Off) const
{
	const FVector2D M = Mid(i), A = Dir(Q.In), B = Dir(Q.Out); const float Z = City->Body().DeckZ + Tread;
	if (!Q.Turns()) { if (Way) *Way = B; return FVector(M + B * (S - 50) + Dir(Q.Out + 1) * Off, Z); }
	const float R = Q.Bend(Off), q = S / R; if (Way) *Way = A * FMath::Cos(q) + B * FMath::Sin(q); return FVector(M - A * 50 + B * 50 - B * R * FMath::Cos(q) + A * R * FMath::Sin(q), Z);
}
void FCityLine::Double() { bTwin = true; ++Version; }

// ---------------------------------------------------------------- laying
TArray<int32> FCityLine::Path(int32 From, int32 To, bool bYFirst) const
{
	TArray<int32> P; if (From < 0 || To < 0) return P; int32 x = From % NX, y = From / NX; const int32 X = To % NX, Y = To / NX; P.Add(From);
	for (int32 k = 0; k < 2; ++k) if ((k == 0) == bYFirst) while (y != Y) { y += y < Y ? 1 : -1; P.Add(y * NX + x); } else while (x != X) { x += x < X ? 1 : -1; P.Add(y * NX + x); }
	return P;
}
int32 FCityLine::Cost(const TArray<int32>& P) const { int32 n = 0; for (int32 i : P) n += !Is(i); return n; }
bool FCityLine::OnThing(int32 i) const { if (i < 0 || Is(i)) return false; for (auto& T : City->Things) if (!T.Is(ECityThing::Pad) && CityOverlap({Mid(i), FVector2D(47, 43), 0, 60}, City->Foot(T, -4))) return true; return false; }
bool FCityLine::Can(const TArray<int32>& P, FString* Why, bool bEdge) const
{
	auto No = [&](const TCHAR* S) { if (Why) *Why = S; return false; }; if (!P.Num()) return No(TEXT("Out of reach"));
	for (int32 k = 0; k < P.Num(); ++k)
	{
		const int32 i = P[k]; if (Is(i)) { if (k > 0 && k < P.Num() - 1) return No(TEXT("There is a belt in the way")); if (k == 0 && P.Num() > 1 && !bEdge && C[i].K == FLineCell::Edge) return No(TEXT("The edge lane only gives to guns")); if (k == 0 && P.Num() > 1 && bEdge && C[i].K == FLineCell::Belt) return No(TEXT("Lead a plain belt into it instead")); if (k == 0 && P.Num() > 1 && C[i].bPicker) return No(TEXT("There is a picker on that one")); continue; }
		const FVector2D M = Mid(i); const FCityBlock B{M, FVector2D(47, 43), 0, 60}; if (FMath::Abs(M.X) > Ship::HalfL - 50 || FMath::Abs(M.Y) > Ship::HalfW - 100) return No(TEXT("Over the edge"));
		if (OnThing(i)) return No(P.Num() > 1 && k == P.Num() - 1 ? TEXT("Stop one square short: the belt tips in by itself") : TEXT("Something is standing there"));
		for (auto& X : City->Fixed) if (CityOverlap(B, X)) return No(X.High > 400 ? TEXT("A crane leg stands here") : TEXT("The intakes run here")); if (CityOverlap(B, {FVector2D(Ship::HatchX, 0), FVector2D(70, 70), 0})) return No(TEXT("Keep the garage hatch clear")); if (City->LadderWay(B)) return No(TEXT("Keep the way to the ladder clear")); if (City->Attic.Any() && City->Attic.Blocks(B, 60, nullptr, bEdge)) return No(TEXT("The gallery or one of its lifts stands here"));
	}
	if (Cost(P) > City->Spare[int(bEdge ? ECityThing::Edge : ECityThing::Belt)]) return No(bEdge ? TEXT("Not enough edge belt. Take some up, or buy more  [Tab]") : TEXT("Not enough belt. Buy another ten metres  [Tab]")); if (P.Num() == 1 && Is(P[0])) return No(TEXT("Hold and drag to lead a belt away from here")); return true;
}
void FCityLine::Lay(const TArray<int32>& P, int32 Single, bool bEdge)
{
	const auto Kind = bEdge ? FLineCell::Edge : FLineCell::Belt; if (bEdge) bOwn = true;
	auto Step = [&](int32 k) { const int32 a = P[k], b = P[k + 1], dx = b % NX - a % NX; return dx > 0 ? 0 : dx < 0 ? 2 : b > a ? 1 : 3; };
	for (int32 k = 0; k < P.Num(); ++k)
	{
		const int32 i = P[k]; const int8 d = int8(P.Num() == 1 ? Single & 3 : k + 1 < P.Num() ? Step(k) : Step(k - 1)); if (Is(i)) { if (k == 0 && P.Num() > 1 && C[i].K == Kind) C[i].Out = d; continue; }
		C[i] = FLineCell(); C[i].K = Kind; C[i].Out = C[i].In = d; --City->Spare[int(bEdge ? ECityThing::Edge : ECityThing::Belt)];
	}
	Join();
}
void FCityLine::Join()
{
	// A square bends towards whatever feeds it from behind, or failing that from one side.
	for (int32 i = 0; i < Cells; ++i)
	{
		FLineCell& Q = C[i];
		if (Q.K == FLineCell::Edge)
		{
			// The edge lane follows itself. Plain belts only ever join it from the side.
			int32 In = -1; for (int32 d = 0; d < 4 && In != Q.Out; ++d) { const int32 b = Next(i, d + 2 & 3); if (Is(b) && C[b].K == FLineCell::Edge && C[b].Out == d && d != (Q.Out + 2 & 3)) In = d; }
			if (In < 0) In = Q.Out; if (Q.In != In) { Q.In = int8(In); for (int32 k = 0; k < 2; ++k) for (auto& L : Q.Lane(k)) L.S = FMath::Min(L.S, Q.Len(Off(Q, k))); } continue;
		}
		if (Q.K != FLineCell::Belt) continue; int32 Best = -1; for (int32 k = 0; k < 2; ++k) if (i == Outlet(k)) Best = k ? 3 : 1;
		if (Best < 0) for (int32 d = 0; d < 4 && Best != Q.Out; ++d) { const int32 b = Next(i, d + 2 & 3); if (Is(b) && C[b].K == FLineCell::Belt && C[b].Out == d && d != (Q.Out + 2 & 3)) Best = d; }
		if (Best < 0) for (int32 d = 0; d < 4; ++d) { const int32 b = Next(i, d + 2 & 3); if (Is(b) && C[b].bPicker && ((C[b].Out + (C[b].Side > 0 ? 1 : 3)) & 3) == d && d != (Q.Out + 2 & 3)) Best = d; }
		if (Best < 0 || Best == (Q.Out + 2 & 3)) Best = Q.Out; if (Q.bPicker && Best != Q.Out) { Q.bPicker = false; ++City->Spare[int(ECityThing::Picker)]; } if (Q.In != Best) { Q.In = int8(Best); for (auto& L : Q.Lots) L.S = FMath::Min(L.S, Q.Len()); }
	}
	++Version;
}
bool FCityLine::Take(int32 i, bool* bPicker)
{
	if (!Is(i)) return false; FLineCell& Q = C[i]; if (bPicker) *bPicker = Q.bPicker; if (Q.bPicker) { Q.bPicker = false; ++City->Spare[int(ECityThing::Picker)]; Join(); return true; } const bool bEdge = Q.K == FLineCell::Edge; if (bEdge) bOwn = true;
	for (int32 k = 0; k < 2; ++k) for (auto& L : Q.Lane(k)) City->Shelve(L.R, L.N, L.V); C[i] = FLineCell(); ++City->Spare[int(bEdge ? ECityThing::Edge : ECityThing::Belt)]; Join(); return true;
}
int32 FCityLine::TakeRun(int32 i)
{
	// Everything that runs on from this square, both ways, as long as it is the same sort of belt.
	if (!Is(i)) return 0; const auto Kind = C[i].K; TArray<int32> Run = {i}; for (int32 k = 0; k < Run.Num(); ++k) for (int32 d = 0; d < 4; ++d) { const int32 a = Run[k], n = Next(a, d); if (Is(n) && C[n].K == Kind && (C[a].Out == d || C[n].Out == (d + 2 & 3))) Run.AddUnique(n); }
	for (int32 c : Run) { if (C[c].bPicker) Take(c); Take(c); } return Run.Num();
}
bool FCityLine::CanPick(int32 i, FString* Why) const { auto No = [&](const TCHAR* S) { if (Why) *Why = S; return false; }; if (!Is(i) || C[i].K != FLineCell::Belt) return No(TEXT("A picker straddles a belt")); if (C[i].Turns()) return No(TEXT("Only over a straight piece")); if (C[i].bPicker) return No(TEXT("There is one here already")); return true; }
void FCityLine::PutPicker(int32 i, Round R, int32 Side) { FLineCell& Q = C[i]; Q.bPicker = true; Q.Pick = R; Q.Side = int8(Side < 0 ? -1 : 1); Q.Cool = 0; Q.Picked = 0; Join(); }
void FCityLine::SetEdge(int32 Kind)
{
	if (bOwn)
	{
		// Somebody has their own ideas about where it goes. The new pieces come loose.
		if (Kind > EdgeKind) City->Spare[int(ECityThing::Edge)] += int32((Ship::RingX + Ship::RingY) * 4 / 100) - (EdgeKind ? int32(Ship::RingX * 2 / 100) - 1 : 0); EdgeKind = Kind; return;
	}
	EdgeKind = Kind; auto Put = [&](double X, double Y, int32 In, int32 Out) { const int32 i = At(FVector2D(X, Y)); if (C[i].K == FLineCell::Belt) { Take(i); if (Is(i)) Take(i); } C[i] = FLineCell(); C[i].K = FLineCell::Edge; C[i].In = int8(In); C[i].Out = int8(Out); };
	const double X = Ship::RingX, Y = Ship::RingY; if (Kind >= 1) for (double x = 100 - X; x < X - 50; x += 100) Put(x, Y, 2, 2);
	if (Kind >= 2) { for (double x = 100 - X; x < X - 50; x += 100) Put(x, -Y, 0, 0); for (double y = 100 - Y; y < Y - 50; y += 100) { Put(X, y, 1, 1); Put(-X, y, 3, 3); } Put(X, -Y, 0, 1); Put(X, Y, 1, 2); Put(-X, Y, 2, 3); Put(-X, -Y, 3, 0); }
	Join();
}

void FCityLine::Splice()
{
	// The deck has just been cut and pulled apart. Everything keeps its place on its own half; whatever used to run across the gap gets new belt, on the house.
	static TArray<FLineCell> Was; Was.Reset(); Was.Append(C); for (auto& Q : C) Q = FLineCell();
	auto Push = [&](int32 i, int32 d) { const FLineCell& Q = Was[i]; return Q.K != FLineCell::None && (Q.Out == d || (Q.bPicker && ((Q.Out + (Q.Side > 0 ? 1 : 3)) & 3) == d)); };
	auto To = [&](int32 i) { return Ship::Moved(Mid(i), Was[i].K == FLineCell::Edge); };      // the edge lane goes out with the rail
	for (int32 i = 0; i < Cells; ++i) if (Was[i].K != FLineCell::None) if (const int32 j = At(To(i)); j >= 0) C[j] = Was[i];
	// Things have not been moved yet when this runs, so a hopper or the dock across the cut still counts as a neighbour.
	for (int32 i = 0; i < Cells; ++i) for (int32 d = 0; d < 4; ++d)
	{
		if (!Push(i, d)) continue; const int32 n = Next(i, d); if (n < 0) continue; bool bTo = Was[n].K != FLineCell::None; if (!bTo) for (auto& T : City->Things) if (!T.Is(ECityThing::Pad) && CityOverlap({Mid(n), FVector2D(18, 18), 0}, City->Foot(T))) bTo = true; if (!bTo) continue;
		FVector2D A = To(i); const int32 Gaps = FMath::RoundToInt32(((To(n) - A) | Dir(d)) / 100) - 1; const bool bEdge = Was[i].K == FLineCell::Edge && Was[n].K == FLineCell::Edge;
		for (int32 k = 0; k < Gaps; ++k) { A += Dir(d) * 100; const int32 c = At(A); if (c < 0 || C[c].K != FLineCell::None) break; C[c].K = bEdge ? FLineCell::Edge : FLineCell::Belt; C[c].In = C[c].Out = int8(d); }
	}
	Join();
}

bool FCityLine::Skirt(int32 i)
{
	// Something now stands where a straight belt crosses. Lead it past, one metre to the side, if there is room.
	if (!Is(i) || C[i].K != FLineCell::Belt || C[i].Turns() || C[i].bPicker) return false; const int32 d = C[i].Out, a = Next(i, d + 2 & 3), b = Next(i, d); if (!Is(a) || !Is(b) || C[a].K != FLineCell::Belt || C[b].K != FLineCell::Belt || C[a].bPicker || C[b].bPicker || C[a].Out != d || C[b].In != d) return false;
	for (int32 q : {d + 1 & 3, d + 3 & 3})
	{
		const int32 s0 = Next(a, q), s1 = Next(i, q), s2 = Next(b, q); if (s0 < 0 || s1 < 0 || s2 < 0 || C[a].In == (q + 2 & 3) || C[b].Out == q) continue; if (!Can({s0, s1, s2})) continue;
		C[i] = FLineCell(); C[a].Out = int8(q); C[b].In = int8(q + 2 & 3); for (int32 s : {s0, s1, s2}) { C[s] = FLineCell(); C[s].K = FLineCell::Belt; C[s].In = C[s].Out = int8(d); } C[s0].In = int8(q); C[s2].Out = int8(q + 2 & 3); for (int32 s : {a, b}) { C[s].Lots.Reset(); C[s].Inner.Reset(); } ++Version; return true;
	}
	return false;
}

// ---------------------------------------------------------------- moving
bool FCityLine::Enter(int32 i, int32 From, FLineLot& L, int32 Ln)
{
	FLineCell& Q = C[i]; if (From == (Q.Out + 2 & 3) && !(Q.Turns() && From == Q.In)) return false; if (Q.K == FLineCell::Edge && L.Seed && City->EdgeRoom(L.R, L.V) <= Riding[int(L.R)][L.V] && From != Q.In) return false;
	const bool bEdge = Q.K == FLineCell::Edge; const int32 b = Next(i, From + 2 & 3); const bool bAlong = From == Q.In && (!bEdge || (Is(b) && C[b].K == FLineCell::Edge)); if (!bEdge || !bTwin) Ln = 0; else if (!bAlong) Ln = LaneOf[int(L.R)]; auto& Lots = Q.Lane(Ln);
	if (From == Q.In) { if (Lots.Num() && Lots.Last().S < Gap) return false; L.S = FMath::Max(0.f, L.S); Lots.Add(L); return true; }
	const float S = Q.Len(Off(Q, Ln)) / 2; int32 k = 0; for (; k < Lots.Num() && Lots[k].S > S; ++k) {} if ((k > 0 && Lots[k - 1].S - S < Gap) || (k < Lots.Num() && S - Lots[k].S < Gap)) return false; L.S = S; Lots.Insert(L, k); return true;
}
bool FCityLine::Pour(int32 i, Round R, float N, int32 V)
{
	if (!Is(i)) return false; FLineLot L; L.R = R; L.N = N; L.V = uint8(V); L.Seed = ++Count; const FLineCell& Q = C[i]; const int32 From = Q.Out + 1 & 3; return Enter(i, From == Q.In ? Q.Out + 3 & 3 : From, L, 0);
}
bool FCityLine::Send(int32 i, int32 d, FLineLot& L, int32 k) { const int32 n = Next(i, d); if (n < 0) return false; if (Is(n)) return Enter(n, d, L, k); return City->Tip(Mid(n), L.R, L.N, L.V); }

void FCityLine::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_Line);
	FMemory::Memzero(Riding); for (auto& Q : C) if (Q.K == FLineCell::Edge) for (int32 k = 0; k < 2; ++k) for (auto& L : Q.Lane(k)) ++Riding[int(L.R)][L.V];
	// Every caliber a gun on the rail is asking for keeps to one lane, turn and turn about.
	int32 Asked = 0; for (int32 r = 0; r < kRounds; ++r) LaneOf[r] = City->EdgeRoom(Round(r)) + City->EdgeRoom(Round(r), 1) + City->EdgeRoom(Round(r), 2) + City->EdgeRoom(Round(r), 3) > 0 ? Asked++ & 1 : 0;
	// The depot meters out whatever is in the tray, in the proportions it came in.
	for (int32 k = 0; k < 2; ++k) if (const int32 i = Outlet(k); Is(i) && C[i].K == FLineCell::Belt && (!C[i].Lots.Num() || C[i].Lots.Last().S >= Gap))
	{
		const double All = City->InTray(); if (All < Lot) continue; double u = Rng.FRand() * All; int32 r = 0; for (; r < kRounds - 1 && (u -= City->Tray[r]) > 0; ++r) {} const double n = FMath::Min(double(Lot), City->Tray[r]); if (n <= 0) continue; City->Tray[r] -= n; FLineLot L; L.R = Round(r); L.N = float(n); L.Seed = ++Count; if (Round(r) == Round::Junk && Rng.FRand() < FCitySalvage::Piece * n / Lot) { L.V = Rng.FRand() < FCitySalvage::Angles ? FCitySalvage::Angle : FCitySalvage::Spool; L.N = 1; } C[i].Lots.Add(L);      // now and then the junk is something
	}
	const int32 Turn0 = int32(Count) % Cells; for (int32 k = 0; k < Cells; ++k)
	{
		const int32 i = (k + Turn0) % Cells; FLineCell& Q = C[i]; if (Q.K == FLineCell::None) continue; Q.Cool = FMath::Max(0.f, Q.Cool - Dt); Q.Head = FMath::Max(0.f, Q.Head - Dt * 4); Q.bStuck = false; for (int32 v = 0; v < (bTwin && Q.K == FLineCell::Edge ? 2 : 1); ++v)
		{
			auto& Lots = Q.Lane(v); float& Stall = v ? Q.Stall2 : Q.Stall; const float Len = Q.Len(Off(Q, v)); float Limit = 1e9f; bool bHeld = false;
			for (int32 a = 0; a < Lots.Num(); ++a)
			{
				FLineLot& L = Lots[a]; const float Was = L.S; L.S = FMath::Min3(L.S + Speed * Dt, Limit, Len + .01f); if (L.S < Was) L.S = Was;
				if (Q.bPicker && Q.Cool <= 0 && L.R == Q.Pick && !L.V && Was < 52 && L.S >= 45) { FLineLot M = L; if (Send(i, Q.Out + (Q.Side > 0 ? 1 : 3) & 3, M)) { Moved += L.N; ++Q.Picked; Q.Cool = City->PickerRest(); Q.Head = 1; Lots.RemoveAt(a--); continue; } }
				if (a == 0 && L.S >= Len) { FLineLot M = L; M.S = 0; if (Send(i, Q.Out, M, v)) { Lots.RemoveAt(a--); continue; } L.S = Len; bHeld = true; } Limit = L.S - Gap;
			}
			Q.bStuck |= bHeld; Stall = bHeld ? Stall + Dt : 0;
			// A round nobody at the end can use gets swept into the bins. It takes four seconds, which is what pickers are for.
			if (Stall > 4) { Stall = 0; const int32 n = Next(i, Q.Out); const FLineLot L = Lots[0]; if (n < 0 ? Q.K == FLineCell::Edge : Is(n) ? C[n].K == FLineCell::Edge && City->EdgeRoom(L.R, L.V) == 0 : Q.K == FLineCell::Edge || City->Wrong(Mid(n), L.R, L.V)) { City->Shelve(L.R, L.N, L.V); Lots.RemoveAt(0); } }
		}
	}
}
int32 FCityLine::EdgeNear(const FVector2D& G, FVector2D* From, float* Yaw) const
{
	// The nearest piece of edge lane straight in line with the gun, up to three metres off, whichever side it runs on.
	int32 Best = -1; double Bd = 330; for (int32 d = 0; d < 4; ++d) for (int32 k = 1; k <= 3; ++k)
	{
		const int32 i = At(G + Dir(d) * (100 * k)); if (!Is(i) || C[i].K != FLineCell::Edge) continue; const FVector2D M = Mid(i); const double D = d & 1 ? FMath::Abs(M.Y - G.Y) : FMath::Abs(M.X - G.X); if (D >= Bd) break;
		Bd = D; Best = i; const FVector2D E = d & 1 ? FVector2D(G.X, M.Y) : FVector2D(M.X, G.Y), O = -Dir(d); if (From) *From = E + O * 36; if (Yaw) *Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(O.Y, O.X))); break;
	}
	return Best;
}
float FCityLine::Tap(int32 i, Round R, int32 V) { if (!Is(i)) return 0; for (int32 v = 0; v < 2; ++v) if (auto& L = C[i].Lane(v); true) for (int32 k = 0; k < L.Num(); ++k) if (L[k].R == R && L[k].V == V && L[k].S > 25) { const float n = L[k].N; L.RemoveAt(k); --Riding[int(R)][V]; Moved += n; return n; } return 0; }

// ---------------------------------------------------------------- what it looks like
void FCityLine::Show()
{
	Shown = Version; TArray<FTransform> T[Kinds]; HeadT.Reset(); HeadI.Reset(); for (auto* N : Names) if (N) N->DestroyComponent(); Names.Reset(); const float DZ = City->Body().DeckZ;
	for (int32 i = 0; i < Cells; ++i)
	{
		const FLineCell& Q = C[i]; if (Q.K == FLineCell::None) continue; const bool bEdge = Q.K == FLineCell::Edge; const FVector M(Mid(i), DZ);
		if (Q.Turns()) { const FTransform A(FRotator(0, YawOf(Q.In), 0), M - FVector(Dir(Q.In) * 50, 0)); const bool bR = (Q.In + 1 & 3) == Q.Out; if (bEdge && bTwin) for (int32 k = 0; k < 3; ++k) { if (bR) T[TwinR + k].Add(A); else { const FVector P = A.GetLocation(); T[TwinL + k].Add(FTransform(FRotator(0, -YawOf(Q.In), 0), FVector(P.X, -P.Y, P.Z))); } } else if (bEdge && bR) { T[Corner].Add(A); T[CornerTop].Add(A); } else { T[bR ? Right : Left].Add(A); T[bR ? RightTop : LeftTop].Add(A); } }
		else if (bEdge && City->Attic.Bare(i)) {}      // the bucket lift brings its own piece
		else { const FTransform A(FRotator(0, YawOf(Q.Out), 0), M); if (bEdge && bTwin) for (int32 k = 0; k < 3; ++k) T[Twin + k].Add(A); else { T[bEdge ? Side : Straight].Add(A); T[bEdge ? SideTop : StraightTop].Add(A); } }
		if (const int32 n = Next(i, Q.Out); !Is(n)) { const FTransform A(FRotator(0, YawOf(Q.Out), 0), M); T[End].Add(A); }
		if (!Q.bPicker) continue; const FTransform A(FRotator(0, YawOf(Q.Out) + (Q.Side > 0 ? 0 : 180), 0), M); T[Post].Add(A); T[Lens].Add(FTransform(A.GetRotation(), M + FVector(0, 0, 126))); HeadI.Add(i); HeadT.Add(FTransform(A.GetRotation(), M + FVector(0, 0, 101)));
		for (float s : {-1.f, 1.f})
		{
			auto* N = NewObject<UTextRenderComponent>(City); N->SetupAttachment(City->GetRootComponent()); const FVector2D O = Dir(Q.Out + 1) * s; N->SetRelativeLocationAndRotation(M + FVector(O * 49.5, 106), FRotator(0, float(FMath::RadiansToDegrees(FMath::Atan2(O.Y, O.X))), 0)); N->SetText(FText::FromString(WCA::RoundName(Q.Pick).ToString().ToUpper())); N->SetWorldSize(Q.Pick == Round::Slug ? 7 : 10);
			N->SetHorizontalAlignment(EHTA_Center); N->SetVerticalAlignment(EVRTA_TextCenter); N->SetTextRenderColor(FColor(26, 25, 22)); N->RegisterComponent(); City->AddInstanceComponent(N); Names.Add(N);
		}
	}
	T[Heads] = HeadT; for (int32 k = 0; k < Kinds; ++k) { Set[k]->ClearInstances(); if (T[k].Num()) Set[k]->AddInstances(T[k], false, false, false); }
}
void FCityLine::Draw(FWCInstPool* Pools, const FTransform& W, float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_LineDraw);
	if (Shown != Version) Show(); static const float Sz[] = {1.7f, 1.9f, 1.55f, 1.5f, 1.05f, 1.2f, 1.2f, 1.6f};
	for (int32 i = 0; i < Cells; ++i) { FLineCell& Q = C[i]; for (int32 v = 0; v < 2; ++v) for (auto& L : Q.Lane(v))
	{
		// A small heap that settles into the tread and stays the same heap all the way.
		FVector2D D; const FVector P = Spot(Q, i, L.S, &D, Off(Q, v)); const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); int32 n = FMath::Clamp(FMath::CeilToInt32(L.N / 3), 1, 7); uint32 h = L.Seed * 2654435761u;
			if (L.V && L.R == Round::Junk) { Pools[7 + L.V].Add(L.Slot[0], FTransform(FRotator(0, Yaw + float(h >> 24 & 63) - 32, 0), P) * W); continue; } if (L.V) { n = FMath::Min(n, 6); Pools[9 + L.V].Add(L.Slot[6], FTransform(FRotator(0, Yaw, 0), P) * W); }
		for (int32 k = 0; k < n; ++k) { h = h * 1664525u + 1013904223u; const float a = float(h >> 8 & 255) / 255 - .5f, b = float(h >> 16 & 255) / 255 - .5f; const FVector O(CityTurn(FVector2D(a * 15, k < 5 ? (k - 2) * 7.5 + b * 5 : b * 16), Yaw), (k < 5 ? 1.5f : 4.6f)); Pools[int(L.R)].Add(L.Slot[k], FTransform(FRotator(b * 12, Yaw + 90 + a * 70, 0), P + O, FVector(Sz[int(L.R)])) * W); }
	} }
	bool bAny = false; for (int32 k = 0; k < HeadI.Num(); ++k) { const float h = C[HeadI[k]].Head; const float Z = City->Body().DeckZ + 101 - 15 * FMath::Sin(h * PI); if (FMath::Abs(HeadT[k].GetLocation().Z - Z) > .05) { HeadT[k].SetLocation(FVector(HeadT[k].GetLocation().X, HeadT[k].GetLocation().Y, Z)); bAny = true; } } if (bAny) Set[Heads]->BatchUpdateInstancesTransforms(0, HeadT, false, true, false);
}
void FCityLine::NoGhost() { for (auto* P : Pale) if (P && P->GetInstanceCount()) P->ClearInstances(); }
void FCityLine::Ghost(const TArray<int32>& P, int32 Single, bool bOk, UMaterialInstanceDynamic* M)
{
	NoGhost(); if (!P.Num()) return; TArray<FTransform> T[3]; const float DZ = City->Body().DeckZ + 1; auto Step = [&](int32 k) { const int32 a = P[k], b = P[k + 1], dx = b % NX - a % NX; return dx > 0 ? 0 : dx < 0 ? 2 : b > a ? 1 : 3; };
	for (int32 k = 0; k < P.Num(); ++k) { const int32 Out = P.Num() == 1 ? Single & 3 : k + 1 < P.Num() ? Step(k) : Step(k - 1), In = k > 0 ? Step(k - 1) : Is(P[k]) ? C[P[k]].In : P[k] == Outlet(0) ? 1 : P[k] == Outlet(1) ? 3 : Out; if (k > 0 && Is(P[k])) continue; const FVector C0(Mid(P[k]), DZ); const int32 s = In == Out || In == (Out + 2 & 3) ? 0 : (In + 1 & 3) == Out ? 2 : 1; T[s].Add(s ? FTransform(FRotator(0, YawOf(In), 0), C0 - FVector(Dir(In) * 50, 0)) : FTransform(FRotator(0, YawOf(Out), 0), C0)); }
	for (int32 s = 0; s < 3; ++s) { if (M) for (int32 m = 0; m < Pale[s]->GetNumMaterials(); ++m) Pale[s]->SetMaterial(m, M); if (T[s].Num()) Pale[s]->AddInstances(T[s], false, false, false); }
}
