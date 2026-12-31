#include "City/CityTruck.h"
#include "City/CityCrawler.h"
#include "City/CityMode.h"
#include "City/CityPlayer.h"
#include "City/CityMobs.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
#include "Components/StaticMeshComponent.h"
using namespace wc;

// Speed and nimbleness; how much of a bite gets in; power and pull; rounds and salvage it holds; what soft ground leaves of the speed, and grip; how greedily it digs and how wide.
#define T_(x) TEXT(x)
const FTruckPart FCityTruck::Frames[3] = {{T_("TK_Frame_Tube"), T_("Tube frame"), 1000, 1, 520, 0, 0, false, T_("Bent pipe. Light, and turns like it")}, {T_("TK_Frame_Rail"), T_("Rail frame"), 1000, .9f, 660, 30, 240, false, T_("Longer. Rides better and takes more of a beating")}, {T_("TK_Frame_Tandem"), T_("Tandem frame"), 1000, .78f, 860, 60, 700, false, T_("Six wheels under it. Nothing you can carry bothers it")}};
const FTruckPart FCityTruck::Cabs[3] = {{T_("TK_Cab_Cage"), T_("Roll cage"), .5f, 0, 120, 0, 0, false, T_("Fine views. Half of every bite is for you")}, {T_("TK_Cab_Deck"), T_("Wheelhouse"), .25f, 0, 230, 34, 320, false, T_("Glass on four sides. They have to knock first")}, {T_("TK_Cab_Plate"), T_("Plated cab"), .08f, 0, 380, 0, 0, true, T_("A safe with a windshield. Not for sale anywhere")}};
const FTruckPart FCityTruck::Motors[3] = {{T_("TK_Motor_Open"), T_("Open motor"), 1, 640, 180, 0, 0, false, T_("It runs. You can watch it do so")}, {T_("TK_Motor_Cassette"), T_("Cassette motor"), 1.35f, 760, 210, 40, 380, false, T_("A third more of everything, in a box")}, {T_("TK_Motor_Heavy"), T_("Heavy motor"), 1.8f, 980, 320, 0, 0, true, T_("Came out of something larger")}};
const FTruckPart FCityTruck::Beds[4] = {{T_("TK_Bed_Tray"), T_("Tray"), 1500, 90, 110, 0, 0, false, T_("Flat, with edges")}, {T_("TK_Bed_Cage"), T_("Cage"), 1800, 260, 140, 22, 180, false, T_("For salvage. Holds three times what the tray does")}, {T_("TK_Bed_Hopper"), T_("Tipping hopper"), 4200, 110, 230, 44, 420, false, T_("For ammunition. A good deal of ammunition")}, {T_("TK_Bed_Skip"), T_("Skip"), 3000, 200, 270, 52, 520, false, T_("Some of both")}};
const FTruckPart FCityTruck::Tyres[5] = {{T_("TK_Wheel_Balloon"), T_("Balloon tyres"), .7f, 1, 80, 0, 0, false, T_("Float a little on loose rounds")}, {T_("TK_Wheel_Road"), T_("Road tyres"), .5f, 1.08f, 70, 14, 90, false, T_("Quick on the road. Hopeless off it")}, {T_("TK_Wheel_Block"), T_("Block tyres"), .76f, 1, 120, 20, 160, false, T_("Brass does not worry them")}, {T_("TK_Wheel_Rib"), T_("Rib tyres"), .66f, 1.22f, 100, 18, 140, false, T_("Go where they are pointed")}, {T_("TK_Track"), T_("Crawlers"), .97f, 1.1f, 300, 0, 0, true, T_("Deep ammunition is a road to these. Climbs half as steep again")}};
const FTruckPart FCityTruck::Blades[2] = {{T_("TK_Blade_Shovel"), T_("Shovel"), .22f, 45, 60, 0, 0, false, T_("A metre and a bit across")}, {T_("TK_Blade_Split"), T_("Split blade"), .24f, 84, 140, 38, 340, false, T_("Two metres across. Fills a hopper in one pass")}};
const FTruckPart FCityTruck::More[Extras] = {{T_("TK_Winch"), T_("Winch"), 0, 0, 40, 16, 120, false, T_("Up steeper banks. A wreck comes home for nothing")}, {T_("TK_LampBar"), T_("Lamp bar"), 0, 0, 12, 8, 90, false, T_("Shows from the driver's seat what has not been searched")}, {T_("TK_RoofRack"), T_("Roof rack"), 0, 0, 24, 12, 80, false, T_("One more crate and eighty more salvage")}, {T_("TK_CanRack"), T_("Can rack"), 0, 0, 30, 14, 110, false, T_("Carries two drums of fuel")}, {T_("TK_Snorkel"), T_("Snorkel"), 0, 0, 14, 12, 100, false, T_("Breathes above the brass. Quicker where it is deep")}, {T_("TK_Skirts"), T_("Skirts"), 0, 0, 90, 26, 160, false, T_("A quarter off every knock")}, {T_("TK_Bumper"), T_("Buffer"), 0, 0, 50, 18, 120, false, T_("Driving through people costs half as much")}, {T_("TK_CabMantlet"), T_("Armour set"), 0, 0, 260, 0, 0, true, T_("Brow, hub shields and high sides. A third off every knock")}, {T_("TK_GunRing"), T_("Roof gun"), 0, 0, 60, 0, 0, true, T_("7.62, out of whatever is in the tray. Looks after the truck while you are indoors")}};
#undef T_
const FTruckPart& FCityTruck::Part(int32 s, int32 i) { const FTruckPart* Q[] = {Frames, Cabs, Motors, Beds, Tyres, Blades}; return Q[s][i]; }
const FTruckPart FCityTruck::Rare[12] = {{TEXT(""), TEXT("Compound gearing"), 0, 0, 0, 0, 0, true, TEXT("The ship runs a fifth faster. It came out of something that never stopped")}, {TEXT(""), TEXT("Fireman's economy"), 0, 0, 0, 0, 0, true, TEXT("The ship burns a quarter less. Written on a card, in capitals")}, {TEXT(""), TEXT("Dredger teeth"), 0, 0, 0, 0, 0, true, TEXT("The scoops swallow a third more. They were for mud")}, {TEXT(""), TEXT("Ballast tank"), 0, 0, 0, 0, 0, true, TEXT("Two more kilometres of fuel. It still smells of harbour")}, {TEXT(""), TEXT("Escalator motor"), 0, 0, 0, 0, 0, true, TEXT("The sorter runs a third faster. Please hold the handrail")}, {TEXT(""), TEXT("Second till"), 0, 0, 0, 0, 0, true, TEXT("The courier pays a fifth more. Nobody has asked why there are two")}, {TEXT(""), TEXT("Autothrottle"), 0, 0, 0, 0, 0, true, TEXT("The ship turns and reverses half as fast again. It used to do this at nine hundred kilometres an hour")}, {TEXT(""), TEXT("Approach radar"), 0, 0, 0, 0, 0, true, TEXT("Every place in the country goes on the map. Some of them are even still there")}, {TEXT(""), TEXT("Blast plate"), 0, 0, 0, 0, 0, true, TEXT("Armour and control house, two fifths tougher. Tested once, successfully")}, {TEXT(""), TEXT("Range table"), 0, 0, 0, 0, 0, true, TEXT("Turrets hit a quarter harder. It turns out somebody had worked it all out")}, {TEXT(""), TEXT("Standby battery"), 0, 0, 0, 0, 0, true, TEXT("The drone flies twice as long. It was for the lights, in an emergency")}, {TEXT(""), TEXT("Thrust bearing"), 0, 0, 0, 0, 0, true, TEXT("The ship makes a third less noise. Four hundred tonnes used to sit on this")}};
int32 FCityTruck::Kinds(int32 s) { static const int32 N[] = {3, 3, 3, 4, 5, 2}; return N[s]; }
const TCHAR* FCityTruck::ShelfName(int32 s) { static const TCHAR* const N[] = {TEXT("Frame"), TEXT("Cab"), TEXT("Motor"), TEXT("Bed"), TEXT("Wheels"), TEXT("Shovel")}; return N[s]; }
float FCityTruck::Mass() const { float m = 0; for (int32 s = 0; s < Shelves; ++s) m += Part(s, On(s)).Mass; for (int32 x = 0; x < Extras; ++x) if (Fit >> x & 1) m += More[x].Mass; return m; }
float FCityTruck::Top() const { const float w = (Mass() + float(In()) * .08f + float(Weighs()) * .5f) / 1070; return 1000 * FMath::Clamp(FMath::Pow(Motors[Motor].A / (.35f + .65f * w), .62f), .55f, 1.6f) * (Wheel == 1 ? 1.12f : Wheel == 4 ? .84f : 1.f); }
float FCityTruck::Guard() const { float g = Frame == 0 ? 1.f : Frame == 1 ? .82f : .68f; if (Got(Skirts)) g *= .75f; if (Got(Plates)) g *= .66f; return g; }

void FCityTruck::Build(AActor* Owner, USceneComponent* Root) { Mine = Owner; Hang = Root; Rebuild(); }
void FCityTruck::Rebuild()
{
	if (!Mine) return; Built = Key(); for (auto* C : Parts) if (C) C->DestroyComponent(); for (auto* C : Hubs) if (C) C->DestroyComponent(); for (auto* C : {BedPin, BladePin}) if (C) C->DestroyComponent(); Parts.Reset(); Hubs.Reset(); Goods.Reset(); Mound.Reset();
	auto Pin = [&](USceneComponent* To, const FVector& At) { auto* C = NewObject<USceneComponent>(Mine); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(To); C->SetRelativeLocation(At); C->RegisterComponent(); return C; };
	auto Add = [&](USceneComponent* To, const TCHAR* M, const FTransform& T) { UStaticMeshComponent* C = WCA::Mesh(M) ? WCA::AddMesh(Mine, To, M, T) : nullptr; if (C) Parts.Add(C); return C; };
	Add(Hang, Frames[Frame].Mesh, FTransform::Identity); Add(Hang, Cabs[Cab].Mesh, FTransform(FVector(100, 0, 79))); if (Cab) Add(Hang, *(FString(Cabs[Cab].Mesh) + TEXT("_Glass")), FTransform(FVector(100, 0, 79))); Add(Hang, Motors[Motor].Mesh, FTransform(FVector(-6, 0, 49)));
	BedPin = Pin(Hang, FVector(-176, 0, 88)); Add(BedPin, Beds[Bed].Mesh, FTransform::Identity); Add(Hang, Blade ? TEXT("TK_Lift_Split") : TEXT("TK_Lift_Shovel"), FTransform(FVector(166, 0, 42))); BladePin = Pin(Hang, FVector(195, 0, 46)); Add(BladePin, Blades[Blade].Mesh, FTransform::Identity);
	Column = Add(Hang, TEXT("TK_Steer"), FTransform(FRotator(-28.81, 0, 0), FVector(114, -31, 119.4)));
	TArray<float> Ax = {FrontX(), BackX()}; if (Frame == 2) Ax.Add(-99); for (float X : Ax) for (int32 s : {-1, 1}) { auto* H = Pin(Hang, FVector(X, s * Gauge, WheelR)); Hubs.Add(H); Add(H, Tyres[Wheel].Mesh, FTransform::Identity); }
	Goods = {Add(BedPin, TEXT("Fuel_Drum"), FTransform(FVector(62, -44, 0))), Add(BedPin, TEXT("Parts_Crate"), FTransform(FRotator(0, 90, 0), FVector(58, 36, 0))), Add(BedPin, TEXT("Parts_Crate"), FTransform(FRotator(0, 90, 0), FVector(58, 36, 60)))};
	static const FVector XAt[Extras] = {FVector(166, 0, 70), FVector(163, 0, 116), FVector(94, 0, 200), FVector(-9, 0, 126), FVector(29, -50, 104.5), FVector(0, 0, 40), FVector(166, 0, 49), FVector(100, 0, 79), FVector(94, 0, 200)}; GunPin = GunTip = nullptr;
	for (int32 x = 0; x < Extras; ++x) if ((Fit >> x & 1) && x != Gun) Add(Hang, More[x].Mesh, FTransform(XAt[x])); if (Got(Lamps)) Add(Hang, TEXT("TK_LampBar_Lens"), FTransform(XAt[Lamps])); if (Got(Plates)) { Add(BedPin, TEXT("TK_BedFort"), FTransform::Identity); for (float X : Ax) for (int32 q : {-1, 1}) Add(Hang, TEXT("TK_WheelShield"), FTransform(FRotator(0, q > 0 ? 180 : 0, 0), FVector(X, q * Gauge, WheelR))); }
	if (Got(Gun)) { GunPin = Pin(Hang, XAt[Gun]); Hubs.Add(GunPin); Add(GunPin, TEXT("TK_GunRing"), FTransform::Identity); Add(GunPin, TEXT("Auto_Base"), FTransform(FVector(0, 0, 3))); Add(GunPin, TEXT("Auto_Yoke"), FTransform(FVector(0, 0, 3))); GunTip = Pin(GunPin, FVector(0, 0, 33)); Hubs.Add(GunTip); Add(GunTip, TEXT("Auto_762"), FTransform::Identity); }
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
	for (int32 i = 0, w = Frame == 2 ? 6 : 4; i < FMath::Min(w, Hubs.Num()); ++i) Hubs[i]->SetRelativeRotation(FQuat(FRotator(0, i < 2 ? Steer * 24 : 0, 0)) * FQuat(FRotator(Wheel == 4 ? 0 : FMath::Fmod(Spin, 360.f), 0, 0)) * FQuat(FRotator(0, i % 2 ? 180 : 0, 0)));
	auto See = [](UStaticMeshComponent* C, bool b) { if (C && C->IsVisible() != b) C->SetVisibility(b, true); }; if (Goods.Num() == 3) { See(Goods[0], Drums > 0); See(Goods[1], Crates > 0); See(Goods[2], Crates > 1); }
	// Three clumps of loose rounds that rise and spread as it fills.
	const float f = float(FMath::Clamp(In() / Most(), 0., 1.)), g = FMath::Sqrt(f), Deep = Bed == 0 ? 30 : Bed == 1 ? 34 : 58; static const FVector At[] = {FVector(4, -36, 0), FVector(-4, 36, 0), FVector(2, 0, 7)}; for (int32 i = 0; i < Mound.Num(); ++i) if (auto* C = Mound[i]) { See(C, f > (i == 2 ? .35f : .004f)); C->SetRelativeTransform(FTransform(FRotator(0, i * 90.f, 0), At[i] * FVector(g, g, 1) + FVector(58, 0, -2 + (Deep - 22) * f), FVector(.5f + .6f * g, .45f + (i == 2 ? .75f : .4f) * g, .3f + 1.15f * g))); }
}

void FCityTruck::Shoot(float Dt, AWCCityMode* GM, const FTransform& At, bool bHold)
{
	ShotIn = FMath::Max(ShotIn - Dt, -Dt); if (!GunPin || !GunTip || bWreck || bHold) return; const int32 r = int32(Round::R762); if (GunMag < 40 && Load[r] >= 1) { const int32 n = FMath::Min(120 - GunMag, FMath::FloorToInt32(Load[r])); GunMag += n; Load[r] -= n; }
	const FVector Eye = At.TransformPosition(FVector(94, 0, 236)); const int32 t = GunMag > 0 ? GM->Mobs->Find(Eye, 4200, .37f, [&](const FVector& Q) { FVector E; return !GM->Field->Trace(Eye, (Q - Eye).GetSafeNormal(), float(FVector::Dist(Q, Eye)) - 60, E); }) : -1;
	const FVector D = t >= 0 ? At.InverseTransformVectorNoScale(GM->Mobs->Chest(t) - Eye) : FVector(1, 0, 0); const float Want = float(D.Rotation().Yaw); GunYaw = FMath::FixedTurn(GunYaw, Want, 240 * Dt); GunPin->SetRelativeRotation(FRotator(0, GunYaw, 0)); GunTip->SetRelativeRotation(FRotator(t >= 0 ? FMath::Clamp(float(D.Rotation().Pitch), -8.f, 25.f) : 0, 0, 0));
	if (t < 0 || FMath::Abs(FMath::FindDeltaAngleDegrees(GunYaw, Want)) > 5 || ShotIn > 0) return; ShotIn += .16f; --GunMag; ++Shots; const FVector A = ((GM->Mobs->Chest(t) - Eye).GetSafeNormal() + FMath::VRand() * .012f).GetSafeNormal(), Mz = Eye + A * 74; TArray<FCityHit> Hs; GM->Mobs->HitRay(Eye, A, 2, 34, Hs, 8);
	for (auto& h : Hs) GM->Fx->Blood(h.Point, A); GM->Fx->Tracer(Mz, Hs.Num() ? Hs.Last().Point : Eye + A * 4200, FLinearColor(1, .7f, .35f), 2.2f); GM->Fx->Flash(Mz, A, .5f, true); GM->Fx->Play(TEXT("Rifle_556"), 4, Mz, .5f, .05f, 8000);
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
