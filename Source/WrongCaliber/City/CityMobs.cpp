#include "City/CityMobs.h"
#include "City/CityPlaces.h"
#include "City/CityCrawler.h"
#include "Game/WCAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

namespace { constexpr float FallSec = 1.85f, Stays = 6, LodSwap = 2600, FaceSwap = 750, FarCull = 40000; const FTransform GHid(FQuat::Identity, FVector(0, 0, -5000), FVector::ZeroVector); }
// The last shift. Ring: 0 anywhere, 1 industry, 2 military, 3 the glow. Works: the one place where there are mostly these.
namespace { struct FWho { const TCHAR* Name; int32 Ring; float Pace; EPlace Works; }; const FWho GWho[AWCMobs::Looks] = {{TEXT("Rail"), 1, 95, EPlace::RailYard}, {TEXT("Docker"), 1, 70, EPlace::Port}, {TEXT("Postman"), 0, 150, EPlace::Street}, {TEXT("Baker"), 0, 95, EPlace::Street}, {TEXT("Gown"), 0, 70, EPlace::Street}, {TEXT("Shop"), 1, 150, EPlace::Mall}, {TEXT("Guard"), 1, 95, EPlace::Mall}, {TEXT("Ground"), 2, 150, EPlace::Airfield}, {TEXT("Clerk"), 2, 70, EPlace::Depot}, {TEXT("Soldier"), 2, 150, EPlace::Depot}, {TEXT("Hazmat"), 3, 95, EPlace::Source}, {TEXT("Bloom"), 3, 70, EPlace::Source}}; }
static float Heading(const FVector2D& D) { return float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); }

AWCMobs::AWCMobs() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
void AWCMobs::BeginPlay()
{
	Super::BeginPlay(); Rng.Initialize(5021); M.SetNum(Max); for (int32 i = Max - 1; i >= 0; --i) Idle.Add(i); for (int32 r = 0; r < Kits_ + Looks; ++r) for (int32 i = Room(Variants + r) - 1; i >= 0; --i) Rail[r].Add(i);
	for (int32 v = 0; v < Sorts; ++v)
	{
		const bool bNew = v >= Variants + Kits_; Xf[v].Init(GHid, Room(v)); Last[v] = Xf[v]; Custom[v].SetNumZeroed(Room(v) * 4); bWas[v] = true;
		for (int32 L = bNew ? 0 : 1; L <= 2; ++L)
		{
			auto* Me = WCA::Mesh(bNew ? FString::Printf(TEXT("Z2_%s_LOD%d"), GWho[v - Variants - Kits_].Name, L) : FString::Printf(TEXT("Crowd_%c_LOD%d"), TCHAR('A' + v), L)); if (!Me) Me = WCA::Mesh(FString::Printf(TEXT("Crowd_A_LOD%d"), L)); auto* C = WCA::AddInstanced(this, RootComponent, Me, false, true); C->SetNumCustomDataFloats(4); C->bDisableCollision = true;
			if (L == 0) C->SetCullDistances(FaceSwap, FaceSwap); else if (L == 1) { if (bNew) C->InstanceMinDrawDistance = int32(FaceSwap); C->SetCullDistances(LodSwap, LodSwap); } else { C->InstanceMinDrawDistance = int32(LodSwap); C->SetCullDistances(FarCull, FarCull); } C->AddInstances(Xf[v], false, true, false); (L == 0 ? Face : L == 1 ? Near : Away).Add(C);
		} if (!bNew) Face.Add(nullptr);
	}
}
void AWCMobs::Setup(AWCCity* InCity, AWCField* InField)
{
	City = InCity; Field = InField; Solid.Init(0, GX * GY); Shut.Init(0, GX * GY); Far.Init(65535, GX * GY); Aim(true); Map();
}
bool AWCMobs::Out() const { return PlayerWhere == 1 && FVector2D::Distance(FVector2D(PlayerAt), City->Frame().P) > 13000; }
FVector2D AWCMobs::Focus() const { return Out() ? FVector2D(PlayerAt) : City->Frame().P; }
void AWCMobs::Aim(bool bNow)
{
	// A square of 360 metres that goes where the trouble is.
	const FVector2D C = Focus(), Now0 = O + FVector2D(GX, GY) * Cell / 2; if (!bNow && FMath::Abs(C.X - Now0.X) < 4000 && FMath::Abs(C.Y - Now0.Y) < 4000) return;
	O = FVector2D(FMath::RoundToDouble((C.X - AWCField::X0) / Cell - GX / 2) * Cell + AWCField::X0, FMath::RoundToDouble((C.Y - AWCField::Y0) / Cell - GY / 2) * Cell + AWCField::Y0); Walls();
}
void AWCMobs::Walls()
{
	Solid.Init(0, GX * GY); Lift.Init(0, GX * GY); if (CityPlaces::At(O + FVector2D(GX, GY) * Cell / 2, GX * Cell * .75)) for (int32 y = 0; y < GY; ++y) for (int32 x = 0; x < GX; ++x) { const FVector2D P = CellMid(x, y); if (!CityPlaces::At(P, 1000)) continue; bool b = false; const int32 c = y * GX + x; Lift[c] = CityPlaces::Raise(P, 0, b); Solid[c] = b; }
	for (auto& B : City->Walls())
	{
		if (B.High <= 0 || B.bHollow) continue; const double R = B.Half.Size() + 100; const int32 x0 = FMath::Max(0, FMath::FloorToInt32((B.C.X - R - O.X) / Cell)), x1 = FMath::Min(GX - 1, FMath::FloorToInt32((B.C.X + R - O.X) / Cell)), y0 = FMath::Max(0, FMath::FloorToInt32((B.C.Y - R - O.Y) / Cell)), y1 = FMath::Min(GY - 1, FMath::FloorToInt32((B.C.Y + R - O.Y) / Cell));
		for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) if (!Solid[y * GX + x] && CityOverlap({CellMid(x, y), FVector2D(70, 70), 0}, B)) Solid[y * GX + x] = 1;
	}
}
float AWCMobs::Gnd(const FVector2D& P, double Z) const { return FMath::Max(Field->DriveAt(P.X, P.Y), CityPlaces::Floor(FVector(P, Z), 125)); }
void AWCMobs::Wake(const FVector2D& P, float R) { for (FMob& m : M) if (m.S == Walk && m.bSleep && FVector2D::DistSquared(FVector2D(m.P), P) < R * R) { m.bSleep = false; m.Since = float(Now) + m.Phase * 2; } }
void AWCMobs::Rewall(const FVector2D&) { if (Solid.Num()) Walls(); }
void AWCMobs::Vanish(int32 i) { FMob& m = M[i]; m.S = Free; Undress(m); m.P = FVector(0, 0, -5000); Idle.Add(i); --NumAlive; }

void AWCMobs::Map()
{
	// Everybody shares one map of the way to the city. Deep ammunition and buildings are not on it.
	TRACE_CPUPROFILER_EVENT_SCOPE(WCMobs_Map);
	static TArray<int32> Q; Q.Reset(); const FCityFrame& F = City->Frame(); Aim(false); const int32 fx = AWCField::IX(O.X + 1), fy = AWCField::IY(O.Y + 1); if (Out()) if (const int32 c = CellAt(FVector2D(PlayerAt)); c >= 0) Q.Add(c);
	for (int32 y = 0; y < GY; ++y) for (int32 x = 0; x < GX; ++x)
	{
		const int32 c = y * GX + x, a = fx + x * 2, b = fy + y * 2; Far[c] = 65535; Shut[c] = Solid[c] || (Field->Raw(a, b) + Field->Raw(a + 1, b) + Field->Raw(a, b + 1) + Field->Raw(a + 1, b + 1)) / 4 > FMath::Max(AWCField::Tall, Lift[c]);
		const FVector L = F.In(FVector(CellMid(x, y), 0)); if (FMath::Abs(L.X) < 1450 && FMath::Abs(L.Y) < FMath::Max(1050.f, Ship::HalfW + 50)) { Shut[c] = 0; Far[c] = 0; Q.Add(c); }
	}
	for (int32 c : Q) { Far[c] = 0; Shut[c] = 0; }
	for (int32 h = 0; h < Q.Num(); ++h)
	{
		const int32 c = Q[h], x = c % GX, y = c / GX; for (int32 k = 0; k < 8; ++k)
		{
			static const int32 X[] = {1, -1, 0, 0, 1, 1, -1, -1}, Y[] = {0, 0, 1, -1, 1, -1, 1, -1}; const int32 a = x + X[k], b = y + Y[k]; if (a < 0 || b < 0 || a >= GX || b >= GY) continue; const int32 n = b * GX + a;
			if (Far[n] != 65535 || Shut[n] || FMath::Abs(Lift[n] - Lift[c]) > 140 || (k > 3 && (Shut[y * GX + a] || Shut[b * GX + x]))) continue; Far[n] = Far[c] + 1; Q.Add(n);
		}
	}
}

void AWCMobs::DeckMap()
{
	// Half-metre squares. Armour can be gone through, slowly, so it only counts as a very long way round.
	bDeckOld = false; DeckFar.Init(1e9f, DX * DY); DeckWall.Init(-1, DX * DY); TArray<uint8> Bad; Bad.Init(0, DX * DY); struct FN { float D; int32 C; bool operator<(const FN& O) const { return D < O.D; } }; TArray<FN> Q;
	for (int32 c = 0; c < DX * DY; ++c)
	{
		const FCityBlock Me{FVector2D((c % DX + .5) * 50 - 2400, (c / DX + .5) * 50 - 1600), FVector2D(22, 22), 0}; if (FMath::Abs(Me.C.X) > Ship::HalfL || FMath::Abs(Me.C.Y) > Ship::HalfW) { Bad[c] = 1; continue; }
		for (int32 i = 0; i < City->Things.Num(); ++i) { const FCityThing& T = City->Things[i]; if (T.Is(ECityThing::Pad)) continue; const bool b = CityOverlap(Me, City->Foot(T, 4)); if (T.Is(ECityThing::House)) { if (!b && CityOverlap(Me, City->Foot(T, 55))) { DeckFar[c] = 0; Q.HeapPush({0, c}); } if (b) Bad[c] = 1; } else if (b) { if (T.Is(ECityThing::Panel)) DeckWall[c] = int16(i); else Bad[c] = 1; } }
		if (const int32 i = FCityLine::At(Me.C); City->Line.Is(i) && City->Line.C[i].bPicker) { Bad[c] = 1; if (DeckFar[c] == 0) DeckFar[c] = 1e9f; }
		if (City->Attic.Any() && City->Attic.Post(Me.C, 20)) { Bad[c] = 1; if (DeckFar[c] == 0) DeckFar[c] = 1e9f; }
		for (auto& X : City->Fixed) if (CityOverlap(Me, X)) { Bad[c] = 1; if (DeckFar[c] == 0) DeckFar[c] = 1e9f; }
	}
	while (Q.Num())
	{
		FN n; Q.HeapPop(n, EAllowShrinking::No); if (n.D > DeckFar[n.C]) continue; const int32 x = n.C % DX, y = n.C / DX;
		for (int32 k = 0; k < 8; ++k) { static const int32 X[] = {1, -1, 0, 0, 1, 1, -1, -1}, Y[] = {0, 0, 1, -1, 1, -1, 1, -1}; const int32 a = x + X[k], b = y + Y[k]; if (a < 0 || b < 0 || a >= DX || b >= DY) continue; const int32 c = b * DX + a; if (Bad[c] || (k > 3 && (Bad[y * DX + a] || Bad[b * DX + x]))) continue; const float D = n.D + (k > 3 ? 1.41f : 1.f) + (DeckWall[c] >= 0 ? 18 : 0); if (D < DeckFar[c]) { DeckFar[c] = D; Q.HeapPush({D, c}); } }
	}
}

bool AWCMobs::Spawn(const FVector2D& P, bool bRise, bool bSleep)
{
	if (Idle.IsEmpty()) return false; FMob& m = M[Idle.Pop(EAllowShrinking::No)]; m = FMob(); m.S = Walk; m.P = FVector(P, Gnd(P, 40)); const bool bRun = Rng.FRand() < .22f; m.Speed = bRun ? Rng.FRandRange(235.f, 285.f) : Rng.FRandRange(110.f, 170.f);
	m.HP = 88 * Tough * Rng.FRandRange(.85f, 1.2f) * (bRun ? .7f : 1); m.Phase = Rng.FRand(); m.Scale = Rng.FRandRange(.93f, 1.08f); m.Yaw = Rng.FRandRange(-180.f, 180.f); Rng.FRand(); m.bSide = Rng.FRand() < .5f; m.bSleep = bSleep; m.Rise = bRise ? 1.7f : 0; m.Since = float(Now); ++NumAlive; if (Kits > 0 && !bSleep) if (const float u = Rng.FRand(); u < Kits) Wear(int32(&m - M.GetData()), u < Kits * .7f ? 1 : 2); if (m.Rack < 0) Hire(m, bRun); return true;
}
void AWCMobs::Hire(FMob& m, bool bRun)
{
	// What they were wearing depends on where they were when it happened. In a place with a trade, mostly that trade.
	const FVector2D P(m.P); const double D = FVector2D::Distance(P, CityLand::Source()); int32 W = D > 600000 ? 0 : D > 400000 ? 1 : D > 200000 ? 2 : 3; uint32 Trade = 0; if (const auto* T = CityPlaces::At(P, 6000)) for (int32 k = 0; k < Looks; ++k) if (GWho[k].Works == T->Kind) Trade |= 1u << k;
	if (Rng.FRand() < .12f) return; if (W > 0 && Rng.FRand() < .3f) W = 0; TArray<int32, TInlineAllocator<Looks>> L; const bool bTrade = Trade && Rng.FRand() < .7f; for (int32 Pass = 0; Pass < 3 && !L.Num(); ++Pass) for (int32 k = 0; k < Looks; ++k) if (Rail[Kits_ + k].Num() && (Pass == 0 ? bTrade && (Trade >> k & 1) : GWho[k].Ring == W) && (Pass == 2 || !bRun || GWho[k].Pace > 120)) L.Add(k);
	if (!L.Num()) return; const int32 k = L[Rng.RandRange(0, L.Num() - 1)]; m.Rack = int8(Kits_ + k); m.Slot = int16(Rail[m.Rack].Pop(EAllowShrinking::No)); m.Stride = GWho[k].Pace; if (m.Stride < 80) m.Speed = FMath::Min(m.Speed, 128.f); else if (m.Stride < 120) m.Speed = FMath::Min(m.Speed, 190.f);
}
bool AWCMobs::Herd(const FVector2D& P, const FVector2D& Way, float Speed)
{
	const int32 i = Idle.Num() ? Idle.Last() : -1; if (i < 0 || !Spawn(P, false, true)) return false; FMob& m = M[i]; m.Drift = CityTurn(Way, Rng.FRandRange(-6.f, 6.f)); m.Speed = FMath::Min(Speed, m.Stride < 80 ? 128.f : 170.f) * Rng.FRandRange(.9f, 1.1f); m.Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(m.Drift.Y, m.Drift.X))); return true;
}
void AWCMobs::Pose(int32 k, const FVector2D& P) { const int32 i = Idle.Num() ? Idle.Last() : -1; if (i < 0 || !Spawn(P, false, true)) return; FMob& m = M[i]; Undress(m); m.Kit = 0; if (!Rail[Kits_ + k].Num()) return; m.Rack = int8(Kits_ + k); m.Slot = int16(Rail[m.Rack].Pop(EAllowShrinking::No)); m.Stride = GWho[k].Pace; m.Yaw = 180; }
bool AWCMobs::Wear(int32 i, int32 k)
{
	// Some of them were on duty. Some of them were at lunch.
	FMob& m = M[i]; Undress(m); m.Kit = 0; if (!Rail[k - 1].Num()) return false; m.Kit = uint8(k); m.Rack = int8(k - 1); m.Slot = int16(Rail[k - 1].Pop(EAllowShrinking::No)); if (k == 1) { m.Plate = 150 * Tough; m.Speed = FMath::Min(m.Speed, 165.f); } else { m.HP *= 3.4f; m.Speed = 85; m.Scale *= 1.04f; } return true;
}
bool AWCMobs::SpawnFar(const FVector& Eye, const FVector& Look)
{
	// They come up out of the ammunition, a long way off, and by preference behind you.
	for (int32 k = 0; k < 14; ++k)
	{
		const float V = Out() ? 0.f : City->Drive.V, a = City->Frame().Yaw * (V > 60 && k < 9 ? 1 : 0) + (V > 60 && k < 9 && Rng.FRand() < .75f ? Rng.FRandRange(-62.f, 62.f) : Rng.FRandRange(0.f, 360.f)), d = Rng.FRandRange(4200.f, 8800.f); const FVector2D P = Focus() + CityTurn(FVector2D(d, 0), a); const int32 c = CellAt(P); if (c < 0 || Shut[c] || Far[c] < 13 || Far[c] > 90) continue;
		const FVector To = FVector(P, 100) - Eye; if (k < 9 && V < 60 && (To.GetSafeNormal() | Look) > .55 && To.Size() < 8000) continue; return Spawn(P, true);
	}
	return false;
}
bool AWCMobs::SpawnBy(const FVector2D& C)
{
	for (int32 k = 0; k < 10; ++k) { const FVector2D P = C + CityTurn(FVector2D(Rng.FRandRange(4200.f, 6500.f), 0), Rng.FRandRange(0.f, 360.f)); if (Field->HeightAt(P.X, P.Y) > AWCField::Tall) continue; bool bIn = false; for (auto& B : City->Walls()) if (B.High > 0 && CityOverlap({P, FVector2D(60, 60), 0}, B)) { bIn = true; break; } if (!bIn) return Spawn(P, true); }
	return false;
}
void AWCMobs::Splice()
{
	const FCityFrame& F = City->Frame(); for (FMob& m : M)
	{
		if (m.S < Walk || m.S > HitPlayer) continue; if (m.S == Climb || m.S == Deck || m.S == HitWall || m.S == HitHouse || (m.S == HitPlayer && m.L.Z > 100)) { m.L = FVector(Ship::Moved(FVector2D(m.L)), m.L.Z); m.P = F.Out(m.L); if (m.S != Climb) m.S = Deck; m.Prey = -1; continue; }
		// The ones on the ground beside it are pushed along by a good deal of new steel.
		m.Go = FVector::ZeroVector; FVector2D L(F.In(m.P)); if (FMath::Abs(L.X) < Ship::HalfL + 60 && FMath::Abs(L.Y) < Ship::HalfW + 60) { L.Y = (L.Y > 0 ? 1 : -1) * (Ship::HalfW + 70 + m.Phase * 120); m.P = F.Out(FVector(L, m.P.Z)); }
	}
	bDeckOld = true;
}
void AWCMobs::Clear() { Idle.Reset(); for (int32 i = Max - 1; i >= 0; --i) { M[i] = FMob(); Idle.Add(i); } NumAlive = 0; for (int32 r = 0; r < Kits_ + Looks; ++r) { Rail[r].Reset(); for (int32 i = Room(Variants + r) - 1; i >= 0; --i) Rail[r].Add(i); } }
void AWCMobs::Fall(int32 i, bool bPay) { FMob& m = M[i]; m.S = Dying; m.Since = float(Now); --NumAlive; if (bPay && OnKill) OnKill(m.P); }
bool AWCMobs::Damage(int32 i, float Dmg, const FVector& From) { if (!Live(i)) return false; FMob& m = M[i]; m.bSleep = false; if (m.Plate > 0) { if (m.Open > 0 && m.TagT > Now) --m.Open; else { m.Plate -= Dmg; Dmg *= .35f; } } m.HP -= Dmg; if (m.HP > 0) return false; Fall(i, true); return true; }
bool AWCMobs::Punch(int32 i, float Dmg, const FVector& From) { if (Live(i)) M[i].Plate = 0; return Damage(i, Dmg, From); }
void AWCMobs::Slow(int32 i, float Sec, float To) { if (!Live(i)) return; M[i].SlowT = float(Now) + Sec; M[i].SlowTo = To; }
void AWCMobs::Tag(int32 i, float Sec, int32 Open) { if (!Live(i)) return; M[i].TagT = float(Now) + Sec; M[i].Open = int8(Open); }
void AWCMobs::LetGo(int32 i)
{
	if (!Live(i) || M[i].S != Climb) return; FMob& m = M[i]; const FVector2D W = City->Frame().P + CityTurn(FVector2D(m.L.X, m.L.Y + (m.L.Y > 0 ? 55 : -55)), City->Frame().Yaw); m.S = Walk; m.L = m.Go = FVector::ZeroVector; m.Prey = -1; m.P = FVector(W, Field->DriveAt(W.X, W.Y)); m.Since = float(Now) + 1.3f;
}
void AWCMobs::Shove(int32 i, const FVector2D& Way, float Far_)
{
	if (!Live(i)) return; FMob& m = M[i]; if (m.S == Climb) { LetGo(i); return; } if (m.S != Walk) { Slow(i, 1, .2f); return; } const FVector2D Q = FVector2D(m.P) + Way.GetSafeNormal() * Far_; if (const int32 c = CellAt(Q); c >= 0 && !Shut[c]) m.P = FVector(Q, Field->DriveAt(Q.X, Q.Y)); m.Since = FMath::Max(m.Since, float(Now) + .5f);
}
void AWCMobs::PutBack(int32 i, const FVector2D& P) { if (!OnFoot(i)) return; const int32 c = CellAt(P); if (c < 0 || Shut[c]) return; M[i].P = FVector(P, Field->DriveAt(P.X, P.Y)); M[i].Go = FVector::ZeroVector; M[i].Since = float(Now) + .8f; }
void AWCMobs::Lure(const FVector& P, float Sec, int32 Most) { LureAt = P; TArray<int32> No; for (int32 n = 0; n < 40 && No.Num() < 40; ++n) { const int32 i = Nearest(P, 900, No); if (i < 0) break; No.Add(i); } int32 k = 0; for (auto& m : M) m.LureT = 0; for (int32 i : No) if (M[i].S == Walk && k < Most) { ++k; M[i].LureT = float(Now) + Sec; } }
void AWCMobs::Evict(float R)
{
	const FCityFrame& F = City->Frame(); for (int32 i = 0; i < Max; ++i)
	{
		if (!Live(i)) continue; FMob& m = M[i]; const FVector L = F.In(m.P); const bool bOn = m.S == Climb || m.S == Deck || m.S == HitWall || m.S == HitHouse || (m.S == HitPlayer && m.L.Z > 100); if (!bOn && L.Size2D() > R) continue;
		FVector2D D = FVector2D(L).GetSafeNormal(); if (D.IsNearlyZero()) D = FVector2D(-1, 0); const FVector2D To = F.P + CityTurn(D * Rng.FRandRange(1700.f, 2700.f), F.Yaw); m.L = m.P; m.Go = FVector(To, Field->DriveAt(To.X, To.Y)); m.S = Thrown; m.Since = float(Now); m.Yaw = Heading(To - FVector2D(m.P)) + 180; --NumAlive;
	}
}

int32 AWCMobs::Find(const FVector& Eye, float Range, float Seed, TFunctionRef<bool(const FVector&)> Clear) const
{
	struct FC { float S; int32 I; }; TArray<FC, TInlineAllocator<128>> C; const double R2 = double(Range) * Range;
	for (int32 i = 0; i < Max; ++i) { const FMob& m = M[i]; if (!Live(i) || m.bSleep || m.Rise > .8f) continue; const double d2 = FVector::DistSquared(m.P, Eye); if (d2 > R2) continue; C.Add({(float(FMath::Sqrt(d2)) + FMath::Frac(m.Phase * 7.1f + Seed) * 500) * (m.S == Walk ? 1.f : .55f) * (m.TagT > Now ? .3f : 1.f), i}); }
	for (int32 n = 0; n < 7 && C.Num(); ++n) { int32 b = 0; for (int32 k = 1; k < C.Num(); ++k) if (C[k].S < C[b].S) b = k; if (Clear(Chest(C[b].I))) return C[b].I; C.RemoveAtSwap(b, EAllowShrinking::No); }
	return -1;
}
int32 AWCMobs::HitRay(const FVector& From, const FVector& Dir, int32 MaxHits, float Dmg, TArray<FCityHit>& Out, float Extra)
{
	struct FC { float T; int32 I; float Z; }; TArray<FC, TInlineAllocator<64>> C; const FVector2D D(Dir); const double L2 = D.SizeSquared(); if (L2 < 1e-4) return 0; const float R = Body + Extra; const int32 Was = Out.Num();
	for (int32 i = 0; i < Max; ++i) { if (!Live(i)) continue; const FMob& m = M[i]; const FVector2D To(m.P.X - From.X, m.P.Y - From.Y); const double T = (To | D) / L2; if (T < 0 || (To - D * T).SizeSquared() > R * R) continue; const float Z = float(From.Z + Dir.Z * T - m.P.Z); if (Z < -5 - Extra || Z > 180 * m.Scale + Extra) continue; C.Add({float(T), i, Z}); }
	C.Sort([](const FC& A, const FC& B) { return A.T < B.T; }); for (const FC& K : C) { if (Out.Num() - Was >= MaxHits) break; FCityHit H; H.I = K.I; H.Point = From + Dir * K.T - Dir * 15; H.bHead = K.Z > 150 * M[K.I].Scale; H.bKilled = Damage(K.I, H.bHead ? Dmg * 2 : Dmg, From); Out.Add(H); }
	return Out.Num() - Was;
}
int32 AWCMobs::CountRay(const FVector& Eye, const FVector& Dir, float Extra, float Range) const { int32 n = 0; const float R = Body + Extra; for (int32 i = 0; i < Max; ++i) if (Live(i)) { const FVector To = Chest(i) - Eye; const double T = To | Dir; n += T > 0 && T < Range && (To - Dir * T).SizeSquared() < R * R; } return n; }
int32 AWCMobs::HitArea(const FVector& At, float R, float Dmg, int32 MaxHits) { int32 n = 0, K = 0; for (int32 i = 0; i < Max && n < MaxHits; ++i) { if (!Live(i)) continue; const double D2 = FVector::DistSquared(M[i].P + FVector(0, 0, 60), At + FVector(0, 0, 40)); if (D2 > R * R) continue; ++n; K += Damage(i, Dmg * (1 - .6f * float(FMath::Sqrt(D2)) / R), At); } return K; }
int32 AWCMobs::Nearest(const FVector& P, float R, const TArray<int32>& Skip) const { int32 B = -1; double Bd = R * R; for (int32 i = 0; i < Max; ++i) if (Live(i) && !Skip.Contains(i)) { const double d = FVector::DistSquared(Chest(i), P); if (d < Bd) { Bd = d; B = i; } } return B; }

static bool Through(const FVector2D& A, const FVector2D& B) { double t0 = 0, t1 = 1; for (int32 k = 0; k < 2; ++k) { const double p = k ? A.Y : A.X, d = (k ? B.Y : B.X) - p, h = k ? Ship::HalfW + 23 : Ship::HalfL + 23; if (FMath::Abs(d) < 1e-6) { if (FMath::Abs(p) > h) return false; continue; } double u = (-h - p) / d, v = (h - p) / d; if (u > v) Swap(u, v); t0 = FMath::Max(t0, u); t1 = FMath::Min(t1, v); } return t0 < t1; }
FVector2D AWCMobs::Route(const FVector2D& A, const FVector2D& B) const
{
	// Round the outside of the hull, by whichever corner is shorter.
	if (!Through(A, B)) return B; FVector2D Best = B; double Bd = 1e18; for (float X : {-Ship::HalfL - 130, Ship::HalfL + 130}) for (float Y : {-Ship::HalfW - 130, Ship::HalfW + 130}) { const FVector2D C(X, Y); if (FVector2D::Distance(A, C) < 60 || Through(A, C)) continue; const double d = FVector2D::Distance(A, C) + FVector2D::Distance(C, B) + (Through(C, B) ? 1500 : 0); if (d < Bd) { Bd = d; Best = C; } } return Best;
}

void AWCMobs::OnGround(FMob& m, int32 i, float Dt)
{
	const FCityFrame& F = City->Frame(); const FVector L = F.In(m.P); const float V = City->Drive.V;
	// In front of a hundred tonnes of anything is a poor place to stand.
	if (L.X < 1640 + Ship::Sx && L.X > 1140 + Ship::Sx && FMath::Abs(L.Y) < Ship::HalfW && V > 20 && (L.X < 1260 + Ship::Sx || City->Mouthful(L.Y, 30))) { ++Crushed; Fall(i, true); return; }
	if (m.Rise > 0) { m.Rise -= Dt; m.P.Z = Gnd(FVector2D(m.P), 40) - FMath::Max(0.f, m.Rise) * 105; return; }
	const FVector2D P(m.P); const int32 c = CellAt(P); const double Dp = FVector2D::Distance(P, FVector2D(PlayerAt)); FVector2D Want = FVector2D::ZeroVector; bool bChase = PlayerWhere == 1 && Dp < (m.bSleep ? 1500 * Hush : 2500);
	if (m.bSleep) { if (bChase || (c >= 0 && Far[c] < 34)) { m.bSleep = false; m.Since = float(Now) + m.Phase * 2; }
		else
		{
			// Going somewhere together. Nobody has told them that it is a long way.
			if (!m.Drift.IsNearlyZero()) for (float a : {0.f, 40.f, -40.f, 85.f, -85.f}) { const FVector2D D = CityTurn(m.Drift, m.bSide ? a : -a), Q = P + D * FMath::Max(70.f, m.Speed * Dt); const int32 q = CellAt(Q); if (q >= 0 && Solid[q] && !(c >= 0 && Solid[c])) continue; const FVector2D To = P + D * m.Speed * Dt; m.P = FVector(To, Gnd(To, m.P.Z)); m.Yaw += FMath::Clamp(FRotator::NormalizeAxis(float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))) - m.Yaw), -120 * Dt, 120 * Dt); break; }
			return;
		}
	} if (Now < m.Since) return;
	if (m.LureT > Now && !bChase) { if (FVector2D::Distance(P, FVector2D(LureAt)) > 90) Want = (FVector2D(LureAt) - P).GetSafeNormal(); }
	else if (bChase)
	{
		if (Dp < 95 && FMath::Abs(PlayerAt.Z - m.P.Z) < 160) { m.S = HitPlayer; m.Next = float(Now) + .45f; m.L = FVector::ZeroVector; return; } Want = (FVector2D(PlayerAt) - P).GetSafeNormal();
		const FVector2D Q = FVector2D(F.In(PlayerAt)), A(L); if (FMath::Max(FMath::Abs(A.X), FMath::Abs(A.Y)) < 2600 + Ship::Sx && Through(A, Q)) Want = CityTurn((Route(A, Q) - A).GetSafeNormal(), F.Yaw);
	}
	else if (FMath::Abs(L.X) < 2300 + Ship::Sx && FMath::Abs(L.Y) < 1900 + Ship::Sy)
	{
		// Close enough to pick a way up.
		const FVector2D A(L); if (m.Go.IsZero()) m.Go = FVector(FMath::Clamp(L.X + (m.Phase - .5) * 700, -1050. - Ship::Sx, 850. + Ship::Sx), L.Y > 0 ? 62 + Ship::HalfW : -62 - Ship::HalfW, 1);
		const FVector2D G(m.Go), D = Route(A, G) - A; if (FVector2D::Distance(A, G) < 55 && City->Lock <= 0) { m.S = Climb; m.L = FVector(G, m.P.Z); m.Prey = -1; m.Since = float(Now); return; } Want = CityTurn(D.GetSafeNormal(), F.Yaw);
	}
	else
	{
		m.Go = FVector::ZeroVector; if (c < 0) Want = ((FVector2D::Distance(P, F.P) < FVector2D::Distance(P, Focus()) + 1 ? F.P : Focus()) - P).GetSafeNormal(); else
		{
			const int32 x = c % GX, y = c / GX; const uint16 h = Far[c]; if (h == 65535) { const float a = m.Phase * 360 + float(Now) * 9; Want = CityTurn(FVector2D(.35, 0), a); }       // no way through: mill about
			else for (int32 b = -1; b < 2; ++b) for (int32 a = -1; a < 2; ++a) { const int32 X = x + a, Y = y + b; if ((!a && !b) || X < 0 || Y < 0 || X >= GX || Y >= GY) continue; const int32 n = Y * GX + X; if (Far[n] < h && !(a && b && (Shut[y * GX + X] || Shut[n - a]))) Want += FVector2D(a, b).GetSafeNormal(); }
			Want.Normalize(); Want = CityTurn(Want, FMath::Sin(float(Now) * .4f + m.Phase * 20) * 16);
		}
	}
	// Feel along whatever is in the way.
	const float Deep = Field->HeightAt(P.X, P.Y), Sp = m.Speed * Pace(m) * (Deep > 90 ? .8f : 1); const FVector2D Base = Want; for (float a : {0.f, 38.f, -38.f, 80.f, -80.f, 125.f}) { const FVector2D D = CityTurn(Base, m.bSide ? a : -a), Q = P + D * FMath::Max(70.f, Sp * Dt); const int32 q = CellAt(Q); if (q < 0 || (Shut[q] && !(c >= 0 && Shut[c])) || (c >= 0 && FMath::Abs(Lift[q] - Lift[c]) > 140) || (CityPlaces::At(Q) && CityPlaces::Stops(FVector(Q, m.P.Z), 125, 160, 24) && !CityPlaces::Stops(m.P, 125, 160, 24))) continue; Want = D; break; }
	const FVector2D New = P + Want * Sp * Dt; m.P = FVector(New, FMath::FInterpTo(float(m.P.Z), Gnd(New, m.P.Z), Dt, 9)); if (!Want.IsNearlyZero()) m.Yaw += FMath::Clamp(FRotator::NormalizeAxis(Heading(Want) - m.Yaw), -300 * Dt, 300 * Dt);
}

void AWCMobs::OnDeck(FMob& m, int32 i, float Dt)
{
	const FCityFrame& F = City->Frame(); const float DZ = City->Body().DeckZ; auto Turn = [&](const FVector2D& D) { m.Yaw += FMath::Clamp(FRotator::NormalizeAxis(Heading(D) + F.Yaw - m.Yaw), -360 * Dt, 360 * Dt); };
	switch (m.S)
	{
	case Climb:
		{
			const float Side = m.L.Y > 0 ? 1 : -1; Turn(FVector2D(0, -Side)); if (m.L.Z < DZ - 95) { for (const FMob& o : M) if (&o != &m && (o.S == Climb || o.S == HitWall) && o.L.Y * Side > 0 && FMath::Abs(o.L.X - m.L.X) < 50 && o.L.Z > m.L.Z && o.L.Z < m.L.Z + 170) return; m.L.Z += (55 + m.Speed * .12f) * Pace(m) * Dt; return; }
			const FCityBlock Me{FVector2D(m.L.X, Side * (Ship::HalfW - 48)), FVector2D(24, 34), 0}; for (int32 k = 0; k < City->Things.Num(); ++k) if (!City->Things[k].Is(ECityThing::Pad) && CityOverlap(Me, City->Foot(City->Things[k]))) { if (City->Things[k].Is(ECityThing::Panel)) { m.S = HitWall; m.Prey = k; m.Next = float(Now) + 1; } else m.L.X += (m.Phase > .5f ? 60 : -60) * Dt; return; }
			m.L.Z += 90 * Dt; m.L.Y -= Side * 110 * Dt * FMath::Clamp((m.L.Z - DZ + 95) / 60, 0., 1.); if (m.L.Z >= DZ && FMath::Abs(m.L.Y) < Ship::HalfW - 35) { m.L.Z = DZ; m.S = Deck; } m.L.Z = FMath::Min(m.L.Z, double(DZ));
		}
		return;
	case Deck:
	{
		const FVector2D P(m.L), Pl(F.In(PlayerAt)); const double Dp = FVector2D::Distance(P, Pl); FVector2D D = FVector2D::ZeroVector;
		if (PlayerWhere == 2 && Dp < 85) { m.S = HitPlayer; m.Next = float(Now) + .4f; return; }
		const int32 x = FMath::Clamp(int32((P.X + 2400) / 50), 0, DX - 1), y = FMath::Clamp(int32((P.Y + 1600) / 50), 0, DY - 1), c = y * DX + x;
		if (PlayerWhere == 2 && Dp < 700) { const FVector2D Mid = P + (Pl - P).GetSafeNormal() * 60; bool bOk = true; for (auto& T : City->Things) if (!T.Is(ECityThing::Pad) && CityOverlap({Mid, FVector2D(26, 26), 0}, City->Foot(T))) bOk = false; for (auto& X : City->Fixed) if (CityOverlap({Mid, FVector2D(24, 24), 0}, X)) bOk = false; if (bOk) D = (Pl - P).GetSafeNormal(); }
		if (D.IsZero())
		{
			if (DeckFar[c] <= 0) { m.S = HitHouse; m.Next = float(Now) + .6f; return; } float Bd = DeckFar[c]; int32 B = -1; for (int32 b = -1; b < 2; ++b) for (int32 a = -1; a < 2; ++a) { const int32 X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= DX || Y >= DY) continue; const int32 n = Y * DX + X; if (DeckFar[n] < Bd) { Bd = DeckFar[n]; B = n; } }
			if (B < 0) D = -P.GetSafeNormal(); else { if (DeckWall[B] >= 0 && City->Things.IsValidIndex(DeckWall[B])) { m.S = HitWall; m.Prey = DeckWall[B]; m.Next = float(Now) + .6f; return; } D = (FVector2D((B % DX + .5) * 50 - 2400, (B / DX + .5) * 50 - 1600) - P).GetSafeNormal(); }
		}
		m.L += FVector(D * m.Speed * Pace(m) * .9f * Dt, 0); m.L.X = FMath::Clamp(m.L.X, 10. - Ship::HalfL, Ship::HalfL - 10.); m.L.Y = FMath::Clamp(m.L.Y, 15. - Ship::HalfW, Ship::HalfW - 15.); m.L.Z = FMath::FInterpTo(float(m.L.Z), DZ + City->Line.Top(FVector2D(m.L)), Dt, 11); Turn(D); return;
	}
	case HitWall: if (!City->Things.IsValidIndex(m.Prey) || !City->Things[m.Prey].Is(ECityThing::Panel)) { m.S = m.L.Z < DZ - 5 ? Climb : Deck; return; } Turn(City->Things[m.Prey].P - FVector2D(m.L)); if (Now >= m.Next) { m.Next = float(Now) + 1.5f + m.Phase * .6f; City->HurtPanel(m.Prey, 14 * Tough); } return;
	case HitHouse: { const FCityThing* H = nullptr; for (auto& T : City->Things) if (T.Is(ECityThing::House)) H = &T; if (H) Turn(H->P - FVector2D(m.L)); if (PlayerWhere == 2 && FVector2D::Distance(FVector2D(m.L), FVector2D(F.In(PlayerAt))) < 180) { m.S = Deck; return; } if (Now >= m.Next) { m.Next = float(Now) + 1.4f + m.Phase * .6f; City->HurtHouse(6 * Tough); } return; }
	default: return;
	}
}

void AWCMobs::Crowd(float Dt)
{
	// Nobody stands inside anybody else.
	static TArray<int32> Head, Next; constexpr int32 HN = 4096; Head.Init(-1, HN); Next.SetNumUninitialized(Max); auto Key = [](const FVector& P) { return uint32(FMath::FloorToInt32(P.X / 90) * 73856093 ^ FMath::FloorToInt32(P.Y / 90) * 19349663) % HN; };
	for (int32 i = 0; i < Max; ++i) if (Live(i)) { const uint32 k = Key(M[i].P); Next[i] = Head[k]; Head[k] = i; }
	const FCityFrame& F = City->Frame(); for (int32 i = 0; i < Max; ++i)
	{
		FMob& m = M[i]; if (!Live(i) || m.S == Climb || m.bSleep) continue; FVector2D Push = FVector2D::ZeroVector; for (int32 b = -1; b < 2; ++b) for (int32 a = -1; a < 2; ++a) for (int32 j = Head[Key(m.P + FVector(a * 90, b * 90, 0))]; j >= 0; j = Next[j]) { if (j == i || FMath::Abs(M[j].P.Z - m.P.Z) > 150) continue; const FVector2D D(m.P - M[j].P); const double d = D.Size(); if (d < 58) Push += d > .5 ? D / d * (58 - d) : FVector2D(m.Phase - .5, .5 - M[j].Phase) * 20; }
		if (Push.IsNearlyZero()) continue; Push = Push.GetClampedToMaxSize(30) * FMath::Min(1.f, Dt * 7); if (m.S == Walk || (m.S == HitPlayer && m.L.IsZero())) { const FVector2D Q = FVector2D(m.P) + Push; const int32 q = CellAt(Q); if (q >= 0 && !Shut[q]) m.P += FVector(Push, 0); }
		else if (m.S == Deck || m.S == HitPlayer) { const FVector2D L = FVector2D(m.L) + CityTurn(Push, -F.Yaw); bool bOk = FMath::Abs(L.X) < Ship::HalfL - 20 && FMath::Abs(L.Y) < Ship::HalfW - 25; for (auto& T : City->Things) if (bOk && !T.Is(ECityThing::Pad) && CityOverlap({L, FVector2D(20, 20), 0}, City->Foot(T))) bOk = false; for (auto& X : City->Fixed) if (CityOverlap({L, FVector2D(18, 18), 0}, X)) bOk = false; if (bOk) m.L = FVector(L, m.L.Z); }
	}
}

void AWCMobs::Advance(float Dt, double WorldTime)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCMobs_Advance);
	Now = WorldTime; if ((MapIn -= Dt) <= 0) { MapIn = .5f; Map(); } if (bDeckOld || !DeckFar.Num()) DeckMap(); NumAboard = 0; const FCityFrame& F = City->Frame();
	for (int32 i = 0; i < Max; ++i)
	{
		FMob& m = M[i]; switch (m.S)
		{
		case Free: break;
		case Walk: OnGround(m, i, Dt); if (m.S == Walk && !m.bSleep && FVector2D::Distance(FVector2D(m.P), Focus()) > 21000 && FVector2D::Distance(FVector2D(m.P), F.P) > 21000) Vanish(i); break;      // nobody is left to be a nuisance to
		case Dying: if (m.L.Z > 100 && !m.Go.ContainsNaN() && m.L.Z < 600 && m.Prey != -9) m.P = F.Out(m.L); if (Now - m.Since > FallSec + Stays) { m.S = Free; Undress(m); m.P = FVector(0, 0, -5000); Idle.Add(i); } break;
		case Thrown: { const float a = FMath::Min(1.f, (float(Now) - m.Since) / 1.1f); m.P = FMath::Lerp(m.L, m.Go, a) + FVector(0, 0, FMath::Sin(a * PI) * 420); if (a >= 1) { m.S = Dying; m.L = FVector::ZeroVector; } break; }
		case HitPlayer:
		{
			const bool bAboard = !m.L.IsZero(); if (bAboard) { ++NumAboard; m.P = F.Out(m.L); } const FVector D = PlayerAt - m.P; if (PlayerWhere != (bAboard ? 2 : 1) || D.Size2D() > 135 || FMath::Abs(D.Z) > 170) { m.S = bAboard ? Deck : Walk; break; }
			m.Yaw += FMath::Clamp(FRotator::NormalizeAxis(Heading(FVector2D(D)) - m.Yaw), -360 * Dt, 360 * Dt); if (Now >= m.Next) { m.Next = float(Now) + 1.2f + m.Phase * .4f; if (OnBite) OnBite(8, m.P); } break;
		}
		default: ++NumAboard; OnDeck(m, i, Dt); if (m.S != Walk) m.P = F.Out(m.L); break;
		}
	}
	Crowd(Dt);
}

void AWCMobs::Draw(const FVector& Eye)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WCMobs_Draw);
	bool bAny[Sorts] = {}, bClose[Sorts] = {}; for (int32 v = Variants; v < Sorts; ++v) for (auto& X : Xf[v]) X = GHid;
	for (int32 i = 0; i < Max; ++i)
	{
		const FMob& m = M[i]; const bool bApart = m.S != Free && m.Slot >= 0; const int32 v = bApart ? Variants + m.Rack : i % Variants, k = bApart ? m.Slot : i / Variants; if (m.S == Free || bApart) Xf[i % Variants][i / Variants] = GHid; if (m.S == Free) continue; bAny[v] = true; bClose[v] |= FVector::DistSquared(Eye, m.P) < FMath::Square(FaceSwap + 250); float* D = &Custom[v][k * 4]; const float Sink = m.S == Dying ? FMath::Max(0.f, float(Now) - m.Since - FallSec - Stays + 2) * 25 : 0;
		Xf[v][k] = FTransform(FRotator(0, m.Yaw, 0), m.P - FVector(0, 0, Sink), FVector(m.Scale)); const bool bFall = m.S == Dying || m.S == Thrown, bWalk = m.S == Walk || m.S == Deck || (m.S == Climb && m.L.X < -1240);
		D[0] = bFall ? m.Since : -m.Phase * 10; D[1] = bFall ? 2 : bWalk && m.Rise <= 0 ? 0 : 1; D[2] = bWalk && m.Rise <= 0 ? (m.bSleep && m.Drift.IsNearlyZero() ? .12f : m.Speed / (m.Stride * m.Scale)) : 1; D[3] = m.Phase;
	}
	for (int32 v = 0; v < Sorts; ++v)
	{
		if (!bAny[v] && !bWas[v]) continue; bWas[v] = bAny[v]; for (int32 k = 0; k < Room(v); ++k) if (FVector::DistSquared(Last[v][k].GetLocation(), Xf[v][k].GetLocation()) > 40000) Last[v][k] = Xf[v][k];
		for (auto* Set : {&Face, &Near, &Away}) { auto* C = (*Set)[v].Get(); if (!C || (Set == &Face && !bClose[v] && !bFace[v])) continue; if (Set == &Face) bFace[v] = bClose[v]; C->BatchUpdateInstancesTransforms(0, Xf[v], Last[v], true, false, false); for (int32 k = 0; k < Room(v); ++k) C->SetCustomData(k, MakeArrayView(&Custom[v][k * 4], 4), false); C->MarkRenderInstancesDirty(); } Last[v] = Xf[v];
	}
}
