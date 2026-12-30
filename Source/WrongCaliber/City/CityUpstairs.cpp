#include "City/CityUpstairs.h"
#include "City/CityCrawler.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCFx.h"
using namespace wc;

static constexpr float LiftGap = 3.4f, LiftDown = 9, RideV = 120, Loop = 902.796f, Trough = 118; static constexpr int32 PerLift = 28;
static const float LegX[] = {-370, -370, 370, 370}, LegY[] = {-35, 63, -35, 63};

USceneComponent* FCityUpstairs::Pin(USceneComponent* P, const FVector& At, float Yaw) { auto* C = NewObject<USceneComponent>(City); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocationAndRotation(At, FRotator(0, Yaw, 0)); C->RegisterComponent(); City->AddInstanceComponent(C); return C; }

// ---------------------------------------------------------------- the delivery
bool FCityUpstairs::Room(FString* Why) const
{
	auto No = [&](const TCHAR* S) { if (Why) *Why = S; return false; }; if (Ship::Tier < 2) return No(TEXT("This ship has nowhere to hang it")); if (City->Tower.Busy()) return No(TEXT("One building site at a time")); if (City->Crane.Load >= 0 || City->Crane.Out()) return No(TEXT("Put away the crane first. Eight flights are coming in low.")); return true;
}
void FCityUpstairs::Begin()
{
	if (Any()) return; T = 0; Down = 0; City->bGo = City->bBack = false; City->Drive.V = 0; Clear();
	for (int32 k = 0; k < Sections; ++k)
	{
		auto* N = Pin(City->GetRootComponent(), FVector(0, 0, -9000)); Lifters.Add(N); WCA::AddMesh(City, N, TEXT("BW2_BigSkiff"), FTransform::Identity); WCA::AddMesh(City, N, TEXT("BW2_BigSkiff_Lens"), FTransform::Identity);
		for (float X : {-326.f, 326.f}) for (float Y : {-228.f, 228.f}) Fans.Add(WCA::AddMesh(City, N, TEXT("BW2_BigSkiff_Fan"), FTransform(FVector(X, Y, 171)))); auto* L = WCA::AddMesh(City, N, TEXT("UP_Gallery"), FTransform(FRotator(0, k < 4 ? 0 : 180, 0), FVector(0, 0, -Seat - 40))); L->ComponentTags.Add(TEXT("Load"));
	}
	if (City->Announce) City->Announce(TEXT("MIND YOUR HEAD"), TEXT("Eight flights. Whatever was standing where the legs go is back in your kit.")); City->Sound(TEXT("Purchase_Clunk"));
}
void FCityUpstairs::Clear()
{
	// Legs, lifts and ladders need their squares. Nothing is lost, it only goes back on the shelf.
	int32 n = 0; for (int32 i = City->Things.Num() - 1; i >= 0; --i) { const auto& X = City->Things[i]; const ECityThing K = X.Kind; if (K == ECityThing::Pad || K == ECityThing::Depot || K == ECityThing::House || K == ECityThing::Dock) continue; if (Blocks(City->Foot(X), kCityThings[int(K)].High) && !FCityCrane::Liftable(K)) { City->Pack(i); ++n; } }
	auto& Ln = City->Line; for (int32 i = 0; i < FCityLine::Cells; ++i) if (Ln.Is(i) && Blocks({FCityLine::Mid(i), FVector2D(47, 43), 0}, 60, nullptr, Ln.C[i].K == FLineCell::Edge)) { Ln.Take(i); if (Ln.Is(i)) Ln.Take(i); } if (n && City->Toast) City->Toast(FString::Printf(TEXT("%d things were in the way. They are in your kit  [B]"), n));
}
void FCityUpstairs::Build(int32 k)
{
	const float DZ = City->Body().DeckZ, s = Side(k), Yaw = k < 4 ? 0 : 180; auto* N = Pin(City->GetRootComponent(), FVector(On(k, 0, 0), DZ), Yaw); for (auto* M : {TEXT("UP_Gallery"), TEXT("UP_Gallery_Rail"), TEXT("UP_Trough")}) WCA::AddMesh(City, N, M, FTransform::Identity);
	auto Add = [&](double X, double Y, float Z, float Hx, float Hy, float Hz) { Hard.Add({FVector(On(k, X, Y), Z), FVector(Hx, Hy, Hz)}); };
	Add(0, 90, 390, 450, 5, 60); for (float x : {-1.f, 1.f}) { Add(x * 250, -90, 385, 200, 5, 65); Add(x * 55, -46, 385, 5, 44, 65); Add(x * 250, 0, 315, 200, 95, 15); } Add(0, -6, 385, 50, 4, 65); Add(0, 44.5, 315, 50, 50.5f, 15);
	if (const int32 q = k % 4; q == 0 || q == 3) { const float x = q ? End : -End; WCA::AddMesh(City, City->GetRootComponent(), TEXT("UP_Gallery_End"), FTransform(FRotator(0, q ? 0 : 180, 0), FVector(x, s * Mid, DZ))); Hard.Add({FVector(x, s * Mid, 390), FVector(5, 90, 60)}); }
	for (int32 h = 0; h < Hoists; ++h) if (HoistIn(h) == k) WCA::AddMesh(City, City->GetRootComponent(), TEXT("UP_Lift"), FTransform(FRotator(0, Yaw, 0), FVector(HoistAt(h), DZ)));
	City->HangGallery(k); ++Down; ++City->Version; ++City->Line.Version; City->Forget();
}
void FCityUpstairs::Land(int32 k)
{
	const FVector At = City->Frame().Out(FVector(On(k, 0, 0), City->Body().DeckZ + 20)); Build(k); for (float x : {-300.f, 300.f}) City->FxDust(At + FVector(x, 0, 0), 150); City->FxPlay(TEXT("Wall_Hit"), At, .8f);
}
void FCityUpstairs::Finish()
{
	if (!Any()) { Clear(); } while (Down < Sections) Build(Down); for (auto* L : Lifters) { TArray<USceneComponent*> All; L->GetChildrenComponents(true, All); for (auto* C : All) C->DestroyComponent(); L->DestroyComponent(); } Lifters.Reset(); Fans.Reset(); T = -1; bOn = true;
	// The street: lamps on the shop side of every plot, washing between them, and somewhere to sit.
	const float DZ = City->Body().DeckZ; auto* Root = City->GetRootComponent(); static const float Gap[] = {-1300, -800, -300, 200, 700};
	auto Add = [&](const TCHAR* M, const FVector2D& P, float Yaw, const FVector2D& Half, float High, float Z = 0) -> FDecor& { FDecor& D = Decor.AddDefaulted_GetRef(); D.B = {P, Half, Yaw, High}; D.Parts.Add(WCA::AddMesh(City, Root, M, FTransform(FRotator(0, Yaw, 0), FVector(P, DZ + Z)))); return D; };
	for (float s : {1.f, -1.f})
	{
		for (int32 i = 0; i < 5; ++i)
		{
			FDecor& D = Add(TEXT("UP_StreetLamp"), FVector2D(Gap[i], s * 787), -90 * s, FVector2D(22, 22), 380); auto* Lens = WCA::AddMesh(City, D.Parts[0], TEXT("UP_StreetLamp_Lens"), FTransform::Identity); D.Parts.Add(Lens);
			auto* L = NewObject<UPointLightComponent>(City); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(D.Parts[0]); L->SetRelativeLocation(FVector(76, 0, 296)); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(18); L->SetLightColor(FLinearColor(1, .74f, .42f)); L->SetAttenuationRadius(620); L->SetSourceRadius(12); L->SetCastShadows(false); L->SetSpecularScale(.4f); L->MaxDrawDistance = 5500; L->MaxDistanceFadeRange = 900; L->RegisterComponent(); City->AddInstanceComponent(L); D.Parts.Add(L);
		}
		for (int32 i = 0; i < 4; ++i) Add(TEXT("UP_Bunting"), FVector2D(Gap[i] + 250, s * 787), s > 0 ? 180 : 0, FVector2D(225, 8), 340, 340).bSoft = true;
		static const TCHAR* const Bits[2][5] = {{TEXT("UP_Bench"), TEXT("UP_Planter"), TEXT("UP_PostBox"), TEXT("UP_Planter"), TEXT("UP_Bench")}, {TEXT("UP_Planter"), TEXT("UP_Bench"), TEXT("UP_Planter"), TEXT("UP_Bench"), TEXT("UP_Planter")}};
		for (int32 i = 0; i < 5; ++i) { const TCHAR* M = Bits[s > 0 ? 0 : 1][i]; const bool bBox = i == 2 && s > 0, bSeat = FString(M).Contains(TEXT("Bench")); if (bBox) Letters = Decor.Num(); Add(M, FVector2D(Gap[i] + (bBox ? 65 : 0), s * (bBox ? 772 : 930)), bBox ? 180 : 90, bBox ? FVector2D(30, 30) : FVector2D(77, 29), bBox ? 129 : bSeat ? 90 : 44); }
	}
	Add(TEXT("UP_Sign"), FVector2D(1262, 850), 90, FVector2D(20, 19), 290); RowKey = -1; Row();
}
void FCityUpstairs::Advance(float Dt)
{
	if (T >= 0)
	{
		T += Dt; City->Heat = FMath::Max(City->Heat, 55.f); const float DZ = City->Body().DeckZ; for (int32 k = 0; k < Lifters.Num(); ++k)
		{
			// In over the side it is meant for, straight down, let go, away.
			const float t = T - LiftGap * k, In_ = FMath::Clamp(t / 5, 0.f, 1.f), Dn = FMath::SmoothStep(0.f, 1.f, FMath::Clamp((t - 5) / (LiftDown - 5), 0.f, 1.f)), Go = FMath::Clamp((t - LiftDown - .4f) / 6, 0.f, 1.f); const float s = Side(k); const FVector Set(On(k, 0, 0), DZ + Seat + 40), Hover = Set + FVector(0, 0, 620), Far = Hover + FVector((k & 1 ? 1 : -1) * 2500, s * 7500, 3000);
			const float a = FMath::InterpEaseOut(0.f, 1.f, In_, 2.5f); const FVector At = Go > 0 ? FMath::Lerp(Set, Far, Go * Go) + FVector(0, 0, 800 * FMath::Sin(Go * PI)) : FMath::Lerp(FMath::Lerp(Far, Hover, a), Set, Dn); const FVector Bob = FVector(FMath::Sin(T * 1.3f + k), FMath::Cos(T * 1.1f + k * 2), 0) * 6 * (1 - Dn);
			Lifters[k]->SetRelativeLocation(t <= 0 || Go >= 1 ? FVector(0, 0, -9000) : At + Bob); if (Down == k && t >= LiftDown) { TArray<USceneComponent*> All; Lifters[k]->GetChildrenComponents(false, All); for (auto* C : All) if (C->ComponentHasTag(TEXT("Load"))) C->SetVisibility(false); Land(k); }
		}
		for (int32 i = 0; i < Fans.Num(); ++i) Fans[i]->AddLocalRotation(FRotator(0, 1500 * Dt * (i & 1 ? 1 : -1), 0));
		if (T > LiftGap * (Sections - 1) + LiftDown + 7) { Finish(); City->Sound(TEXT("Unlock_Chime")); if (City->Announce) City->Announce(TEXT("UPSTAIRS"), TEXT("Room for thirty-two more. Eight ladders, and a street with a name. The train is hanging on the stern.")); }
	}
	if (Down) Dig(Dt); if (!bOn) return; Row();
	// Every shop on a plot pays its way. Without a post box they push it under the door.
	const double n = Shops() * .28 * Dt; if (Decor.IsValidIndex(Letters) && Decor[Letters].bShown) Rent = FMath::Min(RentMax, Rent + n); else { City->Money += n + Rent; Rent = 0; }
}

// ---------------------------------------------------------------- where you can stand, and what you cannot
int32 FCityUpstairs::SeatNear(const FVector2D& Q, double Far) const { int32 B = -1; for (int32 s = 0; s < Seats; ++s) if (Stood(s)) if (const double d = FVector2D::Distance(Q, SeatAt(s)); d < Far) { Far = d; B = s; } return B; }
int32 FCityUpstairs::GunOn(int32 s) const { for (int32 i = 0; i < City->Upper.Num(); ++i) if (City->Upper[i].Spot == s) return i; return -1; }
static int32 SectionAt(const FVector2D& Q) { return FMath::Clamp(FMath::FloorToInt32((Q.X + FCityUpstairs::End) / 900), 0, 3) + (Q.Y < 0 ? 4 : 0); }
bool FCityUpstairs::OnFloor(const FVector2D& Q) const { const double y = FMath::Abs(Q.Y); if (!Down || FMath::Abs(Q.X) > End || y < In || y > Out) return false; const int32 k = SectionAt(Q); return k < Down && !(FMath::Abs(Q.X - On(k, 0, 0).X) < 50 && y < Mid - 6); }
bool FCityUpstairs::Up(const FVector& L) const { return Down && L.Z > City->Body().DeckZ + Walk - 30 && FMath::Abs(L.X) < End + 10 && FMath::Abs(L.Y) > In - 10 && FMath::Abs(L.Y) < Out + 10 && SectionAt(FVector2D(L)) < Down; }
bool FCityUpstairs::Stops(const FVector2D& A, const FVector2D& B, float Z) const
{
	if (!Down || Z < 120 || FMath::Abs(B.Y) < In - 60) return false; auto Is = [](const FVector2D& D, const FCityTower::FSolid& S) { return FMath::Abs(D.X - S.C.X) < S.H.X + 24 && FMath::Abs(D.Y - S.C.Y) < S.H.Y + 24; };
	auto Hit = [&](const FCityTower::FSolid& S) { return Z + 8 < S.C.Z + S.H.Z && Z + 172 > S.C.Z - S.H.Z && Is(B, S) && !Is(A, S); }; for (auto& S : Hard) if (Hit(S)) return true;
	for (auto& G : City->Upper) if (Hit({FVector(G.P, Seat + GunHigh / 2), FVector(GunHalf, GunHalf, GunHigh / 2)})) return true; return false;
}
bool FCityUpstairs::Post(const FVector2D& Q, float Z) const
{
	for (auto& D : Decor) if (D.bShown && !D.bSoft && Z < D.B.High - 8 && CityOverlap({Q, FVector2D(22, 22), D.B.Yaw}, D.B)) return true; if (!Down || FMath::Abs(Q.Y) < 1220) return false;
	for (int32 k = 0; k < Down; ++k) if (Z < 296) for (int32 i = 0; i < 4; ++i) { const FVector2D D = (Q - On(k, LegX[i], LegY[i])).GetAbs(); if (D.X < 39 && D.Y < 37) return true; }
	for (int32 h = 0; h < Hoists; ++h) if (HoistIn(h) < Down && Z < 460) { const FVector2D D = (Q - HoistAt(h)).GetAbs(); if (D.X < 68 && D.Y < 72) return true; } return false;
}
bool FCityUpstairs::Blocks(const FCityBlock& B, float High, FString* Why, bool bEdge) const
{
	auto Yes = [&](const TCHAR* S) { if (Why) *Why = S; return true; }; if (FMath::Abs(B.C.Y) < 600) return false; for (int32 k = 0; k < Sections; ++k) { if (CityOverlap(B, {FootAt(k), FVector2D(40, 36), 0})) return Yes(TEXT("Keep the way to the ladder clear")); for (int32 i = 0; i < 4; ++i) if (CityOverlap(B, {On(k, LegX[i], LegY[i]), FVector2D(15, 13.5), 0})) return Yes(TEXT("The gallery stands on this spot")); }
	if (!bEdge) for (int32 h = 0; h < Hoists; ++h) if (CityOverlap(B, {HoistAt(h), FVector2D(46, 50), 0})) return Yes(TEXT("A bucket lift stands here")); if (High > 295) for (float s : {-1.f, 1.f}) if (CityOverlap(B, {FVector2D(0, s * Mid), FVector2D(End, 95), 0})) return Yes(TEXT("Too tall to stand under the gallery")); return false;
}

// ---------------------------------------------------------------- rounds on their way up
bool FCityUpstairs::Bare(int32 i) const { for (int32 h = 0; h < Hoists; ++h) if (HoistIn(h) < Down && FCityLine::At(HoistAt(h)) == i) return true; return false; }
bool FCityUpstairs::Runs(int32 h) const { if (HoistIn(h) >= Down) return false; const int32 i = FCityLine::At(HoistAt(h)); return City->Line.Is(i) && City->Line.C[i].K == FLineCell::Edge; }
int32 FCityUpstairs::HoistOf(int32 s) const { int32 B = -1; double Bd = 1e9; const FVector2D P = SeatAt(s); for (int32 h = 0; h < Hoists; ++h) if ((h < 2) == (s < 16) && Runs(h)) if (const double d = FMath::Abs(HoistAt(h).X - P.X); d < Bd) { Bd = d; B = h; } return B; }
int32 FCityUpstairs::Wants(Round R, int32 V) const { int32 n = 0; for (auto& G : City->Upper) n += G.R == R && (V ? G.Pref == V : !G.bOnly) && HoistOf(G.Spot) >= 0; return n; }
FVector FCityUpstairs::Along(int32 h, int32 s, double S, bool* bEnd) const
{
	// Up in a bucket, down the chute, along the trough. A trough does not climb over a gap, but the sections meet.
	const int32 k = HoistIn(h); const float DZ = City->Body().DeckZ; auto At = [&](double X, double Y, double Z) { return FVector(On(k, X, Y), DZ + Z); }; const FVector P[] = {At(224, -200, 50), At(224, -200, 440), At(171, -Trough, 384), At(171, -Trough, 354), FVector(SeatAt(s).X, Side(k) * (Mid - Trough), DZ + 354)};
	for (int32 i = 1; i < 5; ++i) { const double n = FVector::Dist(P[i], P[i - 1]); if (S < n) return P[i - 1] + (P[i] - P[i - 1]) * (S / n); S -= n; } if (bEnd) *bEnd = true; return P[4];
}
void FCityUpstairs::Dig(float Dt)
{
	for (int32 h = 0; h < Hoists; ++h)
	{
		// Whoever is hungriest gets the next bucket.
		if ((Cool[h] -= Dt) > 0 || !Runs(h)) continue; Cool[h] = .3f; const int32 Cell = FCityLine::At(HoistAt(h)); TArray<TPair<double, int32>> Q; for (int32 i = 0; i < City->Upper.Num(); ++i) { auto& G = City->Upper[i]; if (HoistOf(G.Spot) != h) continue; double Due = G.N, Fine = G.Fine; for (auto& R : Rides) if (R.Seat == G.Spot) (R.V ? Fine : Due) += R.N; if (G.Pref && Fine < AWCCity::FineMax(G) * .7 && City->Line.OnEdge(G.R, G.Pref) > 0) Q.Add({Fine / AWCCity::FineMax(G) - 1, i}); if (G.bOnly) continue; const double Mg = kTurretDefs[int(G.R)].magazine; if (Due < Mg * 2) Q.Add({(Due + G.Mag) / Mg, i}); }
		Q.Sort([](const TPair<double, int32>& A, const TPair<double, int32>& B) { return A.Key < B.Key; }); for (auto& q : Q) { auto& G = City->Upper[q.Value]; const int32 V = q.Key < 0 ? G.Pref : 0; if (const float n = City->Line.Tap(Cell, G.R, V); n > 0) { FRide R; R.V = V; R.R = G.R; R.N = n; R.Hoist = h; R.Seat = G.Spot; R.Seed = ++Count; Rides.Add(R); if (!V) { City->Sorted += n; City->Xp += n * kRoundDefs[int(G.R)].xp * .1; } Lifted += n; Cool[h] = .45f; break; } }
	}
	for (int32 i = Rides.Num() - 1; i >= 0; --i)
	{
		FRide& R = Rides[i]; R.S += RideV * Dt; bool bEnd = false; const FVector P = Along(R.Hoist, R.Seat, R.S, &bEnd); if (!bEnd) continue; const int32 g = GunOn(R.Seat);
		if (g >= 0 && City->Upper[g].R == R.R && (R.V ? City->Upper[g].Pref == R.V : !City->Upper[g].bOnly)) { (R.V ? City->Upper[g].Fine : City->Upper[g].N) += R.N; City->Toss(R.R, P, FVector(City->Upper[g].P, City->Body().DeckZ + Seat + 70), .35f, 30); } else City->PutBack(R.R, R.N, R.V); Rides.RemoveAt(i);
	}
	// The buckets turn while there is something to fetch.
	if (HoistIn(0) >= Down) return; const int32 Want = PerLift * Hoists; const bool bNew = !Buckets; if (bNew) { Buckets = WCA::AddInstanced(City, City->GetRootComponent(), WCA::Mesh(TEXT("BW2_Lift_Bucket"))); TArray<FTransform> X; X.Init(FTransform(FVector(0, 0, -9000)), Want); Buckets->AddInstances(X, false, false, false); }
	static int32 Seen = 0; if (!Rides.Num() && !bNew && Seen == Down) return; Seen = Down; Run = FMath::Fmod(Run + (Rides.Num() ? RideV * Dt : 0), double(Loop)); TArray<FTransform> X; X.Reserve(Want); constexpr float Up_ = 376, Arc = 75.398f; const float DZ = City->Body().DeckZ;
	for (int32 h = 0; h < Hoists; ++h) for (int32 k = 0; k < PerLift; ++k)
	{
		if (HoistIn(h) >= Down) { X.Add(FTransform(FVector(0, 0, -9000))); continue; } const float s = float(FMath::Fmod(Run + k * double(Loop) / PerLift, double(Loop))); float x, z, a; if (s < Up_) { x = 24; z = 44 + s; a = 0; } else if (s < Up_ + Arc) { a = (s - Up_) / 24; x = 24 * FMath::Cos(a); z = 420 + 24 * FMath::Sin(a); } else if (s < 2 * Up_ + Arc) { a = PI; x = -24; z = 420 - (s - Up_ - Arc); } else { a = PI + (s - 2 * Up_ - Arc) / 24; x = 24 * FMath::Cos(a); z = 44 + 24 * FMath::Sin(a); }
		X.Add(FTransform(FRotator(FMath::RadiansToDegrees(a), 0, 0), FVector(x, 0, z)) * FTransform(FRotator(0, h < 2 ? 0 : 180, 0), FVector(HoistAt(h), DZ)));
	}
	Buckets->BatchUpdateInstancesTransforms(0, X, false, true, false);
}
void FCityUpstairs::Draw(FWCInstPool* Pools, const FTransform& W)
{
	static const float Sz[] = {1.7f, 1.9f, 1.55f, 1.5f, 1.05f, 1.2f, 1.2f, 1.6f}; for (auto& R : Rides)
	{
		const bool bFlat = R.S > 520; for (int32 k = 0; k < 5; ++k) { const uint32 h = (R.Seed * 7 + k) * 2654435761u; const float a = float(h >> 8 & 255) / 255 - .5f, b = float(h >> 16 & 255) / 255 - .5f; const double S = R.S - (bFlat ? (k - 2) * 11 : 0); const FVector P = Along(R.Hoist, R.Seat, S) + (bFlat ? FVector(0, a * 13, 1.5f) : FVector(a * 14, b * 20, 4 + k * 2)); Pools[int(R.R)].Add(R.Slot[k], FTransform(FRotator(b * 14, 90 + a * 80, 0), P, FVector(Sz[int(R.R)])) * W); }
	}
}

// ---------------------------------------------------------------- Breakwater Row
int32 FCityUpstairs::Shops() const { int32 n = 0; for (auto& X : City->Things) n += X.Kind >= ECityThing::Kiosk && X.Kind <= ECityThing::Pawn && City->Bolted(X.P); return n; }
bool FCityUpstairs::Reads(const FVector& E, const FVector& D) const { return Decor.IsValidIndex(Letters) && FVector::DotProduct((FVector(Decor[Letters].B.C, City->Body().DeckZ + 90) - E).GetSafeNormal(), D.GetSafeNormal()) > .86; }      // the box is small and the shops beside it are not
bool FCityUpstairs::AtLetters(const FVector2D& Q) const { return Decor.IsValidIndex(Letters) && Decor[Letters].bShown && FVector2D::Distance(Q, Decor[Letters].B.C) < 120; }
void FCityUpstairs::Row()
{
	// Street furniture gives way to anything useful, and comes back when that leaves.
	const int32 Key = City->Version * 1000 + City->Line.Version; if (Key == RowKey) return; RowKey = Key; auto Free = [&](const FCityBlock& B) { for (auto& X : City->Things) if (!X.Is(ECityThing::Pad) && CityOverlap(B, City->Foot(X))) return false; for (auto& X : City->Fixed) if (CityOverlap(B, X)) return false; const FVector2D R(B.Half.Size(), B.Half.Size()); for (double y = B.C.Y - R.Y; y < B.C.Y + R.Y + 99; y += 100) for (double x = B.C.X - R.X; x < B.C.X + R.X + 99; x += 100) if (const int32 i = FCityLine::At(FVector2D(x, y)); City->Line.Is(i) && CityOverlap(B, {FCityLine::Mid(i), FVector2D(47, 47), 0})) return false; return true; };
	for (auto& D : Decor) if (!D.bSoft) D.bShown = Free(D.B); for (auto& D : Decor) if (D.bSoft) { int32 n = 0; for (auto& L : Decor) n += !L.bSoft && L.bShown && L.B.High == 380 && L.B.C.Y == D.B.C.Y && FMath::Abs(FMath::Abs(L.B.C.X - D.B.C.X) - 250) < 1; D.bShown = n == 2; for (auto& X : City->Things) if (D.bShown && kCityThings[int(X.Kind)].High > 245 && CityOverlap(D.B, City->Foot(X))) D.bShown = false; }
	for (auto& D : Decor) for (auto* C : D.Parts) C->SetVisibility(D.bShown);
}
