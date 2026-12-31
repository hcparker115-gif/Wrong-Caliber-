#include "City/CityMap.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "City/CityCrawler.h"
#include "City/CityField.h"
#include "City/CityRigs.h"
#include "Async/Async.h"
#include "Engine/Texture2D.h"
#include "Game/WCFx.h"
#include "Game/WCPlayer.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	// Relief first, on half the dots, then contours between them so that the lines come out thin.
	TArray<FColor> DrawPaper()
	{
		constexpr int32 N = FCityMap::N, G = N / 2 + 1; const double Step = CityLand::Side / (G - 1); TArray<float> H; H.SetNumUninitialized(G * G);
		for (int32 y = 0; y < G; ++y) { for (int32 x = 0; x < G; ++x) H[y * G + x] = CityLand::Height(CityLand::X0 + FMath::Clamp(x * Step, 100., CityLand::Side - 100), CityLand::Y0 + FMath::Clamp(y * Step, 100., CityLand::Side - 100)); if (y % 32 == 0) FPlatformProcess::Sleep(.001f); }
		// Fine drifts are not the surveyor's business.
		for (int32 k = 0; k < 2; ++k) { TArray<float> S = H; for (int32 y = 1; y < G - 1; ++y) for (int32 x = 1; x < G - 1; ++x) { const int32 i = y * G + x; H[i] = (S[i] * 4 + (S[i - 1] + S[i + 1] + S[i - G] + S[i + G]) * 2 + S[i - G - 1] + S[i - G + 1] + S[i + G - 1] + S[i + G + 1]) / 16; } }
		auto Hs = [&](float x, float y) { const int32 a = FMath::Clamp(int32(x), 0, G - 2), b = FMath::Clamp(int32(y), 0, G - 2); const float u = x - a, v = y - b; return FMath::Lerp(FMath::Lerp(H[b * G + a], H[b * G + a + 1], u), FMath::Lerp(H[(b + 1) * G + a], H[(b + 1) * G + a + 1], u), v); };
		TArray<FColor> C; C.SetNumUninitialized(N * N); FRandomStream R(1974);
		struct FRing { float x, y, r; }; TArray<FRing> Cups; for (int32 i = 0; i < 5; ++i) Cups.Add({float(R.FRandRange(100.f, N - 100.f)), float(R.FRandRange(100.f, N - 100.f)), float(R.FRandRange(70.f, 105.f))});      // somebody put a mug down
		for (int32 y = 0; y < N; ++y)
		{
			for (int32 x = 0; x < N; ++x)
			{
				const float gx = x * .5f, gy = y * .5f, h = Hs(gx, gy), dx = Hs(gx + .5f, gy) - Hs(gx - .5f, gy), dy = Hs(gx, gy + .5f) - Hs(gx, gy - .5f), Sl = FMath::Max(.5f, FMath::Sqrt(dx * dx + dy * dy) * .5f);
				FLinearColor P(.80f, .735f, .585f); const float Deep = FMath::Clamp((h - 60) / 900, 0.f, 1.f); P = FMath::Lerp(P, FLinearColor(.70f, .455f, .30f), Deep * .62f); P *= FMath::Clamp(1 - (dx + dy) * .0016f, .86f, 1.1f);      // lit from the top left, like every map
				auto Line = [&](float Every, float Wide) { const float m = FMath::Abs(FMath::Frac(h / Every + .5f) - .5f) * Every / Sl; return FMath::Clamp(Wide + .5f - m, 0.f, 1.f); };
				P = FMath::Lerp(P, FLinearColor(.47f, .27f, .15f), FMath::Max(Line(150, .35f) * .34f, Line(750, .7f) * .6f));
				const float Fibre = FMath::PerlinNoise2D(FVector2D(x * .013, y * .013)) * .035f + FMath::PerlinNoise2D(FVector2D(x * .31, y * .07)) * .018f; P *= 1 + Fibre;
				// Folded in eight, for years.
				for (int32 k = 1; k < 4; ++k) { const float q = FMath::Min(FMath::Abs(x - N * k / 4.f), k == 2 ? FMath::Abs(y - N * .5f) : 99.f); if (q < 5) P *= q < 1.2f ? .87f : 1.03f; }
				for (auto& Q : Cups) { const float d = FMath::Abs(FMath::Sqrt(FMath::Square(x - Q.x) + FMath::Square(y - Q.y)) - Q.r); if (d < 5) P = FMath::Lerp(P, FLinearColor(.45f, .29f, .16f), (1 - d / 5) * .20f * (.6f + .4f * FMath::Sin(x * .05f + y * .03f))); }
				C[y * N + x] = FColor(uint8(FMath::Clamp(P.R, 0.f, 1.f) * 255), uint8(FMath::Clamp(P.G, 0.f, 1.f) * 255), uint8(FMath::Clamp(P.B, 0.f, 1.f) * 255), 255);
			}
			if (y % 32 == 0) FPlatformProcess::Sleep(.001f);
		}
		return C;
	}
}

void FCityMap::Begin() { if (bAsked) return; bAsked = true; const double T = FPlatformTime::Seconds(); PaperMs = -T; Job = Async(EAsyncExecution::Thread, [] { FPlatformProcess::SetThreadPriority(TPri_Lowest); return DrawPaper(); }); }
bool FCityMap::Ready()
{
	if (Paper) return true; if (!Job.IsValid() || !Job.IsReady()) return false; const TArray<FColor> C = Job.Get(); Job.Reset(); PaperMs = (PaperMs + FPlatformTime::Seconds()) * 1000;
	Paper = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8); Paper->AddToRoot(); Paper->SRGB = true; Paper->Filter = TF_Bilinear; Paper->AddressX = Paper->AddressY = TA_Clamp; Paper->NeverStream = true; auto& M = Paper->GetPlatformData()->Mips[0]; FMemory::Memcpy(M.BulkData.Lock(LOCK_READ_WRITE), C.GetData(), C.Num() * sizeof(FColor)); M.BulkData.Unlock(); Paper->UpdateResource();
	Brush.SetResourceObject(Paper); Brush.ImageSize = FVector2f(N, N); Brush.DrawAs = ESlateBrushDrawType::Image; return true;
}
bool FCityMap::Knows(int32 i) const { return CityLand::Places().IsValidIndex(i) && (bAll || (Known.IsValidIndex(i) && Known[i]) || CityLand::Places()[i].Kind > EPlace::Outpost); }      // the big places were on every road sign
int32 FCityMap::See(const FVector2D& P, double Far)
{
	const auto& L = CityLand::Places(); if (Known.Num() != L.Num()) Known.Init(false, L.Num()); int32 New = -1; for (int32 i = 0; i < L.Num(); ++i) if (!Known[i] && FVector2D::Distance(P, L[i].P) < Far + L[i].R) { if (!Knows(i)) New = i; Known[i] = true; } return New;
}
void FCityMap::Move(const FVector2D& By) { At += By * Zoom; At.X = FMath::Clamp(At.X, CityLand::X0, CityLand::X0 + CityLand::Side); At.Y = FMath::Clamp(At.Y, CityLand::Y0, CityLand::Y0 + CityLand::Side); }
void FCityMap::Scale(float Steps) { Zoom = FMath::Clamp(Zoom * FMath::Pow(.8, double(Steps)), 110., 2300.); }
int32 FCityMap::Under(double Far) const { const auto& L = CityLand::Places(); int32 B = -1; double Bd = 1e18; for (int32 i = 0; i < L.Num(); ++i) if (const double d = FVector2D::Distance(At, L[i].P) - L[i].R; d < Far && d < Bd) { Bd = d; B = i; } return B; }
void FCityMap::Keep(FArchive& A) { A << Known; A << bPin; A << Pin; if (A.IsLoading() && Known.Num() != CityLand::Places().Num()) Known.Init(false, CityLand::Places().Num()); }
const TCHAR* FCityMap::Kind(EPlace K)
{
	static const TCHAR* Nm[] = {TEXT("Village"), TEXT("Works"), TEXT("Outpost"), TEXT("Rail yard"), TEXT("Port"), TEXT("Shopping centre"), TEXT("Airfield"), TEXT("Army depot"), TEXT("Dam"), TEXT("Not surveyed"), TEXT("Street")}; return Nm[FMath::Clamp(int32(K), 0, 10)];
}
const TCHAR* FCityMap::RingName(int32 r) { static const TCHAR* Nm[] = {TEXT("OUTSKIRTS"), TEXT("INDUSTRY"), TEXT("RESTRICTED"), TEXT("CLOSED")}; return Nm[FMath::Clamp(r, 0, 3)]; }
const TCHAR* FCityMap::RingNote(int32 r) { static const TCHAR* Nm[] = {TEXT("Small rounds, mostly. Shallow."), TEXT("Deeper. 7.62 and up below the knee."), TEXT("Deep, heavy and well attended."), TEXT("The surveyor did not come back for his deposit.")}; return Nm[FMath::Clamp(r, 0, 3)]; }

// ---------------------------------------------------------------- reading it
void AWCCityPlayer::SetMap(bool b)
{
	if (b == bMap || (b && Where == ECityWhere::Crane)) return; bMap = b; if (b) { SetPlan(false); SetBuild(false); SetPaint(false); if (Open) SetOpen(0); bShop = false; SyncCursor(); GM->Map.At = FVector2D(Feet()); GM->Map.Fold = 0; } GM->Fx->PlayUI(TEXT("XP_Tick"), .35f);
}
void AWCCityPlayer::ReadMap(float Dt)
{
	FCityMap& M = GM->Map; M.Fold = FMath::Min(1.f, M.Fold + Dt * 5); float MX = 0, MY = 0; auto* PC = Cast<APlayerController>(GetController()); if (PC && !Ghost.Num()) PC->GetInputMouseDelta(MX, MY); M.Move(FVector2D(MX, -MY) * 9 * AWCPlayer::Sensitivity);
	if (const float W = float(Pressed(EKeys::MouseScrollUp)) - float(Pressed(EKeys::MouseScrollDown)); W != 0) M.Scale(W);
	if (Pressed(EKeys::LeftMouseButton)) { const int32 i = M.Under(6000); M.bPin = true; M.Pin = i >= 0 ? CityLand::Places()[i].P : M.At; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } if (Pressed(EKeys::X) && M.bPin) { M.bPin = false; GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); } if (Pressed(EKeys::SpaceBar)) M.At = FVector2D(Feet());
	if (Pressed(EKeys::RightMouseButton) || Pressed(EKeys::E)) SetMap(false);
}

// Whoever has eyes adds to the sheet: from the deck, from the bridge a good deal further, and on foot.
void AWCCityMode::Survey(float Dt)
{
	Map.Begin(); if (Page != ECityPage::None || (SurveyIn -= Dt) > 0) return; SurveyIn = 1; Map.bAll = City->Rare(7); int32 New = Map.See(City->Frame().P, City->Tower.Any() ? 90000 : 35000); if (auto* P = Player()) New = FMath::Max(New, Map.See(FVector2D(P->Feet()), 30000)); if (const auto& Dr = City->Drone; Dr.Out()) New = FMath::Max(New, Map.See(FVector2D(Dr.P), Dr.Head == EDroneHead::Survey ? 130000 : 40000));
	if (New >= 0) { Toast(FString::Printf(TEXT("On the map: %s. %s."), *CityLand::Places()[New].Name, FCityMap::Kind(CityLand::Places()[New].Kind))); Fx->PlayUI(TEXT("XP_Tick"), .35f); }
	if (Map.bPin && Player() && FVector2D::Distance(FVector2D(Player()->Feet()), Map.Pin) < 4000) { Map.bPin = false; Toast(TEXT("You are standing on the pin")); }
}

void AWCCityMode::Mapped(float Real)
{
	// Open it, look round, find somewhere, pin it, drive on with it open, and lose none of it.
	static float At = 0; const float W = At; At += Real; auto* P = Player(); if (!P) return; auto On = [&](float a) { return W < a && At >= a; }; auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { CityNote(FString::Printf(TEXT("MAP %s %s | open %d zoom %.0f pin %d %.0f %.0f %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, P->bMap, Map.Zoom, Map.bPin, Map.Pin.X, Map.Pin.Y, *More)); }; auto Known = [&] { int32 n = 0; for (int32 i = 0; i < CityLand::Places().Num(); ++i) n += Map.Knows(i); return n; };
	static double Z0 = 0; static int32 K0 = 0; static float Worst = 0; if ((W > 12.7f && At < 13.9f) || (W > 16.1f && At < 16.9f)) /* whole frames only, none that began with a picture */ Worst = FMath::Max(Worst, W > 0 ? Real : 0);
	if (On(11)) { Is(TEXT("the paper is drawn"), Map.Ready(), FString::Printf(TEXT("%.0f ms in the background"), Map.PaperMs)); K0 = Known(); P->GhostTap.Add(EKeys::M); } if (On(12)) { Is(TEXT("M opens it where you stand"), P->bMap && FVector2D::Distance(Map.At, FVector2D(P->Feet())) < 500 && P->Busy()); Snap(TEXT("m_open")); Z0 = Map.Zoom; }
	if (On(13)) P->GhostTap.Add(EKeys::MouseScrollDown); if (On(13.2f)) P->GhostTap.Add(EKeys::MouseScrollDown); if (On(13.4f)) P->GhostTap.Add(EKeys::MouseScrollDown); if (On(14)) { Is(TEXT("the wheel takes it further out"), Map.Zoom > Z0 * 1.5); Map.At = FVector2D(500000, 0); Map.Zoom = 2100; } if (On(15)) Snap(TEXT("m_all"));
	if (On(16)) { const auto& Q = CityLand::Places()[2]; Map.At = Q.P + FVector2D(9000, 5000); Map.Zoom = 420; P->GhostTap.Add(EKeys::LeftMouseButton); } if (On(17)) { Is(TEXT("the pin finds the place"), Map.bPin && Map.Pin == CityLand::Places()[2].P); Snap(TEXT("m_pin")); }
	if (On(18)) { Is(TEXT("small places have no names yet"), K0 >= 9 && K0 < 30, FString::Printf(TEXT("%d known"), K0)); City->Settle(CityLand::Places()[14].P + FVector2D(-CityLand::Places()[14].R - 20000, 0), 0); } if (On(20.5f)) { Is(TEXT("going there puts it on the map"), Known() > K0, FString::Printf(TEXT("%d known"), Known())); Map.At = City->Frame().P; Map.Zoom = 260; } if (On(21.5f)) Snap(TEXT("m_close"));
	if (On(22)) P->GhostTap.Add(EKeys::E); if (On(23)) { Is(TEXT("folds away"), !P->bMap && !P->Busy()); const FVector2D D = Map.Pin - FVector2D(P->Feet()); P->Look(float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))), 2); } if (On(24)) Snap(TEXT("m_marker"));
	if (On(25)) { TArray<uint8> B; FMemoryWriter A(B); Map.Keep(A); const int32 n = Known(); const FVector2D Pn = Map.Pin; Map.Known.Init(false, Map.Known.Num()); Map.bPin = false; FMemoryReader R(B); Map.Keep(R); Is(TEXT("kept in the save"), Known() == n && Map.bPin && Map.Pin == Pn); Is(TEXT("costs nothing to look at"), Worst < .04f, FString::Printf(TEXT("worst %.1f ms"), Worst * 1000)); CityNote(FString::Printf(TEXT("MAP done"))); }
}
