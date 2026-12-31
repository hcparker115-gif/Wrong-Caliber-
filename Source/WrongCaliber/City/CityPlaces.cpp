#include "City/CityPlaces.h"
#include "City/CityField.h"
#include "City/CityLand.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

using namespace CityPlaces;
namespace
{
	struct FBx { FVector2D C; FVector H; double Z, Tan, Cos, Sn, Cs; float Yaw; int32 Piece; };       // Tan: how much it climbs along itself
	struct FCells { int32 X = 0, Y = 0; TArray<TArray<int32>> L; }; constexpr double kSq = 400, kOver = 1200;
	TArray<FPlot> GPlots; TArray<FPiece> GPieces; TArray<FStore> GStores; TArray<FBx> GBox; TArray<FCells> GCells; TMap<FString, TArray<TArray<double>>> GMade; bool GDone = false;
	double Rise(double t) { t = FMath::Clamp(t, 0., 1.); return t * t * (3 - 2 * t); }
	double Away(const FRect& R, const FVector2D& L) { return FMath::Max(FMath::Abs(L.X - R.C.X) - R.H.X, FMath::Abs(L.Y - R.C.Y) - R.H.Y); }
	void Put(int32 Piece, const FVector& C, const FVector& H, double Pitch, double Yaw)
	{
		const FPiece& Q = GPieces[Piece]; const FPlot& T = GPlots[Q.Plot]; FBx B; const FVector2D c = CityTurn(FVector2D(C), Q.Yaw); B.C = FVector2D(Q.P) + c; B.Z = Q.P.Z + C.Z; B.Yaw = Q.Yaw + float(Yaw); B.Tan = FMath::Tan(FMath::DegreesToRadians(Pitch)); B.Cos = FMath::Cos(FMath::DegreesToRadians(Pitch)); B.H = FVector(H.X * B.Cos, H.Y, H.Z / B.Cos); B.Sn = FMath::Sin(FMath::DegreesToRadians(double(B.Yaw))); B.Cs = FMath::Cos(FMath::DegreesToRadians(double(B.Yaw))); B.Piece = Piece;
		if (B.Z + B.H.Z + FMath::Abs(B.Tan) * B.H.X < 6 || B.Z - B.H.Z > 2400) return; const int32 n = GBox.Add(B); FCells& G = GCells[Q.Plot]; FBox2D A(ForceInit); for (int32 a : {-1, 1}) for (int32 b : {-1, 1}) A += T.In(B.C + CityTurn(FVector2D(B.H.X * a, B.H.Y * b), B.Yaw));
		const int32 x0 = FMath::Clamp(FMath::FloorToInt32((A.Min.X + T.H.X + kOver) / kSq), 0, G.X - 1), x1 = FMath::Clamp(FMath::FloorToInt32((A.Max.X + T.H.X + kOver) / kSq), 0, G.X - 1), y0 = FMath::Clamp(FMath::FloorToInt32((A.Min.Y + T.H.Y + kOver) / kSq), 0, G.Y - 1), y1 = FMath::Clamp(FMath::FloorToInt32((A.Max.Y + T.H.Y + kOver) / kSq), 0, G.Y - 1); for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) G.L[y * G.X + x].Add(n);
	}
	// Every box within R of a spot, once each unless it is big, in which case being asked twice does no harm.
	template <class F> void Each(const FVector2D& P, double R, F&& Do)
	{
		const FPlot* T = At(P, kOver - 50); if (!T) return; const FCells& G = GCells[T - GPlots.GetData()]; const FVector2D L = T->In(P) + T->H + FVector2D(kOver, kOver); const int32 x0 = FMath::Max(0, FMath::FloorToInt32((L.X - R) / kSq)), x1 = FMath::Min(G.X - 1, FMath::FloorToInt32((L.X + R) / kSq)), y0 = FMath::Max(0, FMath::FloorToInt32((L.Y - R) / kSq)), y1 = FMath::Min(G.Y - 1, FMath::FloorToInt32((L.Y + R) / kSq));
		for (int32 y = y0; y <= y1; ++y) for (int32 x = x0; x <= x1; ++x) for (int32 i : G.L[y * G.X + x]) { const FBx& B = GBox[i]; if (GPieces[B.Piece].bOff) continue; const FVector2D d = P - B.C; const FVector2D q(d.X * B.Cs + d.Y * B.Sn, d.Y * B.Cs - d.X * B.Sn); if (FMath::Abs(q.X) <= B.H.X + R && FMath::Abs(q.Y) <= B.H.Y + R) Do(B, q); }
	}
	double Mid(const FBx& B, double x) { return B.Z + B.Tan * FMath::Clamp(x, -B.H.X, B.H.X); }
}
FVector2D FPlot::In(const FVector2D& W) const { return CityTurn(W - P, -Yaw); } FVector2D FPlot::Out(const FVector2D& L) const { return P + CityTurn(L, Yaw); }
FVector FStore::Door(double Off) const { return FVector(P + CityTurn(FVector2D(Off, 0), Yaw), 0); } FVector FStore::Inside() const { return FVector(P + CityTurn(FVector2D(-88, 0), Yaw), 0); }
const TArray<FPlot>& CityPlaces::Plots() { return GPlots; } TArray<FPiece>& CityPlaces::Pieces() { return GPieces; } const TArray<FStore>& CityPlaces::Stores() { return GStores; }
int32 CityPlaces::Second(int32 Store)
{
	// The further in, the stranger. Counted from the outside: the fifth, the eighth and the eleventh.
	static TArray<int32> L; if (L.Num() != GStores.Num()) { L.Reset(); for (int32 i = 0; i < GStores.Num(); ++i) L.Add(i); auto D = [](int32 i) { return -FVector2D::Distance(GStores[i].P, CityLand::Source()); }; L.StableSort([&](int32 a, int32 b) { return D(a) < D(b); }); }
	const int32 n = L.Num(), k = L.IndexOfByKey(Store); return k < 0 ? -1 : k == n * 5 / 12 ? 12 : k == n * 8 / 12 ? 13 : k == n - 1 ? 14 : -1;
}
const FPlot* CityPlaces::At(const FVector2D& P, double Grow) { for (auto& T : GPlots) if (T.bPut && FVector2D::DistSquared(P, T.P) < FMath::Square(T.H.Size() + Grow * 1.5)) { const FVector2D L = T.In(P); if (FMath::Abs(L.X) < T.H.X + Grow && FMath::Abs(L.Y) < T.H.Y + Grow) return &T; } return nullptr; }
bool CityPlaces::Taken(const FVector2D& P, double Grow) { if (At(P, Grow)) return true; for (auto& T : GPlots) if (T.bPut && FVector2D::DistSquared(P, T.P) < 4e8) { const FVector2D L = T.In(P); if (FMath::Abs(L.X - T.Gate) < 600 + Grow && L.Y < 0 && L.Y > -T.H.Y - T.Road - 600) return true; } return false; }

void CityPlaces::Make()
{
	if (GDone) return; GDone = true; TArray<FString> Lines; if (!FFileHelper::LoadFileToStringArray(Lines, *(FPaths::ProjectContentDir() / TEXT("Data/cities.txt")))) return;
	TArray<TArray<double>>* M = nullptr; static const TPair<const TCHAR*, EPlace> Ks[] = {{TEXT("RailYard"), EPlace::RailYard}, {TEXT("Port"), EPlace::Port}, {TEXT("Mall"), EPlace::Mall}, {TEXT("Airfield"), EPlace::Airfield}, {TEXT("Depot"), EPlace::Depot}, {TEXT("Dam"), EPlace::Dam}, {TEXT("Outpost"), EPlace::Outpost}};
	for (auto& S : Lines)
	{
		TArray<FString> W; S.ParseIntoArrayWS(W); if (W.Num() < 2) continue; const TCHAR k = W[0][0]; auto V = [&](int32 i) { return W.IsValidIndex(i) ? FCString::Atod(*W[i]) : 0.; }; const int32 t = GPlots.Num() - 1;
		if (k == 'M') { M = &GMade.Add(W[1]); } else if (k == 'B' && M) { auto& B = M->AddDefaulted_GetRef(); for (int32 i = 1; i < 9; ++i) B.Add(V(i)); }
		else if (k == 'C') { FPlot& T = GPlots.AddDefaulted_GetRef(); for (auto& q : Ks) if (W[1] == q.Key) T.Kind = q.Value; T.H = FVector2D(V(2), V(3)); T.Gate = float(V(4)); }
		else if (t < 0) continue;
		else if (k == 'P') { FPiece& Q = GPieces.AddDefaulted_GetRef(); Q.Mesh = W[1]; Q.P = FVector(V(2), V(3), V(4)); Q.Yaw = float(V(5)); Q.Plot = t; }
		else if (k == 'S')
		{
			FStore& Q = GStores.AddDefaulted_GetRef(); Q.Plot = t; Q.P = FVector2D(V(2), V(3)); Q.Yaw = float(V(4)); Q.Find = int32(V(5)); auto Add = [&](const TCHAR* N, const FVector2D& P, bool bOff) { FPiece& X = GPieces.AddDefaulted_GetRef(); X.Mesh = W[1] + N; X.P = FVector(P, 0); X.Yaw = Q.Yaw; X.Plot = t; X.bOff = bOff; return GPieces.Num() - 1; }; Q.Shut = Add(TEXT("_StoreClosed"), Q.P, false); Q.Open = Add(TEXT("_StoreOpen"), Q.P, true); Q.Crate = Add(TEXT("_UpgradeCrate"), FVector2D(Q.Inside()), false);
		}
		else if (k == 'N') GPlots[t].Souls.Add({W[1][0], FVector2D(V(2), V(3)), float(V(4)), W.IsValidIndex(5) ? W[5] : FString(TEXT("Waiting"))});
		else { FPlot& T = GPlots[t]; auto& L = k == 'R' ? T.Clear : k == 'H' ? T.Heap : T.Sleep; L.Add({FVector2D(V(1), V(2)), FVector2D(V(3), V(4)), float(V(5))}); }
	}
	// There are two ways to lay out an outpost and a good many outposts. They take turns.
	TArray<int32> Kinds; for (int32 i = 0; i < GPlots.Num(); ++i) if (GPlots[i].Kind == EPlace::Outpost) Kinds.Add(i); const int32 nPieces = GPieces.Num(); int32 nPost = 0;
	if (Kinds.Num()) for (int32 i = 0; i < CityLand::Places().Num(); ++i) if (CityLand::Places()[i].Kind == EPlace::Outpost)
	{
		const int32 a = Kinds[nPost % Kinds.Num()]; int32 b = a; if (nPost >= Kinds.Num()) { FPlot X = GPlots[a]; b = GPlots.Add(X); for (int32 p = 0; p < nPieces; ++p) if (GPieces[p].Plot == a) { FPiece Q = GPieces[p]; Q.Plot = b; GPieces.Add(Q); } } GPlots[b].Place = i; ++nPost;
	}
	// Each beside the road that runs through its place, gate to the road, clear of every road there is.
	for (FPlot& T : GPlots)
	{
		const FLandPlace* Q = T.Place >= 0 ? &CityLand::Places()[T.Place] : nullptr; if (T.Kind == EPlace::Outpost && !Q) continue; if (!Q) for (int32 i = 0; i < CityLand::Places().Num(); ++i) if (CityLand::Places()[i].Kind == T.Kind) { Q = &CityLand::Places()[i]; T.Place = i; break; } if (!Q) continue; double Best = 1e18;
		for (double d = T.Kind == EPlace::Outpost ? 3000 : 6000; d <= 34000 && (T.Kind != EPlace::Outpost || !T.bPut || d < 9000); d += 1000) for (int32 a = 0; a < 36; ++a)
		{
			FPlot X = T; X.P = Q->P + CityTurn(FVector2D(d, 0), a * 10.f); double Bd = 1e18; FVector2D To(0, 0);
			for (auto& W : CityLand::Roads()) for (int32 i = 1; i < W.P.Num(); ++i) { const FVector2D A = W.P[i - 1], D = W.P[i] - A; const double t = FMath::Clamp(((X.P - A) | D) / FMath::Max(1., D.SizeSquared()), 0., 1.); const FVector2D q = A + D * t; if (const double e = FVector2D::DistSquared(q, X.P); e < Bd) { Bd = e; To = q; } }
			X.Yaw = float(FMath::RadiansToDegrees(FMath::Atan2((To - X.P).Y, (To - X.P).X))) + 90; bool bBad = false; for (double u = -1; u <= 1.01 && !bBad; u += .2) for (double v = -1; v <= 1.01 && !bBad; v += .2) { bool bMain = false; const FVector2D w = X.Out(FVector2D(X.H.X * u, X.H.Y * v)); const double r = CityLand::ToRoad(w, &bMain); bBad = r < (bMain ? 2100 : 1300) || !CityLand::Open(w, 12000); } if (bBad) continue;
			double Rd = 0; while (Rd < 9000 && CityLand::ToRoad(X.Out(FVector2D(X.Gate, -X.H.Y - Rd))) > 700) Rd += 100; if (Rd >= 9000) continue; if (const double c = Rd * 3 + d; c < Best) { Best = c; X.Road = float(Rd); X.bPut = true; T = X; }
		}
		T.Clear.Add({FVector2D(T.Gate, -T.H.Y - T.Road / 2), FVector2D(520, T.Road / 2 + 700), 7});
	}
	for (auto& T : GPlots) { FCells& G = GCells.AddDefaulted_GetRef(); G.X = FMath::CeilToInt32((T.H.X + kOver) * 2 / kSq); G.Y = FMath::CeilToInt32((T.H.Y + kOver) * 2 / kSq); G.L.SetNum(G.X * G.Y); }
	for (auto& Q : GPieces) { const FPlot& T = GPlots[Q.Plot]; Q.P = FVector(T.Out(FVector2D(Q.P)), Q.P.Z); Q.Yaw += T.Yaw; } for (auto& S : GStores) { const FPlot& T = GPlots[S.Plot]; S.P = T.Out(S.P); S.Yaw += T.Yaw; }
	for (int32 i = 0; i < GPieces.Num(); ++i) if (const auto* B = GMade.Find(GPieces[i].Mesh)) { GPieces[i].bKnown = true; for (auto& b : *B) Put(i, FVector(b[0], b[1], b[2]), FVector(b[3], b[4], b[5]), b[6], b[7]); }
	GMade.Reset();
}
void CityPlaces::Solid(int32 i, const FBox& B) { if (GPieces[i].bKnown) return; GPieces[i].bKnown = true; Put(i, B.GetCenter(), B.GetExtent() * FVector(.94, .94, 1), 0, 0); }

float CityPlaces::Shape(double X, double Y, float h)
{
	const FVector2D P(X, Y); for (auto& T : GPlots)
	{
		if (!T.bPut || FVector2D::DistSquared(P, T.P) > FMath::Square(T.H.Size() + 9000)) continue; const FVector2D L = T.In(P); const double In = FMath::Max(FMath::Abs(L.X) - T.H.X, FMath::Abs(L.Y) - T.H.Y); if (In > 2500 && FMath::Abs(L.X - T.Gate) > 1200) continue;
		const double w = 1 - Rise(In / 2500); if (w > 0) { double g = FMath::Clamp(50 + FMath::PerlinNoise2D(P / 1300) * 55 + FMath::PerlinNoise2D(P / 420) * 14, 9., 130.); for (auto& R : T.Heap) { const double a = -Away(R, L); if (a > 0) g = FMath::Max(g, (R.V + FMath::PerlinNoise2D(P / 700) * R.V * .16) * Rise(a / FMath::Min(double(R.V) * 1.15, FMath::Min(R.H.X, R.H.Y)))); } h = float(FMath::Lerp(double(h), g, w)); }
		for (auto& R : T.Clear) { const double a = Away(R, L); if (a < 90) h = float(FMath::Lerp(FMath::Min(double(h), double(R.V) + FMath::PerlinNoise2D(P / 260) * R.V * .5), double(h), Rise(a / 90))); }
	}
	return h;
}

// ---------------------------------------------------------------- what stops you, and what holds you up
float CityPlaces::Floor(const FVector& P, float Step, float R)
{
	double Z = -1e6; Each(FVector2D(P), R, [&](const FBx& B, const FVector2D& q) { const double t = Mid(B, q.X) + B.H.Z; if (t <= P.Z + Step && t > Z) Z = t; }); return float(Z);
}
bool CityPlaces::Stops(const FVector& P, float Step, float Head, float R) { bool b = false; Each(FVector2D(P), R, [&](const FBx& B, const FVector2D& q) { const double m = Mid(B, q.X); b |= m + B.H.Z > P.Z + Step && m - B.H.Z < P.Z + Head; }); return b; }
bool CityPlaces::Lid(const FVector& P, float From, float To, float R) { bool b = false; Each(FVector2D(P), R, [&](const FBx& B, const FVector2D& q) { const double m = Mid(B, q.X) - B.H.Z; b |= m > P.Z + From && m < P.Z + To; }); return b; }
void CityPlaces::Walls(const FVector& P, double Reach, float Step, float Head, TArray<FNear>& Outs)
{
	static TSet<const FBx*> Had; Had.Reset(); Each(FVector2D(P), Reach, [&](const FBx& B, const FVector2D& q) { const double m = Mid(B, q.X); if (m + B.H.Z <= P.Z + Step || m - B.H.Z >= P.Z + Head) return; bool bHad = false; Had.Add(&B, &bHad); if (!bHad) Outs.Add({B.C, FVector2D(B.H.X, B.H.Y), B.Yaw, float(m - B.H.Z), float(m + B.H.Z)}); });
}
float CityPlaces::Ray(const FVector& From, const FVector& Dir, float Range)
{
	// In strides of half a square. Level boxes are cut exactly, ramps are near enough.
	const FVector2D D2(Dir); const double Flat = D2.Size(); if (Flat < 1e-3 || !(At(FVector2D(From), kOver - 50) || At(FVector2D(From + Dir * Range), kOver - 50) || At(FVector2D(From + Dir * Range * .5), kOver - 50))) return Range; double Best = Range;
	for (double t = 0; t < Best + kSq; t += kSq * .5 / Flat)
	{
		Each(FVector2D(From + Dir * t), kSq * .5, [&](const FBx& B, const FVector2D& q)
		{
			const FVector O(q.X - (D2.X * B.Cs + D2.Y * B.Sn) * t, q.Y - (D2.Y * B.Cs - D2.X * B.Sn) * t, From.Z - Mid(B, q.X)), D(D2.X * B.Cs + D2.Y * B.Sn, D2.Y * B.Cs - D2.X * B.Sn, Dir.Z); double a = 0, b = Best; for (int32 k = 0; k < 3; ++k) { if (FMath::Abs(D[k]) < 1e-6) { if (FMath::Abs(O[k]) > B.H[k]) return; continue; } double u = (-B.H[k] - O[k]) / D[k], v = (B.H[k] - O[k]) / D[k]; if (u > v) Swap(u, v); a = FMath::Max(a, u); b = FMath::Min(b, v); if (a > b) return; } if (a > 1) Best = FMath::Min(Best, a);
		});
	}
	return float(Best);
}
float CityPlaces::Raise(const FVector2D& P, float Ground, bool& bShut)
{
	float Z = Ground; for (int32 n = 0; n < 4; ++n) { double Up = -1e6; Each(P, 0, [&](const FBx& B, const FVector2D& q) { if (FMath::Min(B.H.X, B.H.Y) < 70) return; const double m = Mid(B, q.X), t = m + B.H.Z; if (t > Z + 1 && m - B.H.Z < Z + 60 && (B.Tan != 0 || t < Z + 125)) Up = FMath::Max(Up, t); }); if (Up < Z) break; Z = float(Up); }
	bShut = Stops(FVector(P, Z), 125, 170, 45); return Z;
}
