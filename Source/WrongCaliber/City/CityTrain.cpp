#include "City/CityTrain.h"
#include "City/CityLand.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCFx.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

static float Norm(float A) { return FRotator::NormalizeAxis(A); }
static constexpr float Aft = -2990, Shelf = 385, Gap[] = {0, 308, 608};      // where it comes down behind the ship; how far each wagon trails the engine
static const FVector Hold[] = {FVector(-57, 0, 74), FVector(50, 0, 74), FVector(62, 0, 74)};
FVector FCityTrain::Berth(int32 i) { return FVector(-2750, -658 - Gap[i], Shelf); }

void FCityTrain::Setup(AWCCity* InCity)
{
	if (bOn) return; City = InCity; bOn = true; auto* Root = City->GetRootComponent(); auto Pin = [&](USceneComponent* P, const FVector& At) { auto* N = NewObject<USceneComponent>(City); N->SetMobility(EComponentMobility::Movable); N->SetupAttachment(P); N->SetRelativeLocation(At); N->RegisterComponent(); City->AddInstanceComponent(N); return N; };
	WCA::AddMesh(City, Root, TEXT("UP_Cradle"), FTransform::Identity); for (int32 k = 0; k < 2; ++k) { Davit[k] = Pin(Root, FVector(-2510, k ? -1116 : -816, 385)); WCA::AddMesh(City, Davit[k], TEXT("UP_Davit"), FTransform::Identity); Rope[k] = WCA::AddBox(City, Root, FVector::ZeroVector, FRotator::ZeroRotator, FVector(5, 5, 100), TEXT("M_Metal"), true, false); }
	for (int32 i = 0; i < 3; ++i) { Car[i].Part = Pin(Root, Berth(i)); WCA::AddMesh(City, Car[i].Part, i ? TEXT("UP_Train_Wagon") : TEXT("UP_Train_Loco"), FTransform::Identity); }
	WCA::AddMesh(City, Car[0].Part, TEXT("UP_Train_Lens"), FTransform::Identity); Claw = Pin(Car[2].Part, FVector(-85, 0, 74)); WCA::AddMesh(City, Claw, TEXT("UP_Train_Claw"), FTransform::Identity); Cable = WCA::AddBox(City, Root, FVector::ZeroVector, FRotator::ZeroRotator, FVector(4, 4, 100), TEXT("M_Metal"), true, false); Cable->SetVisibility(false);
	auto* L = NewObject<USpotLightComponent>(City); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(Car[0].Part); L->SetRelativeLocationAndRotation(FVector(158, 0, 135), FRotator(-7, 0, 0)); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(260); L->SetLightColor(FLinearColor(1, .86f, .6f)); L->SetInnerConeAngle(16); L->SetOuterConeAngle(34); L->SetAttenuationRadius(2200); L->SetCastShadows(false); L->RegisterComponent(); City->AddInstanceComponent(L);
	Snap(); Winched = 0;
}

// ---------------------------------------------------------------- the lie of the land, on two-metre squares
int32 FCityTrain::Cell(const FVector2D& P) const { const int32 x = FMath::FloorToInt32((P.X - O.X) / C), y = FMath::FloorToInt32((P.Y - O.Y) / C); return x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x; }
FVector2D FCityTrain::Mid(int32 i) const { return FVector2D(O.X + (i % W + .5) * C, O.Y + (i / W + .5) * C); }
void FCityTrain::Map()
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_TrainMap);
	const FVector2D At0 = City->Frame().P; O = FVector2D(FMath::RoundToDouble(At0.X / C) - W / 2, FMath::RoundToDouble(At0.Y / C) - H / 2) * C;      // the ship in the middle, always
	Shut.Init(0, W * H); auto Mark = [&](const FCityBlock& B, float Grow) { const FVector2D Hf = B.Half + FVector2D(Grow, Grow); const double R = Hf.Size(); const int32 x0 = FMath::Max(0, FMath::FloorToInt32((B.C.X - R - O.X) / C)), x1 = FMath::Min(W - 1, FMath::FloorToInt32((B.C.X + R - O.X) / C)), y0 = FMath::Max(0, FMath::FloorToInt32((B.C.Y - R - O.Y) / C)), y1 = FMath::Min(H - 1, FMath::FloorToInt32((B.C.Y + R - O.Y) / C)); for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) { const FVector2D q = CityTurn(Mid(y * W + x) - B.C, -B.Yaw); if (FMath::Abs(q.X) < Hf.X && FMath::Abs(q.Y) < Hf.Y) Shut[y * W + x] = 1; } };
	for (auto& B : City->Walls()) if (B.High > 0) Mark(B, 165); const FCityFrame& F = City->Frame(); Mark(City->HullBlock(F, 150), 0); Mark({FVector2D(F.Out(FVector(-2790, 0, 0))), FVector2D(390, 330), F.Yaw}, 110);      // the ship, and its ramp
	for (int32 i = 0; i < W * H; ++i) { const FVector2D P = Mid(i); if (!CityLand::Open(P, 3000) || City->Ground(P) > 128) Shut[i] = 1; }
}
void FCityTrain::Flood(const FVector2D& A)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCCity_TrainFlood);
	Far.Init(1e9f, W * H); From.Init(-1, W * H); const int32 S0 = Near(A, 900); if (S0 < 0) return; struct FN { float D; int32 I; bool operator<(const FN& o) const { return D < o.D; } }; TArray<FN> Q; Far[S0] = 0; Q.HeapPush({0, S0}); static const int32 X[] = {1, -1, 0, 0, 1, 1, -1, -1}, Y[] = {0, 0, 1, -1, 1, -1, 1, -1};
	while (Q.Num()) { FN n; Q.HeapPop(n, EAllowShrinking::No); if (n.D > Far[n.I]) continue; const int32 x = n.I % W, y = n.I / W; for (int32 k = 0; k < 8; ++k) { const int32 a = x + X[k], b = y + Y[k]; if (a < 0 || b < 0 || a >= W || b >= H) continue; const int32 c = b * W + a; if (Shut[c] || (k > 3 && (Shut[y * W + a] || Shut[b * W + x]))) continue; const float D = n.D + (k > 3 ? 283.f : 200.f); if (D < Far[c]) { Far[c] = D; From[c] = n.I; Q.HeapPush({D, c}); } } }
}
int32 FCityTrain::Near(const FVector2D& P, double R) const { int32 B = -1; double Bd = R; const int32 n = int32(R / C) + 1, x = FMath::FloorToInt32((P.X - O.X) / C), y = FMath::FloorToInt32((P.Y - O.Y) / C); for (int32 b = -n; b <= n; ++b) for (int32 a = -n; a <= n; ++a) { const int32 X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= W || Y >= H || Shut[Y * W + X]) continue; const double d = FVector2D::Distance(P, Mid(Y * W + X)); if (d < Bd) { Bd = d; B = Y * W + X; } } return B; }
bool FCityTrain::Clear(const FVector2D& A, const FVector2D& B) const { const double L = FVector2D::Distance(A, B); for (double s = 0; s <= L; s += 70) if (const int32 i = Cell(A + (B - A) * (s / FMath::Max(1., L))); i < 0 || Shut[i]) return false; return true; }
bool FCityTrain::Path(int32 To)
{
	Way.Reset(); Leg = 0; if (To < 0 || Far[To] > 1e8f) return false; TArray<FVector2D> P; for (int32 i = To; i >= 0; i = From[i]) P.Add(Mid(i)); Algo::Reverse(P); for (int32 i = 0; i < P.Num();) { int32 j = P.Num() - 1; for (; j > i + 1 && !Clear(P[i], P[j]); --j) {} j = FMath::Min(j, P.Num() - 1); if (j <= i) j = i + 1; if (j >= P.Num()) break; Way.Add(P[j]); i = j; } if (!Way.Num()) Way.Add(P.Last()); if (!Clear(FVector2D(Car[0].P), Way[0]) && FVector2D::Distance(P[0], Way[0]) > 1) Way.Insert(P[0], 0); return true;
}

// ---------------------------------------------------------------- what to fetch
int32 FCityTrain::Within() const
{
	auto* G = AWCCityMode::Get(City); int32 n = 0; if (!G) return 0; for (auto& K : G->Land->Loot) n += !K.bGone && FVector2D::Distance(FVector2D(K.P), City->Frame().P) < Range; for (auto& F : City->Crane.Finds) n += F.Kind == ECityThing::Wreck && F.S == FCityFind::Street && FVector2D::Distance(FVector2D(F.P), City->Frame().P) < Range; return n;
}
bool FCityTrain::Pick()
{
	auto* G = AWCCityMode::Get(City); Prey = FPrey(); if (!G || Cargo.Num() >= Most) return false; Map(); Flood(FVector2D(Car[0].P)); double Bd = 1e8; int32 To = -1; auto Try = [&](const FVector& P, double Extra) { if (FVector2D::Distance(FVector2D(P), City->Frame().P) > Range) return false; const int32 c = Near(FVector2D(P), 620); if (c < 0 || Far[c] + Extra >= Bd) return false; Bd = Far[c] + Extra; To = c; return true; };
	for (int32 i = 0; i < G->Land->Loot.Num(); ++i) if (auto& K = G->Land->Loot[i]; !K.bGone && !NoLoot.Contains(i) && Try(K.P, 0)) { Prey = FPrey(); Prey.Loot = i; Prey.P = K.P; }
	for (int32 i = 0; i < City->Crane.Finds.Num(); ++i) if (auto& F = City->Crane.Finds[i]; F.Kind == ECityThing::Wreck && F.S == FCityFind::Street && !NoFind.Contains(i) && Try(F.P, 1200)) { Prey = FPrey(); Prey.Find = i; Prey.P = F.P; }      // easy things first
	return To >= 0 && Path(To);
}
bool FCityTrain::Send(FString* Why)
{
	auto No = [&](const TCHAR* X) { if (Why) *Why = X; return false; }; if (!bOn || Out()) return No(TEXT("It is already out")); if (City->WorksT >= 0 || City->Lock > 0) return No(TEXT("Not now")); if (FMath::Abs(City->Drive.V) > 5) return No(TEXT("Stop the ship first. It is a train, not a stuntman.")); if (!Within()) return No(TEXT("Nothing worth fetching within a hundred and forty metres"));
	const FCityFrame& F = City->Frame(); for (int32 i = 0; i < 3; ++i) { const FVector2D P(F.Out(FVector(Aft, Berth(i).Y, 0))); if (City->Ground(P) > 170) return No(TEXT("Too much ammunition behind the ship to put it down")); for (auto& B : City->Walls()) if (B.High > 0 && CityOverlap({P, FVector2D(95, 165), F.Yaw}, B)) return No(TEXT("There is something in the way behind the ship")); if (FMath::Abs(P.Y) > 9500 || P.X < O.X + 60) return No(TEXT("There is no ground behind the ship")); }
	S = Down; T = 0; V = 0; ++Trips; NoLoot.Reset(); NoFind.Reset(); City->Sound(TEXT("Purchase_Clunk")); return true;
}
void FCityTrain::Recall() { if (S == Going || (S == Taking && !bTaken)) { S = Home; Think = Still = 0; Way.Reset(); } }

// ---------------------------------------------------------------- moving
void FCityTrain::Place(int32 i, const FVector& P, float Yaw, float Pitch) { Car[i].P = P; Car[i].Yaw = Yaw; Car[i].Pitch = Pitch; Car[i].Part->SetWorldLocationAndRotation(P, FRotator(Pitch, Yaw, 0)); }
void FCityTrain::Roll(const FVector2D& To, float Dt, float Top)
{
	const FVector2D A(Car[0].P), D = To - A; const float E = D.Size() < 1 ? 0 : Norm(float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))) - Car[0].Yaw); const float Want = Top * FMath::Clamp(1 - FMath::Abs(E) / 75, .2f, 1.f); V = FMath::FInterpConstantTo(V, Want, Dt, Want > V ? 260 : 700); float Yaw = Norm(Car[0].Yaw + FMath::Clamp(E, -115 * Dt, 115 * Dt)); const FVector2D N = A + CityTurn(FVector2D(1, 0), Yaw) * V * Dt;
	Car[0].P = FVector(N, Car[0].P.Z); Car[0].Yaw = Yaw; if (!Trail.Num() || FVector2D::Distance(Trail.Last(), N) > 14) { Trail.Add(N); if (Trail.Num() > 120) Trail.RemoveAt(0, Trail.Num() - 120, EAllowShrinking::No); }
	if (V > 90 && (Bite -= Dt) <= 0) { Bite = .15f; const FVector Fw = FRotator(0, Yaw, 0).Vector(); const int32 K = City->Mob()->HitArea(FVector(N, Car[0].P.Z) + Fw * 110, 165, 600, 4); if (K) City->FxPlay(TEXT("Impact_Flesh"), Car[0].P, .7f); if (FMath::Fmod(T, .6f) < .15f) City->FxDust(Car[2].P - Fw * 120, 45); }
}
void FCityTrain::Follow(float Dt)
{
	// The wagons go exactly where the engine went, and everything sits on the ground it is on.
	auto Back = [&](double s) { FVector2D P(Car[0].P); for (int32 i = Trail.Num() - 1; i >= 0; --i) { const double n = FVector2D::Distance(P, Trail[i]); if (s <= n) return n < 1e-6 ? P : P + (Trail[i] - P) * (s / n); s -= n; P = Trail[i]; } return P; };
	for (int32 i = 0; i < 3; ++i)
	{
		FVector2D P(Car[0].P); float Yaw = Car[0].Yaw; if (i) { const FVector2D A = Back(Gap[i] - 118), B = Back(Gap[i] + 118), D = A - B; P = (A + B) / 2; if (D.Size() > 20) Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); }
		const FVector2D Fw = CityTurn(FVector2D(1, 0), Yaw); const float a = City->Ground(P + Fw * 115), b = City->Ground(P - Fw * 115); const float Zt = (a + b) / 2, Pt = float(FMath::RadiansToDegrees(FMath::Atan2(a - b, 230.f))); Place(i, FVector(P, FMath::FInterpTo(float(Car[i].P.Z), Zt, Dt, 10)), Yaw, FMath::FInterpTo(Car[i].Pitch, Pt, Dt, 7));
	}
}
void FCityTrain::Snap()
{
	if (!bOn) return; if (Out()) ++Winched; S = Rest; V = 0; Unload(); for (int32 i = 0; i < 3; ++i) { Car[i].Part->SetRelativeLocationAndRotation(Berth(i), FRotator(0, 90, 0)); Car[i].P = City->Frame().Out(Berth(i)); Car[i].Yaw = City->Frame().Yaw + 90; Car[i].Pitch = 0; } Claw->SetRelativeRotation(FRotator::ZeroRotator); Cable->SetVisibility(false); Lean = 0; for (auto* D : Davit) D->SetRelativeRotation(FRotator::ZeroRotator); Ropes(true);
}
void FCityTrain::Unload()
{
	auto* G = AWCCityMode::Get(City); TArray<int32> K; int32 Scrap = 0; for (auto& Q : Cargo) { if (Q.Part) Q.Part->DestroyComponent(); if (Q.bScrap) ++Scrap; else K.Add(Q.Kind); } const int32 n = Cargo.Num(); Cargo.Reset(); if (!n) return; Fetched += n; City->Orders.Parts += Scrap; if (G && K.Num()) G->Bring(K); if (Scrap && City->Toast) City->Toast(FString::Printf(TEXT("The 4:15 brought %d %s of parts. It was a car."), Scrap, Scrap > 1 ? TEXT("crates") : TEXT("crate"))); City->Sound(TEXT("Unlock_Chime"));
}
void FCityTrain::Ropes(bool bShow)
{
	// From the eye of each arm to the coupling it lifts by.
	const FCityFrame& F = City->Frame(); for (int32 k = 0; k < 2; ++k)
	{
		Rope[k]->SetVisibility(bShow); if (!bShow) continue; const FRotator R(Lean, 0, 0); const FVector A = FVector(-2510, k ? -1116 : -816, 385) + R.RotateVector(FVector(-240, 0, 242)), B = F.In(Car[k].P + FRotator(Car[k].Pitch, Car[k].Yaw, 0).RotateVector(FVector(k ? -150 : -158, 0, 60))), D = B - A; const double L = FMath::Max(1., D.Size()); Rope[k]->SetRelativeLocationAndRotation((A + B) / 2, FRotationMatrix::MakeFromZ(D / L).Rotator()); Rope[k]->SetRelativeScale3D(FVector(.05, .05, L / 100));
	}
}
void FCityTrain::Take(float Dt)
{
	// The claw points, a cable goes out, and whatever it was comes along the ground and hops aboard.
	auto* G = AWCCityMode::Get(City); T += Dt; V = 0; if (!G) { S = Home; return; } Claw->SetRelativeRotation(FRotator(0, FMath::Sin(T * 3) * 13, 0)); const FVector Tip = Car[2].Part->GetComponentTransform().TransformPosition(FVector(36, 0, 104)); auto Pull = [&](const FVector& To) { const FVector D = To - Tip; const double L = FMath::Max(1., D.Size()); Cable->SetWorldLocationAndRotation(Tip + D / 2, FRotationMatrix::MakeFromZ(D / L).Rotator()); Cable->SetWorldScale3D(FVector(.05, .05, L / 100)); };
	if (!bTaken)
	{
		const bool bCar = Prey.Find >= 0, bStill = bCar ? City->Crane.Finds.IsValidIndex(Prey.Find) && City->Crane.Finds[Prey.Find].S == FCityFind::Street : G->Land->Loot.IsValidIndex(Prey.Loot) && !G->Land->Loot[Prey.Loot].bGone; if (!bStill) { Cable->SetVisibility(false); S = Pick() ? Going : Home; Think = 0; return; }
		Cable->SetVisibility(true); Pull(FMath::Lerp(Tip, Prey.P + FVector(0, 0, bCar ? 90 : 40), FMath::SmoothStep(0.f, 1.f, FMath::Min(T / .7f, 1.f))));
		if (bCar) { if (FMath::Fmod(T, .5f) < Dt) { City->FxPlay(TEXT("Wall_Hit"), Prey.P, .5f); City->FxDust(Prey.P + FVector(0, 0, 60), 70); } if (T < 3.2f) return; City->Crane.Flatten(Prey.Find); } else if (T < .8f) return; else G->TakeLoot(Prey.Loot);
		FCargo Q; Q.bScrap = bCar; Q.Kind = bCar ? 1 : G->Land->Loot[Prey.Loot].Kind; const int32 n = Cargo.Num(); Q.Part = WCA::AddMesh(City, City->GetRootComponent(), Q.Kind ? TEXT("Parts_Crate") : TEXT("Fuel_Drum"), FTransform::Identity); Q.Part->AttachToComponent(Car[n < 2 ? 1 : 2].Part, FAttachmentTransformRules::KeepWorldTransform); Cargo.Add(Q); TakeAt = Prey.P; TakeAt.Z = City->Ground(FVector2D(TakeAt)) + 4; bTaken = true; T = 0; return;
	}
	FCargo& Q = Cargo.Last(); const int32 n = Cargo.Num() - 1; const FVector End = Car[n < 2 ? 1 : 2].Part->GetComponentTransform().TransformPosition(Hold[n]); const float a = FMath::Clamp(T / 2.2f, 0.f, 1.f), b = FMath::Clamp((T - 2.2f) / .7f, 0.f, 1.f); FVector Side = TakeAt - End; Side.Z = 0; const FVector Foot = End + Side.GetSafeNormal() * FMath::Min(170., Side.Size()); FVector P = FMath::Lerp(TakeAt, FVector(Foot.X, Foot.Y, City->Ground(FVector2D(Foot)) + 4), FMath::SmoothStep(0.f, 1.f, a)); if (a < 1) P.Z = City->Ground(FVector2D(P)) + 4; if (b > 0) P = FMath::Lerp(P, End, FMath::SmoothStep(0.f, 1.f, b)) + FVector(0, 0, FMath::Sin(b * PI) * 90);
	Q.Part->SetWorldLocationAndRotation(P, FRotator(0, Car[n < 2 ? 1 : 2].Yaw + (1 - b) * 40, 0)); Cable->SetVisibility(b < 1); Pull(P + FVector(0, 0, 40));
	if (b >= 1) { Q.Part->SetRelativeLocationAndRotation(Hold[n], FRotator::ZeroRotator); City->FxPlay(TEXT("Purchase_Clunk"), End, .7f); Claw->SetRelativeRotation(FRotator::ZeroRotator); bTaken = false; S = Pick() ? Going : Home; T = Think = Still = 0; }
}
void FCityTrain::Advance(float Dt)
{
	if (!bOn) return; const FCityFrame& F = City->Frame();
	if (S == Rest) { for (int32 i = 0; i < 3; ++i) { Car[i].P = F.Out(Berth(i)); Car[i].Yaw = F.Yaw + 90; } return; }
	if (S == Down || S == Hoist)
	{
		// Up off the shelf, out over the stern, down. Coming home is the same film backwards. All of it in the ship's frame, so the ship may do as it likes.
		T += Dt; const bool bDn = S == Down; const float q = bDn ? T : 7.5f - T; auto Ease = [](float a) { return FMath::SmoothStep(0.f, 1.f, FMath::Clamp(a, 0.f, 1.f)); }; const float u = Ease(q / 1.2f), o = Ease((q - 1.f) / 2.2f), d = Ease((q - 3.2f) / 4.2f), In = bDn ? 1 : FMath::Min(1.f, T / .9f); Lean = 35 * o;
		for (int32 i = 0; i < 3; ++i) { const FVector B = Berth(i); FVector L(FMath::Lerp(B.X, double(Aft), double(o)), B.Y, Shelf + 36 * u); const FVector2D G(F.Out(FVector(Aft, B.Y, 0))); const FVector2D Fw = CityTurn(FVector2D(0, 1), F.Yaw); const float a = City->Ground(G + Fw * 115), b = City->Ground(G - Fw * 115); L.Z = FMath::Lerp(L.Z, (a + b) / 2., double(d)); if (q < 1.2f && d <= 0) L.Z = Shelf + 36 * u; if (In < 1) L = FMath::Lerp(Fr[i], L, FMath::SmoothStep(0.f, 1.f, In)); Place(i, F.Out(L), F.Yaw + 90 + (In < 1 ? FrYaw[i] * (1 - In) : 0), float(FMath::RadiansToDegrees(FMath::Atan2(a - b, 230.f))) * d); }
		for (int32 k = 0; k < 2; ++k) Davit[k]->SetRelativeRotation(FRotator(Lean, 0, 0)); Ropes(true); if (T < 7.5f) return;
		if (!bDn) { const int32 w = Winched; Snap(); Winched = w; return; } Trail.Reset(); for (int32 i = 0; i < 60; ++i) Trail.Add(FVector2D(F.Out(FVector(Aft, Berth(2).Y - 200 + i * (808 / 60.), 0)))); Ropes(false); City->FxDust(Car[1].P, 120); City->FxPlay(TEXT("Purchase_Clunk"), Car[0].P, .8f); S = Pick() ? Going : Home; Think = Still = 0; if (S == Home && City->Toast) City->Toast(TEXT("The 4:15 cannot get through to anything. Clear it a way.")); return;
	}
	if (S == Taking) { Take(Dt); if (S != Taking && S != Going && S != Home) return; Follow(Dt); return; }
	T += Dt; Lean = FMath::FInterpTo(Lean, 35.f, Dt, 2); const FVector2D Me(Car[0].P); if (FVector2D::Distance(Me, Was) > 60) { Was = Me; Still = 0; } else if ((Still += Dt) > 14) { if (City->Toast) City->Toast(TEXT("The 4:15 got stuck. It has been winched home, with apologies.")); Snap(); return; }
	if (S == Going)
	{
		if (!Way.IsValidIndex(Leg)) { S = Taking; T = 0; bTaken = false; Follow(Dt); return; } const bool bLast = Leg == Way.Num() - 1; const double D = FVector2D::Distance(Me, Way[Leg]); if (D < (bLast ? 110 : 90) || (!bLast && D < 190 && Clear(Me, Way[Leg + 1]))) { ++Leg; Follow(Dt); return; } Roll(Way[Leg], Dt, bLast ? FMath::Clamp(float(D) * 1.1f, 110.f, 430.f) : 430.f);
		if ((Think += Dt) > 4) { Think = 0; Map(); if (const int32 c = Cell(Me); c >= 0 && !Clear(Me, Way[Leg])) if (!Pick()) S = Home; }      // the city moved, or something fell over
	}
	else if (S == Home)
	{
		// To a spot off the port quarter first, then along behind the stern.
		const FVector2D Off(F.Out(FVector(Aft - 40, -2700, 0))); if (FVector2D::Distance(Me, Off) < 260) { S = Lining; Follow(Dt); return; } if ((Think -= Dt) <= 0) { Think = 2.5f; Map(); Flood(Me); if (!Path(Near(Off, 900))) { Way.Reset(); } }
		if (Way.IsValidIndex(Leg)) { if (const double D = FVector2D::Distance(Me, Way[Leg]); Leg < Way.Num() - 1 && (D < 90 || (D < 190 && Clear(Me, Way[Leg + 1])))) ++Leg; Roll(Leg == Way.Num() - 1 ? Off : Way[Leg], Dt, 430); } else V = 0;
	}
	else if (S == Lining)
	{
		const FVector L = F.In(Car[0].P); if (L.Y >= Berth(0).Y - 6) { S = Hoist; T = 0; for (int32 i = 0; i < 3; ++i) { Fr[i] = F.In(Car[i].P); FrYaw[i] = Norm(Car[i].Yaw - F.Yaw - 90); } City->FxPlay(TEXT("Purchase_Clunk"), Car[0].P, .8f); return; }
		if (L.X > -2560 || L.X < -3700 || L.Y < -3300) { S = Home; Think = 0; Follow(Dt); return; } Roll(FVector2D(F.Out(FVector(Aft, FMath::Max(L.Y + 330, -2300.), 0))), Dt, FMath::Clamp(float(Berth(0).Y - L.Y) * 1.2f + 60, 90.f, 330.f));
	}
	Follow(Dt);
}
bool FCityTrain::Hits(const FVector2D& P, float Z, float Grow) const { if (S == Rest) return false; for (int32 i = 0; i < 3; ++i) if (Z < Car[i].P.Z + (i ? 146 : 207) && Z > Car[i].P.Z - 175 && CityOverlap({P, FVector2D(Grow, Grow), Car[i].Yaw}, {FVector2D(Car[i].P), i ? FVector2D(140, 81) : FVector2D(158, 85), Car[i].Yaw})) return true; return false; }
FString FCityTrain::Says() const { static const TCHAR* const N[] = {TEXT("On the shelf"), TEXT("Going down"), TEXT("On its way out"), TEXT("Loading"), TEXT("On its way home"), TEXT("Backing in"), TEXT("Coming up")}; return FString::Printf(TEXT("%s, %d of %d aboard"), N[int(S)], Cargo.Num(), Most); }
