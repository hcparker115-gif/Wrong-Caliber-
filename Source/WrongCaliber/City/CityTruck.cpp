#include "City/CityTruck.h"
#include "City/CityCrawler.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "City/CityMobs.h"
#include "Game/WCAssets.h"
#include "Components/StaticMeshComponent.h"
using namespace wc;

// Speed and nimbleness; protection; speed and pull; rounds it holds; grip; how greedily it digs.
const FTruckPart FCityTruck::Frames[3] = {{TEXT("TK_Frame_Tube"), TEXT("Tube frame"), 1000, 1}, {TEXT("TK_Frame_Rail"), TEXT("Rail frame"), 950, .88f}, {TEXT("TK_Frame_Tandem"), TEXT("Tandem frame"), 860, .74f}};
const FTruckPart FCityTruck::Cabs[3] = {{TEXT("TK_Cab_Cage"), TEXT("Roll cage"), .5f, 0}, {TEXT("TK_Cab_Deck"), TEXT("Wheelhouse"), .35f, 0}, {TEXT("TK_Cab_Plate"), TEXT("Plated cab"), .2f, 0}};
const FTruckPart FCityTruck::Motors[3] = {{TEXT("TK_Motor_Open"), TEXT("Open motor"), 1, 640}, {TEXT("TK_Motor_Cassette"), TEXT("Cassette motor"), 1.08f, 620}, {TEXT("TK_Motor_Heavy"), TEXT("Heavy motor"), 1.02f, 900}};
const FTruckPart FCityTruck::Beds[4] = {{TEXT("TK_Bed_Tray"), TEXT("Tray"), 1500, 0}, {TEXT("TK_Bed_Cage"), TEXT("Cage"), 1200, 0}, {TEXT("TK_Bed_Hopper"), TEXT("Tipping hopper"), 4200, 0}, {TEXT("TK_Bed_Skip"), TEXT("Skip"), 3000, 0}};
const FTruckPart FCityTruck::Tyres[5] = {{TEXT("TK_Wheel_Balloon"), TEXT("Balloon tyres"), 1, 0}, {TEXT("TK_Wheel_Road"), TEXT("Road tyres"), 1, 0}, {TEXT("TK_Wheel_Block"), TEXT("Block tyres"), 1, 0}, {TEXT("TK_Wheel_Rib"), TEXT("Rib tyres"), 1, 0}, {TEXT("TK_Track"), TEXT("Crawlers"), 1, 0}};
const FTruckPart FCityTruck::Blades[2] = {{TEXT("TK_Blade_Shovel"), TEXT("Shovel"), .22f, 45}, {TEXT("TK_Blade_Split"), TEXT("Split blade"), .24f, 84}};

void FCityTruck::Build(AActor* Owner, USceneComponent* Root) { Mine = Owner; Hang = Root; Rebuild(); }
void FCityTruck::Rebuild()
{
	if (!Mine) return; Built = Key(); for (auto* C : Parts) if (C) C->DestroyComponent(); for (auto* C : Hubs) C->DestroyComponent(); for (auto* C : {BedPin, BladePin}) if (C) C->DestroyComponent(); Parts.Reset(); Hubs.Reset(); Goods.Reset(); Mound.Reset();
	auto Pin = [&](USceneComponent* To, const FVector& At) { auto* C = NewObject<USceneComponent>(Mine); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(To); C->SetRelativeLocation(At); C->RegisterComponent(); return C; };
	auto Add = [&](USceneComponent* To, const TCHAR* M, const FTransform& T) { UStaticMeshComponent* C = WCA::Mesh(M) ? WCA::AddMesh(Mine, To, M, T) : nullptr; if (C) Parts.Add(C); return C; };
	Add(Hang, Frames[Frame].Mesh, FTransform::Identity); Add(Hang, Cabs[Cab].Mesh, FTransform(FVector(100, 0, 79))); if (Cab) Add(Hang, *(FString(Cabs[Cab].Mesh) + TEXT("_Glass")), FTransform(FVector(100, 0, 79))); Add(Hang, Motors[Motor].Mesh, FTransform(FVector(-6, 0, 49)));
	BedPin = Pin(Hang, FVector(-176, 0, 88)); Add(BedPin, Beds[Bed].Mesh, FTransform::Identity); Add(Hang, Blade ? TEXT("TK_Lift_Split") : TEXT("TK_Lift_Shovel"), FTransform(FVector(166, 0, 42))); BladePin = Pin(Hang, FVector(195, 0, 46)); Add(BladePin, Blades[Blade].Mesh, FTransform::Identity);
	Column = Add(Hang, TEXT("TK_Steer"), FTransform(FRotator(-28.81, 0, 0), FVector(114, -31, 119.4)));
	TArray<float> Ax = {FrontX(), BackX()}; if (Frame == 2) Ax.Add(-99); for (float X : Ax) for (int32 s : {-1, 1}) { auto* H = Pin(Hang, FVector(X, s * Gauge, WheelR)); Hubs.Add(H); Add(H, Tyres[Wheel].Mesh, FTransform::Identity); }
	Goods = {Add(BedPin, TEXT("Fuel_Drum"), FTransform(FVector(62, -44, 0))), Add(BedPin, TEXT("Parts_Crate"), FTransform(FRotator(0, 90, 0), FVector(58, 36, 0))), Add(BedPin, TEXT("Parts_Crate"), FTransform(FRotator(0, 90, 0), FVector(58, 36, 60)))};
	for (int32 i = 0; i < 3; ++i) Mound.Add(Add(BedPin, i == 0 ? TEXT("Pile_L0") : i == 1 ? TEXT("Pile_L1") : TEXT("Pile_L2"), FTransform::Identity)); for (auto* C : Mound) if (C) { C->SetVisibility(false); C->SetCastShadow(false); }
}
double FCityTruck::Scrape(AWCField* F, const FVector& P, float Yaw, float Went)
{
	double Room = Most() - In(), Got = 0; if (Arm < .8f || Went <= 0 || Room <= 1) return 0; const float Hw = Blades[Blade].B; const int32 N = Hw > 60 ? 5 : 3; int32 cx = 0, cy = 0;
	for (int32 i = 0; i < N && Room > 0; ++i) { const FVector2D Q = FVector2D(P) + CityTurn(FVector2D(Reach - 8, FMath::Lerp(-Hw, Hw, i / float(N - 1))), Yaw); cx = AWCField::IX(Q.X); cy = AWCField::IY(Q.Y); if (!F->In(cx, cy)) continue; const float h = F->Raw(cx, cy); if (h < 6) continue; const double n = F->Take(cx, cy, float(FMath::Min3(double(h - 5), double(Went * Bite()), Room)), &Load); Got += n; Room -= n; }
	Dug += Got; if ((Scraped += Went) > 120 && Got > 0) { Scraped = 0; ++Digs; F->Settle(cx - 3, cy - 3, cx + 3, cy + 3); } return Got;
}
double FCityTruck::Empty(AWCCity* C, float Dt)
{
	const double Has = In(), n = FMath::Min3(Has, 700. * Dt, FMath::Max(0., C->TrayMax() - C->InTray())); if (n <= 0) return 0; for (int32 r = 0; r < kRounds; ++r) { const double q = Has - n < .5 ? Load[r] : Load[r] * n / Has; Load[r] -= q; C->Tray[r] += q; } return n;
}
void FCityTruck::Spill(AWCField* F, const FVector2D& P)
{
	const double Has = In(); if (Has < 1) return; const int32 x = AWCField::IX(P.X), y = AWCField::IY(P.Y); for (int32 i = 0; i < 9; ++i) F->Pour(x + i % 3 - 1, y + i / 3 - 1, float(Has / 9)); F->Settle(x - 4, y - 4, x + 4, y + 4); for (double& v : Load) v = 0;
}
void FCityTruck::Show(float Dt, float Steer, float Spin, int32 Drums, int32 Crates, bool bTip)
{
	if (Built != Key()) Rebuild(); Arm = FMath::FInterpConstantTo(Arm, bLow ? 1.f : 0.f, Dt, 1.6f); Tip = FMath::FInterpConstantTo(Tip, bTip ? 24.f : 0.f, Dt, 16); if (!BedPin) return;
	BladePin->SetRelativeRotation(FRotator(Up * (1 - FMath::SmoothStep(0.f, 1.f, Arm)), 0, 0)); BedPin->SetRelativeRotation(FRotator(Tip, 0, 0)); if (Column) Column->SetRelativeRotation(FQuat(FRotator(-28.81, 0, 0)) * FQuat(FRotator(0, 0, Steer * 110)));
	for (int32 i = 0; i < Hubs.Num(); ++i) Hubs[i]->SetRelativeRotation(FQuat(FRotator(0, i < 2 ? Steer * 24 : 0, 0)) * FQuat(FRotator(Wheel == 4 ? 0 : FMath::Fmod(Spin, 360.f), 0, 0)) * FQuat(FRotator(0, i % 2 ? 180 : 0, 0)));
	auto See = [](UStaticMeshComponent* C, bool b) { if (C && C->IsVisible() != b) C->SetVisibility(b, true); }; if (Goods.Num() == 3) { See(Goods[0], Drums > 0); See(Goods[1], Crates > 0); See(Goods[2], Crates > 1); }
	// Three clumps of loose rounds that rise and spread as it fills.
	const float f = float(FMath::Clamp(In() / Most(), 0., 1.)), g = FMath::Sqrt(f), Deep = Bed == 0 ? 30 : Bed == 1 ? 34 : 58; static const FVector At[] = {FVector(4, -36, 0), FVector(-4, 36, 0), FVector(2, 0, 7)}; for (int32 i = 0; i < Mound.Num(); ++i) if (auto* C = Mound[i]) { See(C, f > (i == 2 ? .35f : .004f)); C->SetRelativeTransform(FTransform(FRotator(0, i * 90.f, 0), At[i] * FVector(g, g, 1) + FVector(58, 0, -2 + (Deep - 22) * f), FVector(.5f + .6f * g, .45f + (i == 2 ? .75f : .4f) * g, .3f + 1.15f * g))); }
}

void AWCCityMode::Haul(float Real)
{
	// Down the ramp, across the pile, shovel down, tray full, home, and into the sorter.
	static float At = 0, Tilt = 0, Hop = 0, LastP = 0, LastZ = 0, T0 = 0; static int32 K = 0, Pic = 0; static double Tray0 = 0, Got = 0; At += Real; auto* P = Player(); AWCCity* C = City; if (!P || At < 5) return; const FCityFrame& F = C->Frame(); auto& Q = P->Truck; P->HP = 100; C->HouseHP = C->HouseMax(); Mobs->Clear();
	auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { const FVector l = F.In(P->CartP); CityNote(FString::Printf(TEXT("TRUCK %s %s | truck %.0f %.0f %.0f pitch %.1f roll %.1f at %.0f cm/s, dock %.2f, %.0f of %.0f rounds, '%s' %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, l.X, l.Y, l.Z, P->Lean().X, P->Lean().Y, P->CartV, P->Dock, Q.In(), Q.Most(), *P->Prompt, *More)); };
	auto Cam = [&](const FVector& A, const FVector& B, float Fov = 60) { const FTransform T(FRotator(0, P->CartYaw, 0), P->CartP); bWatch = true; CineAt = T.TransformPosition(A); CineLook = (T.TransformPosition(B) - CineAt).Rotation(); CineFov = Fov; }; auto Next = [&] { ++K; T0 = At; }; const float S = At - T0; auto Once = [&](float t) { return S >= t && S - Real < t; }; auto Shot = [&](const TCHAR* N) { Snap(N); Pic = 4; }; if (Pic > 0) --Pic;
	if (K == 1 && S > .5f && !Pic) { Tilt = FMath::Max(Tilt, FMath::Abs(float(P->Lean().X) - LastP) / FMath::Max(Real, .008f)); Hop = FMath::Max(Hop, FMath::Abs(float(P->CartP.Z) - LastZ)); } LastP = float(P->Lean().X); LastZ = float(P->CartP.Z);
	switch (K)
	{
	case 0: P->Board(); P->Ghost.Reset(); Next(); break;
	case 1: if (Once(1.5f)) { Is(TEXT("at the wheel in the garage"), P->Where == ECityWhere::Cart && P->bDocked); Shot(TEXT("t_bay")); P->Ghost.Add(EKeys::W); } if (S > 2) Cam(FVector(180, -620, 190), FVector(0, 0, 70)); if (P->Dock > .62f && P->Dock < .62f + Real * .43f) Shot(TEXT("t_ramp")); if (!P->bDocked || S > 9) { Is(TEXT("rolls down the ramp"), !P->bDocked && Tilt < 125 && Hop < 6, FString::Printf(TEXT("fastest tilt %.0f deg/s, biggest step %.1f cm"), Tilt, Hop)); Next(); } break;
	case 2: Cam(FVector(430, -420, 230), FVector(0, 0, 90)); if (Once(1.2f)) P->Ghost.Reset(); if (Once(2.6f)) { P->Ghost.Add(EKeys::SpaceBar); } if (Once(3.6f)) Shot(TEXT("t_front")); if (S > 4) Cam(FVector(-470, 330, 260), FVector(0, 0, 90)); if (Once(5)) Shot(TEXT("t_back")); if (S > 5.4f) Cam(FVector(0, -620, 130), FVector(0, 0, 90)); if (Once(6)) { Shot(TEXT("t_side")); P->Ghost.Reset(); P->GhostTap.Add(EKeys::LeftMouseButton); Next(); } break;
	case 3: bWatch = false; if (Once(1)) { Is(TEXT("shovel comes down"), Q.Arm > .95f); P->Look(P->CartYaw, -12); P->Ghost.Add(EKeys::W); } if (Once(4)) Shot(TEXT("t_cab")); if (S > 4.5f && S < 8) Cam(FVector(620, -430, 260), FVector(60, 0, 90)); if (Once(6)) Shot(TEXT("t_dig")); if (S > 8) bWatch = false; if (S > 14) { Is(TEXT("the shovel fills the tray"), Q.In() > 300, FString::Printf(TEXT("dug %.0f"), Q.Dug)); Next(); } break;
	case 4: if (Q.In() >= Q.Most() - 1 || S > 40) { Is(TEXT("full, and says so"), Q.In() >= Q.Most() - 1 && P->Prompt.Contains(TEXT("full"))); P->Ghost.Reset(); P->Ghost.Add(EKeys::SpaceBar); P->GhostTap.Add(EKeys::LeftMouseButton); Next(); } break;
	case 5: Cam(FVector(-430, 260, 330), FVector(-60, 0, 90)); if (Once(2)) { Shot(TEXT("t_full")); Got = Q.In(); } if (S > 2.5f) { bWatch = false; P->Ghost.Reset(); const FVector O = F.Out(FVector(Ship::FootX() - 1500, 60, 0)); P->CartP = FVector(O.X, O.Y, Field->DriveAt(O.X, O.Y)); P->CartYaw = F.Yaw + 4; P->CartV = 0; P->Look(P->CartYaw, -6); for (double& v : C->Tray) v = 0; Tray0 = C->Sorted; P->Ghost.Add(EKeys::W); Next(); } break;
	case 6: if (Once(1)) Shot(TEXT("t_home")); if (P->bDocked) { P->Ghost.Reset(); if (P->Dock <= 0) { Is(TEXT("parks nose out"), FMath::Abs(FRotator::NormalizeAxis(P->CartYaw - F.Yaw - 180)) < 1); Next(); } } else if (S > 15) { Is(TEXT("parks nose out"), false); Next(); } break;
	case 7: Cam(FVector(-60, -270, 210), FVector(-150, 0, 100), 80); if (Once(1)) { Is(TEXT("the tray tips"), Q.Tip > 8 && Q.In() < Got); Shot(TEXT("t_tip")); } if (S > 5) { Is(TEXT("all of it goes to the sorter"), Q.In() < 1 && C->InTray() + C->Sorted - Tray0 > Got * .9, FString::Printf(TEXT("%.0f hauled, tray %.0f"), Got, C->InTray())); bWatch = false; P->GhostTap.Add(EKeys::E); Next(); } break;
	case 8: if (Once(1)) { Is(TEXT("back up the ladder"), P->Where == ECityWhere::Aboard); CityNote(FString::Printf(TEXT("TRUCK done"))); } break;
	}
}
