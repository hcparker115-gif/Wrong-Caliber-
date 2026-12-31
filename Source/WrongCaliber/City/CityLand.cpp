#include "City/CityLand.h"
#include "City/CityPlaces.h"
#include "City/CityMode.h"

namespace
{
	constexpr int32 kLots = 64; constexpr double kLot = CityLand::Side / kLots;        // buckets of 250 m, so that a question only looks at the roads close to it
	struct FSeg { FVector2D A, D; double L2; bool bMain; }; TArray<FLandPlace> GPlaces; TArray<FLandRoad> GRoads; TArray<FSeg> GSegs; TArray<int32> GIn[kLots * kLots]; int32 GSeed = 0;
	float Rise(double a, double b, double x) { const float t = float(FMath::Clamp((x - a) / (b - a), 0., 1.)); return t * t * (3 - 2 * t); }
	float Roll(double X, double Y, double S, double O = 0) { return FMath::PerlinNoise2D(FVector2D(X / S + O, Y / S - O)); }
	int32 Bucket(double X, double Y) { const int32 x = FMath::FloorToInt32((X - CityLand::X0) / kLot), y = FMath::FloorToInt32((Y - CityLand::Y0) / kLot); return x < 0 || y < 0 || x >= kLots || y >= kLots ? -1 : y * kLots + x; }
	FVector2D Polar(double Km, double Deg) { return CityLand::Source() + CityTurn(FVector2D(Km * 100000, 0), float(Deg)); }
	// Roads bend because somebody owned the field.
	void Bend(TArray<FVector2D>& O, const FVector2D& P, const FVector2D& Q, FRandomStream& R, double Much)
	{
		const double L = (Q - P).Size(); if (L < 9000) { O.Add(Q); return; } const FVector2D N(-(Q - P).Y / L, (Q - P).X / L), M = (P + Q) / 2 + N * L * R.FRandRange(-Much, Much); Bend(O, P, M, R, Much * .82); Bend(O, M, Q, R, Much * .82);
	}
	void Road(const FVector2D& P, const FVector2D& Q, bool bMain, FRandomStream& R) { FLandRoad& W = GRoads.AddDefaulted_GetRef(); W.bMain = bMain; W.P.Add(P); Bend(W.P, P, Q, R, bMain ? .2 : .15); }
}

int32 CityLand::Seed() { return GSeed; } const TArray<FLandPlace>& CityLand::Places() { return GPlaces; } const TArray<FLandRoad>& CityLand::Roads() { return GRoads; }

void CityLand::Make(int32 InSeed)
{
	if (GSeed == InSeed) return; GSeed = InSeed; GPlaces.Reset(); GRoads.Reset(); GSegs.Reset(); for (auto& L : GIn) L.Reset(); FRandomStream R(InSeed);
	auto Add = [&](const FVector2D& P, float Rad, EPlace K, const TCHAR* N) { FLandPlace& Q = GPlaces.AddDefaulted_GetRef(); Q.P = P; Q.R = Rad; Q.Kind = K; Q.Name = N; Q.Seed = int32(R.GetUnsignedInt() >> 1); Q.Yaw = R.FRandRange(0.f, 360.f); return GPlaces.Num() - 1; };
	// Where you start, and the seven places somebody drew by hand.
	const int32 St = Add(FVector2D(14000, 0), 20000, EPlace::Street, TEXT("The first street")), Bo = Add(FVector2D(Bx + 14000, 0), 20000, EPlace::Street, TEXT("The Boulevard")), Ry = Add(Polar(5.1, 166), 42000, EPlace::RailYard, TEXT("Cinderhook Yard")), Po = Add(Polar(5.0, 214), 42000, EPlace::Port, TEXT("Greywake Quay")), Ma = Add(Polar(4.8, 122), 36000, EPlace::Mall, TEXT("Lastlight Galleria"));
	const int32 Ai = Add(Polar(3.0, 204), 45000, EPlace::Airfield, TEXT("Departures")), De = Add(Polar(2.7, 151), 36000, EPlace::Depot, TEXT("Depot, Issues and Returns")), Da = Add(Polar(3.1, 84), 36000, EPlace::Dam, TEXT("The Dam")), So = Add(Source(), 60000, EPlace::Source, TEXT("Middle"));
	// Small places, about one to a square kilometre and a half, never on top of a big one.
	static const TCHAR* A[] = {TEXT("Lower"), TEXT("Upper"), TEXT("Little"), TEXT("Old"), TEXT("New"), TEXT("Great"), TEXT("Far"), TEXT("Near"), TEXT("Long"), TEXT("Dry"), TEXT("Cold"), TEXT("Saint")}; static const TCHAR* Z[] = {TEXT("Receipt"), TEXT("Tarrow"), TEXT("Ditching"), TEXT("Hamm"), TEXT("Wending"), TEXT("Brasswick"), TEXT("Pocket"), TEXT("Casing"), TEXT("Marl"), TEXT("Undersell"), TEXT("Crossing"), TEXT("Lintel"), TEXT("Borrow"), TEXT("Sallow"), TEXT("Furrow"), TEXT("Quarrel"), TEXT("Tally")};
	constexpr int32 Na = UE_ARRAY_COUNT(A), Nz = UE_ARRAY_COUNT(Z), G = 13; TSet<int32> Used; const double C = Side / G;
	for (int32 i = 0; i < G * G; ++i)
	{
		const double Ju = R.FRandRange(-.3f, .3f), Jv = R.FRandRange(-.3f, .3f); const FVector2D P(X0 + (i % G + .5 + Ju) * C, Y0 + (i / G + .5 + Jv) * C); const float u = R.FRand(); int32 n = R.RandRange(0, Na * Nz - 1); if (u > .72f) continue;
		bool bOn = false; for (auto& Q : GPlaces) bOn |= FVector2D::Distance(P, Q.P) < Q.R + 45000; if (bOn) continue; while (Used.Contains(n)) n = (n + 1) % (Na * Nz); Used.Add(n);
		const EPlace K = u < .1f ? EPlace::Outpost : u < .3f ? EPlace::Works : EPlace::Village; const FString Nm = FString::Printf(TEXT("%s %s"), A[n % Na], Z[n / Na]); Add(P, K == EPlace::Outpost ? 7000.f : R.FRandRange(11000.f, 19000.f), K, *Nm);
	}
	// One long road from the street to the middle by way of the places that matter, and lanes between everything else.
	int32 First = Ry; { double Bd = 1e18; for (int32 i = So + 1; i < GPlaces.Num(); ++i) { const FVector2D D = GPlaces[i].P - GPlaces[St].P; if (D.X < 170000) continue; if (const double d = D.Size() + FMath::Abs(D.Y); d < Bd) { Bd = d; First = i; } } }
	auto Way = [&](int32 a, int32 b, bool bMain) { const FVector2D P = a == St ? FVector2D(29500, 0) : a == Bo ? FVector2D(Bx + 33500, 0) : GPlaces[a].P, Q = b == Bo ? FVector2D(Bx - 4000, 0) : GPlaces[b].P; Road(P, Q, bMain, R); }; Way(St, Bo, true); Way(Bo, First, true); Way(First, Ry, true); Way(Ry, De, true); Way(De, So, true); Way(First, Po, true); Way(Po, Ai, true); Way(Ai, So, true); Way(Ry, Ma, true); Way(Ma, Da, true); Way(Da, So, true); Way(De, Ai, true);
	TSet<FIntPoint> Had; for (int32 i = So + 1; i < GPlaces.Num(); ++i)
	{
		TArray<int32> O; for (int32 k = 1; k < GPlaces.Num(); ++k) if (k != i && k != So && k != Bo) O.Add(k); O.Sort([&](int32 a, int32 b) { return FVector2D::DistSquared(GPlaces[a].P, GPlaces[i].P) < FVector2D::DistSquared(GPlaces[b].P, GPlaces[i].P); });
		for (int32 k = 0; k < 2 && k < O.Num(); ++k) { const FIntPoint E(FMath::Min(i, O[k]), FMath::Max(i, O[k])); bool bHad = false; Had.Add(E, &bHad); if (!bHad) Way(i, O[k], false); }
	}
	auto Cl = [](double V) { return FMath::Clamp(FMath::FloorToInt32(V / kLot), 0, kLots - 1); };
	for (auto& W : GRoads) for (int32 i = 1; i < W.P.Num(); ++i)
	{
		const FVector2D a = W.P[i - 1], b = W.P[i]; const int32 n = GSegs.Num(); GSegs.Add({a, b - a, FMath::Max(1., (b - a).SizeSquared()), W.bMain}); constexpr double M = 9000;
		const int32 x0 = Cl(FMath::Min(a.X, b.X) - M - X0), x1 = Cl(FMath::Max(a.X, b.X) + M - X0), y0 = Cl(FMath::Min(a.Y, b.Y) - M - Y0), y1 = Cl(FMath::Max(a.Y, b.Y) + M - Y0); for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) GIn[y * kLots + x].Add(n);
	}
	// A place faces the road that runs through it.
	for (auto& Q : GPlaces) { double Bd = 1e18; for (auto& S : GSegs) { const FVector2D V = Q.P - S.A; const double t = FMath::Clamp((V | S.D) / S.L2, 0., 1.), d = (V - S.D * t).SizeSquared(); if (d < Bd) { Bd = d; Q.Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(S.D.Y, S.D.X))); } } } GPlaces[St].Yaw = GPlaces[Bo].Yaw = 0; CityPlaces::Make();
}

int32 CityLand::Ring(const FVector2D& P) { const double D = FVector2D::Distance(P, Source()); return D > 600000 ? 0 : D > 400000 ? 1 : D > 200000 ? 2 : 3; }
double CityLand::ToRoad(const FVector2D& P, bool* bMain)
{
	double Bd = 81e6; const int32 b = Bucket(P.X, P.Y); if (b >= 0) for (int32 i : GIn[b]) { const FSeg& S = GSegs[i]; const FVector2D V = P - S.A; const double t = FMath::Clamp((V | S.D) / S.L2, 0., 1.), d = (V - S.D * t).SizeSquared(); if (d < Bd) { Bd = d; if (bMain) *bMain = S.bMain; } } return FMath::Sqrt(Bd);
}
const FLandPlace* CityLand::Near(const FVector2D& P, double* Far) { const FLandPlace* N = nullptr; double Bd = 1e18; for (auto& Q : GPlaces) if (const double d = FVector2D::DistSquared(P, Q.P); d < Bd) { Bd = d; N = &Q; } if (Far) *Far = FMath::Sqrt(Bd); return N; }

float CityLand::Height(double X, double Y)
{
	// Inside the first street nothing has changed.
	const double Ox = FMath::Max3(-6000 - X, X - 34000, 0.), Oy = FMath::Max(FMath::Abs(Y) - 10000, 0.), Out = FMath::Sqrt(Ox * Ox + Oy * Oy); if (Out <= 0) return AWCCityWorld::Shape(float(X), float(Y));
	const double Qx = FMath::Max3(Bx - 6000 - X, X - Bx - 34000, 0.), Out2 = FMath::Sqrt(Qx * Qx + Oy * Oy); if (Out2 <= 0) return AWCCityWorld::Shape2(float(X - Bx), float(Y));
	const FVector2D P(X, Y); const double D = FVector2D::Distance(P, Source()); const float In = 1 - float(FMath::Clamp(D / 800000, 0., 1.));      // 0 at the rim, 1 in the middle
	// Drifts, dunes and, now and then, a hill that is all ammunition.
	const float Base = FMath::Lerp(70.f, 330.f, In), Small = Roll(X, Y, 900) * 26 + Roll(X, Y, 330, 3) * 7, Mid = Roll(X, Y, 5200, 41) * (90 + 200 * In) + Roll(X, Y, 2300, 7) * 55, Big = FMath::Max(0.f, Roll(X, Y, 31000, 77) - .08f) * (900 + 2200 * In);
	float h = FMath::Max(12.f, Base + Small + Mid + Big);
	// Roads were kept clear until quite recently.
	bool bMain = false; const double Rd = ToRoad(P, &bMain) + Roll(X, Y, 2600, 19) * 260, Wide = bMain ? 1900 : 900; const float Bed = FMath::Clamp(FMath::Lerp(40.f, 120.f, In) + Small + Roll(X, Y, 3900, 63) * 60, 9.f, 150.f); h = FMath::Lerp(FMath::Min(h, Bed), h, Rise(Wide, Wide + 2600, Rd));
	// Except where they were not.
	if (Rd < Wide + 3000) { const float Drift = Roll(X, Y, 14000, 111); h += FMath::Max(0.f, Drift - .3f) * (1300 + 1800 * In) * (1 - Rise(Wide, Wide + 3000, Rd)); }
	// Towns stand in the shallow part.
	double Pd = 0; if (const FLandPlace* Q = Near(P, &Pd); Q && Pd < Q->R * 1.3) h = FMath::Lerp(FMath::Min(h, FMath::Clamp(FMath::Lerp(45.f, 140.f, In) + Small * 1.3f + Roll(X, Y, 2100, 29) * 50, 9.f, 165.f)), h, Rise(Q->R * .75, Q->R * 1.3, Pd));
	// Somebody swept the big ones, or at least the parts with a door.
	if (Pd < 90000) h = CityPlaces::Shape(X, Y, h);
	// The edge of the country is a wall of it.
	const double Edge = FMath::Min(FMath::Min(X - X0, X0 + Side - X), FMath::Min(Y - Y0, Y0 + Side - Y)); h += 1500 * (1 - Rise(1500, 9000, Edge));
	if (Out < 6000) h = FMath::Lerp(AWCCityWorld::Shape(float(FMath::Clamp(X, -6000., 34000.)), float(FMath::Clamp(Y, -10000., 10000.))), h, Rise(0, 6000, Out));
	if (Out2 < 6000) h = FMath::Lerp(AWCCityWorld::Shape2(float(FMath::Clamp(X - Bx, -6000., 34000.)), float(FMath::Clamp(Y, -10000., 10000.))), h, Rise(0, 6000, Out2)); return h;
}
