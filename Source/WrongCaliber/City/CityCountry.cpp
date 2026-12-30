// The country check: draws the map of it, stands in a few places, then flies across it and times every frame.
#include "City/CityMode.h"
#include "City/CityLand.h"
#include "City/CityScene.h"
#include "WrongCaliber.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

void AWCCityMode::Country(float Real)
{
	static float At = 0, Worst = 0, Sum = 0, Slow = 0; static int32 K = -1, n = 0, Late = 0; static float T0 = 0; static FVector2D P0, P1; At += Real; City->bGo = false; auto Note = [](const FString& S) { UE_LOG(LogTemp, Display, TEXT("%s"), *S); };
	auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { Note(FString::Printf(TEXT("LAND %s %s | tiles %d dug %d %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, Field->Loaded(), Field->Kept(), *More)); };
	auto Look = [&](const FVector2D& P, float Up, float Yaw, float Pitch) { bCam = true; CineAt = FVector(P, FMath::Max(0.f, CityLand::Height(P.X, P.Y)) + Up); CineLook = FRotator(Pitch, Yaw, 0); CineFov = 75; };
	if (K < 0 && At > 3)
	{
		int32 Kinds[11] = {}; for (auto& Q : CityLand::Places()) ++Kinds[int32(Q.Kind)]; double L = 0, Main = 0; for (auto& W : CityLand::Roads()) for (int32 i = 1; i < W.P.Num(); ++i) { const double d = FVector2D::Distance(W.P[i - 1], W.P[i]); L += d; if (W.bMain) Main += d; }
		// The shortest way in is the first four long roads: street, first town, yard, depot, middle.
		double In = 0; for (int32 r = 0; r < 4; ++r) { auto& W = CityLand::Roads()[r]; for (int32 i = 1; i < W.P.Num(); ++i) In += FVector2D::Distance(W.P[i - 1], W.P[i]); }
		Is(TEXT("the country is there"), CityLand::Places().Num() > 60 && In > 700000, FString::Printf(TEXT("places %d (villages %d works %d outposts %d) roads %.0f km, main %.0f km, way in %.1f km"), CityLand::Places().Num(), Kinds[0], Kinds[1], Kinds[2], L / 1e5, Main / 1e5, In / 1e5));
		constexpr int32 W = 1000; TArray<uint8> B; const FString H = FString::Printf(TEXT("P5 %d %d 255\n"), W, W); for (TCHAR c : H) B.Add(uint8(c)); const double T = FPlatformTime::Seconds(); for (int32 y = 0; y < W; ++y) for (int32 x = 0; x < W; ++x) B.Add(uint8(FMath::Clamp(CityLand::Height(CityLand::X0 + (x + .5) * 1600, CityLand::Y0 + (y + .5) * 1600) / 6, 0.f, 255.f))); const double Ms = (FPlatformTime::Seconds() - T) * 1000;
		FFileHelper::SaveArrayToFile(B, *(FPaths::ProjectSavedDir() / TEXT("country.pgm"))); int32 Bare = 0; for (auto& Q : CityLand::Places()) Bare += Scene->In(Q) < 3; Is(TEXT("places have buildings"), Scene->Buildings() > 1500 && Bare < 30, FString::Printf(TEXT("%d things with walls, %d without, %d places with hardly any"), Scene->Buildings(), Scene->Bits(), Bare)); Is(TEXT("quick to work out"), Ms < 6000, FString::Printf(TEXT("%.2f us a square metre"), Ms / 1000)); K = 0; T0 = At;
	}
	else if (K >= 0 && K < 6)
	{
		// Six postcards. The world has to catch up by itself, the way it would for a player who fell asleep on a train.
		const auto& Pl = CityLand::Places(); static const int32 Who[] = {1, 2, 4, 5, 7, 12}; const FLandPlace& Q = Pl[Who[K]]; const FVector2D D = CityTurn(FVector2D(1, 0), Q.Yaw); if (K == 0 && At - T0 < 1) { Look(FVector2D(26000, 0), 900, 0, -8); } else Look(Q.P - D * (K & 1 ? 14000 : 9000), K & 1 ? 2600 : 500, Q.Yaw, K & 1 ? -12 : -2);
		if (At - T0 > 5 && n == 0) { Snap(FString::Printf(TEXT("l_%d"), K)); n = 1; Note(FString::Printf(TEXT("LAND ok   postcard %d of %s, %d buildings, ring %d, walls up %d"), K, *Q.Name, Scene->In(Q), CityLand::Ring(Q.P), Scene->Walls())); } if (At - T0 > 6) { ++K; T0 = At; n = 0; }
	}
	else if (K == 6)
	{
		// A drone in a hurry: 40 m a second for forty seconds, first over the street you started in and out.
		if (n == 0) { P0 = FVector2D(8000, 0); P1 = FVector2D(168000, 30000); Worst = Sum = 0; Late = 0; Slow = 0; } const float u = (At - T0) / 40; const FVector2D P = FMath::Lerp(P0, P1, double(FMath::Min(1.f, u))); Look(P, 1200, 11, -12);
		if (At - T0 > 2) { Worst = FMath::Max(Worst, Real); Sum += Real; Late += Real > .025f; Slow = FMath::Max(Slow, Field->Slow); } ++n;
		if (u >= 1) { Snap(TEXT("l_flight")); Is(TEXT("flies without a stumble"), Worst < .05f && Late < 25, FString::Printf(TEXT("%.0f fps, worst frame %.1f ms, over 25 ms %d times, ground at most %.1f ms"), n / FMath::Max(.1f, Sum), Worst * 1000, Late, Slow)); ++K; T0 = At; n = 0; }
	}
	else if (K == 7)
	{
		// Dig, leave, come back.
		static FVector2D Hole(420000, 60000); static float Was = 0; const int32 x = AWCField::IX(Hole.X), y = AWCField::IY(Hole.Y); if (n == 0) { Was = Field->Raw(x, y); FCityLot L{InPlace, 0.}; Field->Take(x, y, 30, &L); n = 1; } Look(Hole + FVector2D(600000, 0), 900, 0, -8);
		if (At - T0 > 11) { Is(TEXT("a hole stays a hole"), FMath::Abs(Field->Raw(x, y) - (Was - FMath::Min(Was, 30.f))) < .1f && Field->Loaded() < 1500, FString::Printf(TEXT("was %.0f now %.0f"), Was, Field->Raw(x, y))); Note(TEXT("LAND done")); ++K; }
	}
}
