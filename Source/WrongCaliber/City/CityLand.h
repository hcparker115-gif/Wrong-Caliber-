// The country: sixteen kilometres square, the same for everybody who has the same seed. Nothing here is stored, it is all worked out from where you ask.
// Safe to call from any thread once Make has run.
#pragma once
#include "CoreMinimal.h"

enum class EPlace : uint8 { Village, Works, Outpost, RailYard, Port, Mall, Airfield, Depot, Dam, Source, Street };
struct FLandPlace { FVector2D P; float R = 0, Yaw = 0; EPlace Kind = EPlace::Village; FString Name; int32 Seed = 0; };
struct FLandRoad { TArray<FVector2D> P; bool bMain = false; };

namespace CityLand
{
	constexpr double X0 = -61000, Y0 = -800000, Side = 1600000;
	inline FVector2D Source() { return FVector2D(739000, 0); }
	inline bool Open(const FVector2D& P, double In) { return P.X > X0 + In && P.X < X0 + Side - In && P.Y > Y0 + In && P.Y < Y0 + Side - In; }        // inside the country, and this far from its edge
	constexpr double Bx = 90000;                          // the Boulevard keeps its own plan, this far down the road
	inline bool Boulevard(const FVector2D& P, double Out = 0) { return P.X > Bx - 6000 - Out && P.X < Bx + 34000 + Out && FMath::Abs(P.Y) < 10000 + Out; }
	void Make(int32 Seed = 1917); int32 Seed();
	const TArray<FLandPlace>& Places(); const TArray<FLandRoad>& Roads();
	int32 Ring(const FVector2D& P);                       // 0 outskirts, 1 industry, 2 military, 3 the glow
	double ToRoad(const FVector2D& P, bool* bMain = nullptr);        // cm to the middle of the nearest road, 9000 at most
	float Height(double X, double Y);                     // ammunition, cm, before anybody came
	const FLandPlace* Near(const FVector2D& P, double* Far = nullptr);
}
