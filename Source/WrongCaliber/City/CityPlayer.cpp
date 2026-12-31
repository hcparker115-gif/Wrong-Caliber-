#include "City/CityPlayer.h"
#include "City/CityPlaces.h"
#include "City/CityLand.h"
#include "City/CityRigs.h"
#include "Framework/Application/SlateApplication.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "Game/WCFx.h"
#include "Game/WCPlayer.h"
#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/ConfigCacheIni.h"
using namespace wc;

struct FCityLook { const TCHAR* Name; float Muzzle, Sight, Travel; bool bShort; };
static const FCityLook GHands[3][kHandTiers] = {
	{{TEXT("H556_1"), 60.6f, 6.5f, 3.5f, false}, {TEXT("H556_2"), 50.1f, 6.0f, 3.5f, false}, {TEXT("H556_3"), 55.7f, 6.0f, 3.5f, false}, {TEXT("H556_4"), 71.2f, 6.0f, 3.5f, false}},
	{{TEXT("H9_1"), 15.0f, 2.0f, 4.0f, true}, {TEXT("H9_2"), 20.35f, 2.0f, 4.0f, false}, {TEXT("H9_3"), 35.35f, 3.9f, 4.0f, false}, {TEXT("H9_4"), 37.3f, 4.4f, 4.0f, false}},
	{{TEXT("H12_1"), 64.2f, 2.7f, 0.0f, false}, {TEXT("H12_2"), 65.0f, 3.5f, 6.0f, false}, {TEXT("H12_3"), 70.4f, 3.5f, 3.5f, false}, {TEXT("H12_4"), 67.0f, 6.0f, 3.5f, false}}};
static FVector GBayAt() { return FVector(-860 - Ship::Sx, 0, 92); } static FVector GSillAt() { return FVector(-1130 - Ship::Sx, 0, 92); } static FVector GHatchAt() { return FVector(Ship::HatchX, 0, 420); } static constexpr float GEye = 164; static FVector GFootAt() { return FVector(Ship::FootX(), 0, 0); }
static float Norm(float A) { return FRotator::NormalizeAxis(A); }
static const FLinearColor CWarn(1, .5f, .3f), CPlain(.86f, .82f, .72f);

AWCCityPlayer::AWCCityPlayer()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera")); Camera->SetupAttachment(RootComponent); Camera->SetFieldOfView(85);
}
void AWCCityPlayer::BeginPlay()
{
	Super::BeginPlay(); Rng.Initialize(3); GM = AWCCityMode::Get(this);
	GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("MouseSpeed"), AWCPlayer::Sensitivity, GGameUserSettingsIni); GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Fov"), AWCPlayer::Fov, GGameUserSettingsIni); GConfig->GetBool(TEXT("WrongCaliber"), TEXT("Invert"), AWCPlayer::bInvert, GGameUserSettingsIni);
	auto Node = [&](USceneComponent* Pa) { USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(Pa); C->RegisterComponent(); return C; };
	HandNode = Node(Camera); HandSlide = Node(HandNode); HandMag = Node(HandNode); Pail = WCA::AddMesh(this, Camera, TEXT("Bucket"), FTransform(FVector(52, 0, -90))); auto* Bail = WCA::AddMesh(this, Pail, TEXT("Bucket_Handle"), FTransform(FVector(0, 0, 22.2))); auto* Glove = WCA::AddMesh(this, Bail, TEXT("Hand_Bucket"), FTransform::Identity); for (auto* C : {Pail.Get(), Bail, Glove}) C->SetCastShadow(false);
	for (int32 k = 0; k < 5; ++k) { auto* C = WCA::AddInstanced(this, Pail, WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(AWCCity::BinRound(k))), false, false); TArray<FTransform> T; for (int32 i = 0; i < 70; ++i) { const float a = Rng.FRandRange(0.f, 6.28f), d = FMath::Sqrt(Rng.FRand()) * 10.5f; T.Add(FTransform(FRotator(Rng.FRandRange(-40.f, 40.f), Rng.FRandRange(0.f, 360.f), 0), FVector(FMath::Cos(a) * d, FMath::Sin(a) * d, 19 + Rng.FRandRange(-2.f, 2.5f)), FVector(1.35f))); } C->AddInstances(T, false, false, false); PailSets.Add(C); }

	CartActor = GetWorld()->SpawnActor<AActor>(); auto* R = NewObject<USceneComponent>(CartActor); R->SetMobility(EComponentMobility::Movable); CartActor->SetRootComponent(R); R->RegisterComponent();
	Truck.Build(CartActor, R);
}

void AWCCityPlayer::Start() { Rung = -1; if (!GM) GM = AWCCityMode::Get(this); Where = ECityWhere::Aboard; L = FVector(-60, -640, 420); LastYaw = GM->City->Frame().Yaw; Look(160, -4); HP = 100; Mag = Hand().magazine; Pocket = PocketMax(); HandShown = -1; bShop = bPlan = bBuild = bPaint = bMap = false; Open = Panel = 0; SyncCursor(); }
bool AWCCityPlayer::Down(const FKey& K) const { auto* PC = Cast<APlayerController>(GetController()); return Ghost.Contains(K) || (PC && PC->IsInputKeyDown(K)); }
bool AWCCityPlayer::Pressed(const FKey& K) const { auto* PC = Cast<APlayerController>(GetController()); return GhostTap.Contains(K) || (PC && PC->WasInputKeyJustPressed(K)); }
void AWCCityPlayer::SyncCursor() { if (!GM) GM = AWCCityMode::Get(this); auto* PC = Cast<APlayerController>(GetController()); if (!PC) return; const bool b = bShop || GM->Page != ECityPage::None; PC->bShowMouseCursor = b; if (b) { PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)); if (FSlateApplication::IsInitialized()) FSlateApplication::Get().ReleaseAllPointerCapture(); /* or the first click is swallowed */ } else PC->SetInputMode(FInputModeGameOnly()); }
void AWCCityPlayer::SetShop(bool b) { bShop = b; if (b) { SetPlan(false); SetBuild(false); } SyncCursor(); }
float AWCCityPlayer::Yaw() const { return GetController() ? float(GetController()->GetControlRotation().Yaw) : 0; }
void AWCCityPlayer::Look(float Y, float Pi) { if (GetController()) GetController()->SetControlRotation(FRotator(Pi, Y, 0)); }
FVector AWCCityPlayer::Feet() const { const FCityFrame& F = GM->City->Frame(); return Rides() ? F.Out(L) : Where == ECityWhere::Cart ? CartP : P; }
const HandDef& AWCCityPlayer::Hand() const { return kHandDefs[GM->City->Caliber][FMath::Min(GM->City->Level[4], kHandTiers - 1)]; }
Round AWCCityPlayer::Mine() const { return HandRound(GM->City->Caliber); }
void AWCCityPlayer::Refill() { double& B = GM->City->Bins[int(Mine())]; const int32 n = FMath::Min(PocketMax() - Pocket, FMath::FloorToInt32(B)); if (n > 0) { Pocket += n; B -= n; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .3f, .5f, 1200); } }
void AWCCityPlayer::Hurt(float D, const FVector& From)
{
	if (GM->Page != ECityPage::None || Fade > .3f) return; if (Where == ECityWhere::Cart && !bDocked) { Truck.HP -= D * .6f * Truck.Guard(); D *= FCityTruck::Cabs[Truck.Cab].A; } HP -= D * (1 - Wear.Sum(FCityKit::Tough)); HurtAt = GetWorld()->GetTimeSeconds(); HurtFrom = From; Kick += .8f; GM->Fx->Play(TEXT("Impact_Flesh"), 5, Feet(), .5f, .1f, 1500); if (HP <= 0) { GM->Announce(TEXT("CARRIED HOME"), TEXT("The winch does not ask questions")); Home(true); }
}
void AWCCityPlayer::Splice()
{
	const FCityFrame& F = GM->City->Frame(); if (bBuild) SetBuild(false); if (Rung >= 0) { Rung = -1; if (Where == ECityWhere::Aboard) L.Z = 420; } Fade = 1.5f; Jolt(); if (Rides()) L = FVector(Ship::Moved(FVector2D(L)), L.Z + 4);
	if (!bDocked) { FVector l = F.In(CartP); if (FMath::Abs(l.X) < Ship::HalfL + 160 && FMath::Abs(l.Y) < Ship::HalfW + 160) { l.Y = (l.Y > 0 ? 1 : -1) * (Ship::HalfW + 420); CartP = F.Out(l); } }
}
void AWCCityPlayer::Home(bool b)
{
	// The winch brings back whoever is on the end of it, and the cart. Cargo stays where it fell: that trip has to be driven.
	if (b && !Rides()) GM->Drop(Where == ECityWhere::Cart ? CartP - FRotator(0, CartYaw, 0).Vector() * 330 : Feet(), Wear.Steel, Wear.Drives, Wear.Finds); if (Truck.bWreck && !bDocked && Where == ECityWhere::Aboard && !Truck.Got(FCityTruck::Winch)) GM->City->Money -= FMath::Min(120., GM->City->Money); const bool bLeave = Truck.bWreck && !bDocked && Where == ECityWhere::Ground; if (Cargo.Num() && !bLeave) { GM->GiveBack(Cargo, Where == ECityWhere::Cart ? CartP : Feet()); Cargo.Reset(); } if (!bDocked && !bLeave) { Truck.Spill(GM->Field, FVector2D(CartP)); GM->Drop(CartP, Truck.Steel, Truck.Drives, Truck.Finds); } Truck.bLow = false; Rung = -1; bDocked = !bLeave; Truck.bWreck = bLeave; if (!bLeave) Truck.HP = FMath::Max(Truck.HP, 35.f); Dock = 0; CartV = 0; Where = ECityWhere::Aboard; L = GHatchAt() + FVector(0, 0, 4); bAir = false; VZ = 0; HP = b ? 65 : HP; Fade = 1; Winch = 0; bPlan = bBuild = bMap = false; Look(GM->City->Frame().Yaw, -5); BoxN = 0; Mag = FMath::Max(Mag, Hand().magazine / 2); if (Pocket < Hand().magazine) Pocket = Hand().magazine;
}

// ---------------------------------------------------------------- footing
float AWCCityPlayer::FloorAt(const FVector& Q) const
{
	const AWCCity* C = GM->City; const float DZ = C->Body().DeckZ; if (Q.Z > DZ + 60 && C->OnTub(FVector2D(Q), 184)) { float Up = AWCCity::TubTop; for (auto& T : C->Things) if (const float Hi = C->Lift(T) + kCityThings[int(T.Kind)].High; C->Lift(T) > 0 && Q.Z - DZ > Hi - 28 && CityOverlap({FVector2D(Q), FVector2D(20, 20), T.Yaw}, C->Foot(T))) Up = Hi; return DZ + Up; } if (Q.Z > DZ - 70) { if (Ship::OnPad(FVector2D(Q))) return DZ + 8; if (FMath::Abs(Q.X) <= Ship::HalfL && FMath::Abs(Q.Y) <= Ship::HalfW)
		{
			// Whatever stops you walking through it also holds you up when you land on it.
			float Up = C->Line.Top(FVector2D(Q)); const float At = Q.Z - DZ; if (At > 50) { for (auto& T : C->Things) if (const float Hi = kCityThings[int(T.Kind)].High; !T.Is(ECityThing::Pad) && Hi > Up && At > Hi - 28 && CityOverlap({FVector2D(Q), FVector2D(20, 20), T.Yaw}, C->Foot(T))) Up = Hi; for (auto& X : C->Fixed) if (X.High > Up && At > X.High - 28 && CityOverlap({FVector2D(Q), FVector2D(20, 20), X.Yaw}, X)) Up = X.High; if (At > FCityTower::Walk - 28 && C->Tower.OnFloor(FVector2D(Q))) Up = FMath::Max(Up, FCityTower::Walk); if (At > FCityUpstairs::Walk - 28 && C->Attic.OnFloor(FVector2D(Q))) Up = FMath::Max(Up, FCityUpstairs::Walk); }
			return DZ + Up;
		} }
	if (Ship::InBay(Q)) return Ship::BayZ;
	if (Ship::OnRamp(Q) && RampT < .3f) { const float Z = FMath::Lerp(Ship::BayZ, 0.f, float(-Ship::HalfL - Q.X) / Ship::RampRun); const FVector W = C->Frame().Out(Q); if (Q.Z > Z - 60) return FMath::Max(Z, GM->Field->DriveAt(W.X, W.Y)); }
	const FVector W = GM->City->Frame().Out(Q); return Gnd(W);
}
float AWCCityPlayer::Gnd(const FVector& W, float Step) const { return FMath::Max(GM->Field->DriveAt(W.X, W.Y), CityPlaces::Floor(W, Step, Step < 56 ? 14 : 0)); }
void AWCCityPlayer::StepOut(float Off)
{
	// Whichever side has room to open a door. Failing that, over the roof.
	const FVector Fw = FRotator(0, CartYaw, 0).Vector(), Rt(-Fw.Y, Fw.X, 0); P = CartP + FVector(0, 0, 210); for (const FVector& D : {Rt * -Off, Rt * Off, Fw * -(Off + 150), Fw * (Off + 190)}) { FVector Q = CartP + D; Q.Z = Gnd(Q, 80); if (CityPlaces::Stops(Q, 54, 175, 28)) continue; P = Q; break; }
}
bool AWCCityPlayer::Hits(const FVector2D& Q, float Z) const
{
	const float DZ = GM->City->Body().DeckZ; if (Z > DZ - 40) { for (auto& T : GM->City->Things) if (!T.Is(ECityThing::Pad) && Z < DZ + kCityThings[int(T.Kind)].High + GM->City->Lift(T) - 10 && CityOverlap({Q, FVector2D(27, 27), T.Yaw}, GM->City->Foot(T))) return true; if (const int32 i = FCityLine::At(Q); Z < DZ + 120 && GM->City->Line.Is(i) && GM->City->Line.C[i].bPicker) return true; for (auto& X : GM->City->Fixed) if (Z < DZ + X.High - 10 && CityOverlap({Q, FVector2D(24, 24), X.Yaw}, X)) return true; if (GM->City->Post(Q, Z - DZ)) return true; }
	else if (FMath::Abs(Q.X) < Ship::HalfL + 28 && FMath::Abs(Q.Y) < Ship::HalfW + 28 && Z < DZ - 60) return !(Q.X < Ship::BayBack - 28 && FMath::Abs(Q.Y) < Ship::BayHalf - 26 && Z > Ship::BayZ - 55 && (Q.X > -Ship::HalfL || RampT < .3f)) || (bDocked && Where == ECityWhere::Aboard && Q.X > GBayAt().X - 265 && Q.X < GBayAt().X + 262 && FMath::Abs(Q.Y) < 122);
	return false;
}

void AWCCityPlayer::Grab(int32 k) { Rung = k; bClimbUp = GM->City->Ladders[k].bUp ? L.Z < GM->City->Body().DeckZ + 160 : Where == ECityWhere::Ground; bOnRung = false; Act = .25f; }
void AWCCityPlayer::Climb(float Dt)
{
	// The ladder comes down first, then the climb. It folds itself away the moment nobody is on it.
	const FCityFrame& F = GM->City->Frame(); auto& A = GM->City->Ladders[Rung]; A.Hold = .15f; if (A.T < .97f && !bOnRung) return; const float DZ = GM->City->Body().DeckZ + A.Base; const FVector W = F.Out(A.Foot(0)); const float Gz = A.bUp ? GM->City->Body().DeckZ : GM->Field->DriveAt(W.X, W.Y);
	if (!bOnRung) { bOnRung = true; Where = ECityWhere::Aboard; L = A.Foot(bClimbUp ? Gz + 4 : DZ - 12); bAir = false; VZ = 0; } if (Down(EKeys::W)) bClimbUp = true; if (Down(EKeys::S)) bClimbUp = false; const float V = Down(EKeys::LeftShift) ? 340 : 250; L = A.Foot(L.Z + (bClimbUp ? V : -V) * Dt); StepDist += V * Dt; if (StepDist > 62) { StepDist = 0; GM->Fx->Play(TEXT("Footstep_Concrete"), 6, Feet(), .16f, .12f, 1200); }
	Prompt = bClimbUp ? TEXT("[S] Down     [Space] Let go") : TEXT("[W] Up     [Space] Let go"); PromptColor = CPlain; const bool bDrop = Pressed(EKeys::SpaceBar);
	if (L.Z >= DZ) { L = A.Top(DZ); Rung = -1; } else if (A.bUp && (L.Z <= Gz + 3 || bDrop)) { L.Z = FMath::Max(float(L.Z), Gz); bAir = bDrop; VZ = 0; Rung = -1; } else if (L.Z <= Gz + 3 || bDrop) { P = F.Out(A.Foot(FMath::Max(float(L.Z), Gz))); const FVector2D O = CityTurn(A.Dir, F.Yaw) * 34; P.X += O.X; P.Y += O.Y; Where = ECityWhere::Ground; bAir = bDrop; VZ = 0; bBuild = false; Rung = -1; } Act = .25f;
}
void AWCCityPlayer::Walk(float Dt)
{
	const FCityFrame& F = GM->City->Frame(); const bool bRun = Down(EKeys::LeftShift) && !Down(EKeys::LeftMouseButton) && !Down(EKeys::RightMouseButton) && BoxN == 0; const float X = float(Down(EKeys::W)) - float(Down(EKeys::S)), Y = float(Down(EKeys::D)) - float(Down(EKeys::A));
	const bool bOn = Where == ECityWhere::Aboard; const float YawL = bOn ? Yaw() - F.Yaw : Yaw(); const FVector2D Dir = bShop ? FVector2D::ZeroVector : CityTurn(FVector2D(X, Y).GetSafeNormal(), YawL); FVector Q = bOn ? L : P; const float Sink = bOn ? 1.f : FMath::GetMappedRangeValueClamped(FVector2f(30, 140), FVector2f(1, .72f), GM->Field->HeightAt(P.X, P.Y)), V = (bRun ? 820 : BoxN > 0 ? 430 : 540) * (1 + Wear.Sum(FCityKit::Run)) * (1 - (1 - Sink) * FMath::Max(0.f, 1 - Wear.Sum(FCityKit::Wade)));
	const FVector2D Mv = Dir * V * Dt; auto Blocked = [&](const FVector2D& N)
	{
		const FVector2D l = bOn ? N : FVector2D(F.In(FVector(N, 0))); if (Hits(l, Q.Z) && !Hits(bOn ? FVector2D(Q) : FVector2D(F.In(Q)), Q.Z)) return true; if (bOn && GM->City->Tower.Stops(FVector2D(Q), N, Q.Z - GM->City->Body().DeckZ)) return true; if (bOn && GM->City->Attic.Stops(FVector2D(Q), N, Q.Z - GM->City->Body().DeckZ)) return true; if (!bOn && GM->City->Train.Hits(N, Q.Z) && !GM->City->Train.Hits(FVector2D(Q), Q.Z)) return true; const FVector W = bOn ? F.Out(FVector(N, Q.Z)) : FVector(N, Q.Z); if (!bOn || (Q.Z < 380 && !Ship::InBay(Q))) { for (auto& B : GM->City->Walls()) if (!B.bHollow && CityOverlap({FVector2D(W), FVector2D(28, 28), 0}, B)) return true; if (CityPlaces::Stops(W, 54, 175, 28) && !CityPlaces::Stops(bOn ? F.Out(Q) : Q, 54, 175, 28)) return true; }
		if (bOn && Q.Z > 380 && Q.Z < GM->City->Body().DeckZ + 122 && !(Q.Z > GM->City->Body().DeckZ + 74 && GM->City->OnTub(FVector2D(Q), 184)) && GM->City->Fenced(FVector2D(Q), N)) return true;
		const FVector lq = bOn ? FVector(N, Q.Z) : F.In(FVector(N, Q.Z)); return FloorAt(lq) > Q.Z + 54 || !CityLand::Open(FVector2D(W), 3000);
	};
	// Standing on a moving belt is a way to travel.
	if (bOn && !bAir) if (const int32 i = FCityLine::At(FVector2D(Q)); GM->City->Line.Top(FVector2D(Q)) > 0 && Q.Z > 455) { const FVector2D To = FVector2D(Q) + FCityLine::Dir(GM->City->Line.C[i].Out) * 100 * Dt; if (!Blocked(To)) { Q.X = To.X; Q.Y = To.Y; } }
	/* in short steps, so a slow frame is not a way through a railing */ const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Mv.Size() / 18), 1, 40); const FVector2D St = Mv / Steps; if (!Mv.IsNearlyZero()) for (int32 i = 0; i < Steps; ++i) { if (!Blocked(FVector2D(Q) + St)) { Q.X += St.X; Q.Y += St.Y; } else if (!Blocked(FVector2D(Q.X + St.X, Q.Y))) Q.X += St.X; else if (!Blocked(FVector2D(Q.X, Q.Y + St.Y))) Q.Y += St.Y; else break; }
	// Being leaned on by a city.
	if (!bOn) { const FVector l = F.In(Q); const bool bDoor = RampT < .3f && l.X < 100 - Ship::HalfL && FMath::Abs(l.Y) < Ship::BayHalf && l.Z > Ship::BayZ - 60; if (!bDoor && FMath::Abs(l.X) < Ship::HalfL + 32 && FMath::Abs(l.Y) < Ship::HalfW + 32 && l.Z < 360) { const float px = Ship::HalfL + 36 - FMath::Abs(float(l.X)), py = Ship::HalfW + 36 - FMath::Abs(float(l.Y)); FVector n = l; if (l.X > Ship::HalfL - 100 && GM->City->Drive.V > 20) Hurt(60 * Dt, F.Out(FVector::ZeroVector)); if (px < py) n.X += l.X > 0 ? px : -px; else n.Y += l.Y > 0 ? py : -py; const FVector w = F.Out(n); Q.X = w.X; Q.Y = w.Y; } }
	// Fixed steps up a corner platform: walk into them and you climb.
	bool bRungs = false; if (FVector2D At; bOn && !bAir && GM->City->bCorner && Q.Z < GM->City->Body().DeckZ + AWCCity::TubTop && !Dir.IsNearlyZero()) { float Yw = 0; if (AWCCity::Tub(FVector2D(Q), &At, &Yw)) { const FVector2D l = CityTurn(FVector2D(Q) - At, -Yw); if (l.X < -100 && l.X > -222 && FMath::Abs(l.Y) < 44 && CityTurn(Dir, -Yw).X > .35) { bRungs = true; VZ = 0; Q.Z = FMath::Min(Q.Z + 230 * Dt, double(GM->City->Body().DeckZ + AWCCity::TubTop)); } } }
	if (!bAir && Pressed(EKeys::SpaceBar) && !bShop && BoxN == 0) { VZ = 440; bAir = true; }
	const float Fl = FloorAt(bOn ? Q : F.In(Q)); if (bRungs && !bAir) { StepDist += 170 * Dt; } else if (bAir) { VZ -= 980 * Dt; if (VZ > 0 && !bOn && CityPlaces::Lid(Q, 150, 178 + VZ * Dt, 14)) VZ = 0; Q.Z += VZ * Dt; if (Q.Z <= Fl) { const float Hard = -VZ; Q.Z = Fl; bAir = false; VZ = 0; if (Hard > 500) { GM->Fx->Play(TEXT("Footstep_Concrete"), 6, Feet(), .5f, .1f, 1500); Kick += .6f; } } } else if (Q.Z > Fl + 40) { bAir = true; VZ = 0; } else Q.Z = FMath::FInterpTo(float(Q.Z), Fl, Dt, 16);
	if (!bAir) { const float S = Dir.IsNearlyZero() ? 0 : V; StepDist += S * Dt; Bob += S * Dt * .016f; if (StepDist > 190) { StepDist = 0; GM->Fx->Play(Fl > 200 ? TEXT("Footstep_Concrete") : TEXT("Rounds_Scoop"), Fl > 200 ? 6 : 4, Feet(), .2f, .1f, 1500); } }
	// Which floor is this?
	if (bOn) { L = Q; const bool bOver = Ship::InBay(L) || (L.Z > 330 && FMath::Abs(L.X) < Ship::HalfL + 60 && FMath::Abs(L.Y) < Ship::HalfW + 60) || (L.Z > 380 && Ship::OnPad(FVector2D(L), 40)) || (L.Z > GM->City->Body().DeckZ + 60 && GM->City->OnTub(FVector2D(L), 200)); if (!bOver) { P = F.Out(L); Where = ECityWhere::Ground; bBuild = false; } }
	else { P = Q; const FVector l = F.In(P); if (Ship::InBay(l) && l.Z > Ship::BayZ - 60) { L = l; Where = ECityWhere::Aboard; return; } if (FMath::Abs(l.X) < Ship::HalfL && FMath::Abs(l.Y) < Ship::HalfW && l.Z > 350) { L = l; Where = ECityWhere::Aboard; } }
}

int32 AWCCityPlayer::Aimed(float Range, FVector* Out) const
{
	const FCityFrame& F = GM->City->Frame(); const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector()); const float DZ = GM->City->Body().DeckZ;
	for (float t = 10; t < Range; t += 9) { const FVector Q = E + D * t; if (Q.Z < DZ) { if (Out) *Out = Q; return -1; } for (int32 i = 0; i < GM->City->Things.Num(); ++i) { const FCityThing& T = GM->City->Things[i]; if (T.Is(ECityThing::Pad) ? Q.Z < DZ + 14 : Q.Z < DZ + kCityThings[int(T.Kind)].High + GM->City->Lift(T)) if (CityOverlap({FVector2D(Q), FVector2D(4, 4), 0}, GM->City->Foot(T, T.Is(ECityThing::Gun) ? 6 : 0))) { if (Out) *Out = Q; return i; } } }
	if (Out) *Out = E + D * Range; return -1;
}

int32 AWCCityPlayer::AimedUp(float Range) const
{
	const FCityFrame& F = GM->City->Frame(); const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector()); const float Z0 = GM->City->Body().DeckZ + FCityUpstairs::Seat;
	for (float t = 10; t < Range; t += 9) { const FVector Q = E + D * t; if (Q.Z < Z0) return -1; if (Q.Z < Z0 + 215) for (int32 i = 0; i < GM->City->Upper.Num(); ++i) if (const FVector2D d = (FVector2D(Q) - GM->City->Upper[i].P).GetAbs(); d.X < 48 && d.Y < 48) return i; } return -1;
}
int32 AWCCityPlayer::AimedCell(float Range) const
{
	const FCityFrame& F = GM->City->Frame(); const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector()); const float DZ = GM->City->Body().DeckZ;
	for (float t = 10; t < Range; t += 7) { const FVector Q = E + D * t; const int32 i = FCityLine::At(FVector2D(Q)); if (GM->City->Line.Is(i) && Q.Z < DZ + (GM->City->Line.C[i].bPicker ? 134 : 54)) return i; if (Q.Z < DZ) break; } return -1;
}

static const FCityFrame& F0(const AWCCity* C) { return C->Frame(); }
void AWCCityPlayer::Use(float Dt)
{
	AWCCity* C = GM->City; C->bHandSort = false; if (Where == ECityWhere::Aboard && Ship::InBay(L))
	{
		// Down in the garage: the cart in front of you, a ladder up behind it.
		const bool bUp = L.X > GBayAt().X + 170 || !bDocked; Prompt = bUp ? TEXT("[E] Up the ladder") : TEXT("[E] Take the truck out"); PromptColor = CPlain; if (Pressed(EKeys::E) && Act <= 0) { if (bUp) { L = GHatchAt() + FVector(0, 0, 2); bAir = false; VZ = 0; Fade = .6f; Act = .25f; } else Board(); } return;
	}
	if (Where != ECityWhere::Aboard || L.Z < 400 || Rung >= 0) return; FVector At; LookAt = Aimed(300, &At); const FVector2D Me(L); const bool bE = Pressed(EKeys::E) && Act <= 0, bHold = Down(EKeys::E); auto Say = [&](const FString& S, bool bWarn = false) { Prompt = S; PromptColor = bWarn ? CWarn : CPlain; }; auto Rn = [](Round R) { return WCA::RoundName(R).ToString(); };
	if (C->Orders.Flight == FCityOrders::Landed && C->Skiff != ECitySkiff::Loading)
	{
		const FCityFrame& F = C->Frame(); const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector());
		for (float t = 10; t < 420; t += 12) if (const FVector Q = E + D * t; FMath::Abs(Q.X - Ship::PadX - 40) < 75 && FMath::Abs(Q.Y) < 100 && Q.Z < C->Body().DeckZ + 125) { Say(TEXT("[E] Open the delivery")); if (bE) C->Orders.OpenBox(); return; }
	}
	{
		const bool bHigh = C->Attic.Up(L), bTop = bHigh || C->Tower.Up(L); for (int32 k = 0; k < C->Ladders.Num(); ++k) if (auto& A = C->Ladders[k]; A.bUp && FVector2D::Distance(Me, FVector2D(bTop ? A.Top(0) : A.Foot(0))) < (bTop ? 62 : 80)) { Say(BoxN > 0 ? TEXT("Not with a bucket in your hands") : bTop ? TEXT("[E] Climb down") : FMath::Abs(A.P.Y) > 1000 ? TEXT("[E] Upstairs") : TEXT("[E] Up to the gallery"), BoxN > 0); if (bE && BoxN == 0) Grab(k); return; }
		if (bHigh)
		{
			LookAt = -1; if (const int32 g = AimedUp(320); g >= 0)
			{
				auto& T = C->Upper[g]; const bool bFed = C->Attic.HoistOf(T.Spot) >= 0; int32 Tn = 0, On = 0; for (int32 k = 1; k < int32(ECityTrigger::Count); ++k) Tn += C->Triggers[k]; for (int32 k = 1; k < int32(ECityOddity::Count); ++k) On += C->Oddities[k]; if (T.Make.On()) Tn = On = 0;
				FString S = FString::Printf(TEXT("%s turret  %d kills     %s"), *AWCCity::Built(T).Name(), T.Kills, !bFed ? TEXT("Nothing comes up. The lift needs edge belt under it") : T.bDry ? *FString::Printf(TEXT("Empty. Lead %s to the edge belt and the lift does the rest"), *Rn(T.R)) : *FString::Printf(TEXT("%d loaded, %d waiting"), T.Mag, int32(T.N))); if (Tn || int(T.Trigger)) S += TEXT("     [T] Trigger"); if (On || int(T.Oddity)) S += TEXT("     [G] Muzzle"); S += TEXT("     [1] ") + AWCCity::LoadName(T); if (T.Pref) S += T.bOnly ? TEXT("     [2] Plain is fine too") : TEXT("     [2] Nothing else"); if (T.Make.On()) { S += TEXT("     [E] Open it up"); if (bE && BoxN == 0) { SetOpen(T.Make.Id); return; } } Say(S, !bFed || T.bDry); if (Pressed(EKeys::One)) C->Prefer(T, (T.Pref + 1) % 4, false); if (Pressed(EKeys::Two) && T.Pref) C->Prefer(T, T.Pref, !T.bOnly); if (Pressed(EKeys::T)) C->Fit(T, false); if (Pressed(EKeys::G)) C->Fit(T, true); return;
			}
			if (!GM->Rigs || GM->Rigs->Look(Camera->GetComponentLocation(), Camera->GetForwardVector(), 6500) < 0) return;
		}
	}
	if (C->Attic.AtLetters(Me) && (LookAt < 0 || C->Attic.Reads(C->Frame().In(Camera->GetComponentLocation()), C->Frame().DirIn(Camera->GetForwardVector())))) { LookAt = -1; const int32 n = C->Attic.Shops(); Say(C->Attic.Rent >= 1 ? FString::Printf(TEXT("[E] Collect the rent     $%.0f"), C->Attic.Rent) : n ? FString(TEXT("Nothing in the post yet")) : FString(TEXT("Shops on plots put their rent in here. There are no shops on plots."))); if (bE && C->Attic.Rent >= 1) { C->Money += C->Attic.Rent; C->Attic.Rent = 0; C->MoneyFlash = GetWorld()->GetTimeSeconds(); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); } return; }
	if (LookAt < 0 && C->Train.bOn && FVector2D::Distance(Me, FCityTrain::Lever()) < 125)
	{
		auto& Q = C->Train; if (Q.Out()) { Say(FString::Printf(TEXT("The 4:15: %s%s"), *Q.Says(), Q.S == FCityTrain::Going || Q.S == FCityTrain::Taking ? TEXT("     [E] Call it back") : TEXT(""))); if (bE) { Q.Recall(); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } return; }
		const int32 n = Q.Within(); Say(n ? FString::Printf(TEXT("[E] Send out the 4:15     %d %s within reach"), n, n == 1 ? TEXT("thing") : TEXT("things")) : FString(TEXT("The 4:15. Nothing worth fetching within reach")), !n); if (bE) { FString Why; if (!Q.Send(&Why)) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); GM->Toast(Why); } } return;
	}
	if (C->Tower.bOn)
	{
		// Upstairs there is a way down and a way to the wheel. Downstairs the ladder is behind the house.
		const bool bTop = C->Tower.Up(L);
		if (bTop && Camera->GetForwardVector().Z > -.75 && FVector2D::DotProduct(FVector2D(F0(C).DirIn(Camera->GetForwardVector())), FVector2D(Ship::HouseX + 33, 0) - Me) > .5 * FVector2D::Distance(FVector2D(Ship::HouseX + 33, 0), Me)) { Say(C->Lock > 0 ? TEXT("Resetting the breaker") : TEXT("[E] Up to the wheel     [Q] Plan the route")); if (bE && C->Lock <= 0 && BoxN == 0) TakeWheel(true); return; }
		if (bTop) { LookAt = -1; if (!GM->Rigs || GM->Rigs->Look(Camera->GetComponentLocation(), Camera->GetForwardVector(), 6500) < 0) return; }
	}
	if (C->Crane.bOn && LookAt < 0) for (float s : {-1.f, 1.f}) if (FVector2D::Distance(Me, FVector2D(-350, s * FCityCrane::PostY)) < 125 && C->WorksT < 0) { Say(TEXT("[E] Take the crane")); if (bE && BoxN == 0) TakeCrane(true); return; }
	if (LookAt < 0) for (int32 k = 0; k < C->Ladders.Num(); ++k) if (!C->Ladders[k].bUp && FVector2D::Distance(Me, FVector2D(C->Ladders[k].Top(0))) < 85) { Say(TEXT("[E] Climb down")); if (bE) Grab(k); return; }
	if (FVector2D::Distance(Me, FVector2D(GHatchAt())) < 130 && LookAt < 0) { Say(bDocked ? TEXT("[E] Down to the garage. Take the truck out.") : Truck.bWreck && !Truck.Got(FCityTruck::Winch) ? TEXT("The truck is wrecked, out there.     Hold [R] to have it dragged home, $120") : TEXT("The truck is still out there.     Hold [R] to winch it home")); if (bE && bDocked) Board(); return; }
	if (const int32 q = AimedCell(300); q >= 0 && C->Line.C[q].bPicker && (LookAt < 0 || FVector2D::Distance(FCityLine::Mid(q), Me) < FVector2D::Distance(C->Things[LookAt].P, Me)))
	{
		FLineCell& Q = C->Line.C[q]; const int32 n = FCityLine::Next(q, Q.Out + (Q.Side > 0 ? 1 : 3)); bool bOut = C->Line.Is(n); if (n >= 0 && !bOut) for (auto& O : C->Things) bOut |= !O.Is(ECityThing::Pad) && CityOverlap({FCityLine::Mid(n), FVector2D(18, 18), 0}, C->Foot(O));
		Say(FString::Printf(TEXT("Takes %s, %d so far%s     [E] Next caliber     [T] Other side"), *Rn(Q.Pick), Q.Picked * int32(FCityLine::Lot), bOut ? TEXT("") : TEXT(". Nothing to drop it into on that side")), !bOut);
		if (bE) { int32 k = 0; while (k < 6 && AWCCity::PickRound(k) != Q.Pick) ++k; do k = (k + 1) % 6; while (!C->Known[int(AWCCity::PickRound(k))]); Q.Pick = AWCCity::PickRound(k); Q.Picked = 0; ++C->Line.Version; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } if (Pressed(EKeys::T)) { Q.Side = -Q.Side; C->Line.Join(); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } return;
	}
	if (LookAt < 0 && Where == ECityWhere::Aboard)
	{
		// Reading the order board is using the dock.
		const FCityFrame& F = C->Frame(); const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector()); if (D.X < -.1) if (const double t = (FCityOrders::BoardX + 9 - E.X) / D.X; t > 0 && t < 520) if (const FVector Q = E + D * t; FMath::Abs(Q.Y - FCityOrders::DockY) < 100 && Q.Z > 500 && Q.Z < 640) for (int32 i = 0; i < C->Things.Num(); ++i) if (C->Things[i].Is(ECityThing::Dock)) LookAt = i;
	}
	if (LookAt < 0 || (C->Things[LookAt].Is(ECityThing::Panel) && GM->Rigs && GM->Rigs->Look(Camera->GetComponentLocation(), Camera->GetForwardVector(), 6500) >= 0))
	{
		// Shouting across to the neighbours, over the armour if need be.
		AWCRigs* G = GM->Rigs; const int32 k = G ? G->Look(Camera->GetComponentLocation(), Camera->GetForwardVector(), 6500) : -1; if (k < 0) return; FCityRig& Q = G->R[k];
		if (k == AWCRigs::Guild)
		{
			FString Why; const bool b = G->CanDeal(&Why); if (G->Left[G->Offer] <= 0 || Q.Mood != ERigMood::Trading || G->Gap(k) > AWCRigs::Near || C->Moving()) { Say(TEXT("Honest Weight, licensed guild traders.     ") + Why); return; }
			Say(TEXT("Honest Weight: ") + G->OfferText() + (b ? FString(TEXT("     [E] Deal     [T] What else?")) : TEXT("     ") + Why + TEXT("     [T] What else?")), !b); if (bE && b) G->Deal(); if (Pressed(EKeys::T)) { G->NextOffer(); GM->Fx->PlayUI(TEXT("XP_Tick"), .4f); } return;
		}
		if (Q.Mood != ERigMood::Toll) { if (Q.Mood != ERigMood::Fight) Say(TEXT("Free Delivery. It is not clear what, or from whom.")); return; }
		if (bHold) Break += Dt; else Break = 0; Say(Break > 0 ? FString::Printf(TEXT("Counting it out  %d%%"), int32(Break / 1.5f * 100)) : FString::Printf(TEXT("[Hold E] Pay %s %s     [T] Tell them no"), *FText::AsNumber(int64(G->TollSize())).ToString(), *Rn(G->TollIn()))); if (Break > 1.5f) { Break = 0; G->Pay(); } else if (Pressed(EKeys::T)) G->Refuse(); return;
	}
	FCityThing& T = C->Things[LookAt]; if (BoxN == 0) BoxV = 0; auto Snd = [&](bool b, const FString& Why = FString()) { GM->Fx->PlayUI(b ? TEXT("Purchase_Clunk") : TEXT("Error_Buzz"), b ? .4f : .2f); if (!Why.IsEmpty()) GM->Toast(Why); };
	if (BoxV && !T.Is(ECityThing::Gun) && !CityBig(T.Kind) && !T.Is(ECityThing::Jig) && !T.Is(ECityThing::Returns) && !T.Is(ECityThing::Depot)) { Say(FString::Printf(TEXT("%s goes to a gun, or back to the press"), FCitySalvage::Of(Box, BoxV).Name), true); return; }
	if (BoxV && (T.Is(ECityThing::Gun) || CityBig(T.Kind))) { const bool bFit = T.R == Box; Say(bFit ? FString::Printf(TEXT("[E] Load %d %s"), BoxN, FCitySalvage::Of(Box, BoxV).Name) : FString::Printf(TEXT("This one fires %s"), *Rn(T.R)), !bFit); if (bE && bFit) { if (T.Pref != BoxV) C->Prefer(T, BoxV, false); const int32 n = FMath::Min(BoxN, int32(AWCCity::FineMax(T) - T.Fine)); if (n > 0) { T.Fine += n; BoxN -= n; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } else Snd(false); } return; }
	// What a gun would like to be fed. Three things the press can do, or nothing at all.
	if ((T.Is(ECityThing::Gun) || CityBig(T.Kind)) && BoxN == 0) { if (Pressed(EKeys::One)) { C->Prefer(T, (T.Pref + 1) % 4, false); Snd(true); } if (Pressed(EKeys::Two) && T.Pref) { C->Prefer(T, T.Pref, !T.bOnly); Snd(true); } }
	if (CityOddOf(T.Kind) >= 0) { Say(C->OddSay(T), T.bDry); if (bE) { C->OddUse(T); Snd(true); } return; }
	switch (T.Kind)
	{
	case ECityThing::Jig:
	{
		auto& S = C->Salv; const auto& Q = FCitySalvage::Of(T.R, T.V); const int32 k = int(T.R) * 4 + T.V; double& Have = S.Fine[int(T.R)][T.V]; if (BoxV) { Say(FString::Printf(TEXT("[E] Put the %s back"), FCitySalvage::Of(Box, BoxV).Name)); if (bE) { C->PutBack(Box, BoxN, BoxV); BoxN = 0; } break; } if (BoxN > 0) { Say(TEXT("The press takes its rounds from the bins"), true); break; }
		if (T.Work < 0) { if (Pressed(EKeys::One)) { int32 r = int(T.R); do r = (r + 1) % 6; while (!C->Known[r]); T.R = Round(r); T.Think = 0; Snd(true); } if (Pressed(EKeys::Two)) { T.V = T.V % 3 + 1; T.Think = 0; Snd(true); } }
		if (Pressed(EKeys::Three)) { if (Have >= 1) { BoxN = FMath::Min(120, int32(Have)); Box = T.R; BoxV = T.V; Have -= BoxN; GM->Fx->Play(TEXT("Rounds_Scoop"), 4, Feet(), .5f, .2f, 1500); } else Snd(false); }
		if (Pressed(EKeys::T)) { FString Why; const bool b = C->FitDie(T, &Why); Snd(b, b && T.Die >= 0 ? FString(TEXT("Stamping the die. Forty-five seconds, then this one runs by itself.")) : Why); } if (Pressed(EKeys::G)) { T.bOpen = !T.bOpen; Snd(true); } if (bE) { FString Why; const bool b = C->PressLot(T, &Why); Snd(b, Why); }
		const FString Do = T.Work >= 0 ? FString::Printf(TEXT("Pressing  %d%%"), int32(T.Work * 100)) : FString::Printf(TEXT("[E] Press %d into %d for %.0f steel%s"), FCitySalvage::Lot(T.R), FCitySalvage::Yield(T.R, T.Die == k), FCitySalvage::NeedS(T.V), FCitySalvage::NeedD(T.V) > 0 ? TEXT(" and a drive") : TEXT(""));
		Say(FString::Printf(TEXT("[1] %s  [2] %s: %s     %s     [T] %s     [3] Take some (%d)     [G] Belt %s"), *Rn(T.R), Q.Name, *FString(Q.Does).ToLower(), *Do, T.Cold > 0 ? *FString::Printf(TEXT("Die ready in %d s"), int32(T.Cold)) : T.Die == k ? TEXT("Take the die out") : TEXT("Fit this die"), int32(Have), T.bOpen ? TEXT("on") : TEXT("off")), T.Work < 0 && (C->Bins[int(T.R)] < FCitySalvage::Lot(T.R) || S.Steel < FCitySalvage::NeedS(T.V) || S.Drives < FCitySalvage::NeedD(T.V))); break;
	}
	case ECityThing::Returns:
		if (BoxN > 0) { Say(TEXT("Salvage only. Rounds go in the bins"), true); break; } Say(FString::Printf(TEXT("%d steel, %d drives     [E] Open a crate of parts: 8 steel, 2 drives (%d here)     [T] Cut up a spare panel: 5 steel (%d)"), int32(C->Salv.Steel), int32(C->Salv.Drives), C->Orders.Parts, C->Spare[int(ECityThing::Panel)])); if (bE) Snd(C->OpenCrate()); if (Pressed(EKeys::T)) Snd(C->CutPanel()); break;
	case ECityThing::Depot:
		if (At.X < Ship::DepotX - 100)
		{
			// The bins. Whichever one is under the crosshair.
			int32 k = 0; double Bd = 1e9; for (int32 i = 0; i < 5; ++i) if (const double d = FMath::Abs(C->BinAt(i).Y - At.Y); d < Bd) { Bd = d; k = i; } const Round R = AWCCity::BinRound(k); double& n = C->Bins[int(R)];
			if (BoxN > 0) { Say(FString::Printf(TEXT("[E] Put the %s back"), BoxV ? FCitySalvage::Of(Box, BoxV).Name : *Rn(Box))); if (bE) { C->PutBack(Box, BoxN, BoxV); BoxN = 0; } } else if (n < 10) Say(FString::Printf(TEXT("%s: none sorted yet"), *Rn(R)), true); else { Say(FString::Printf(TEXT("[E] Take a bucket of %s     %s in the bin"), *Rn(R), *FText::AsNumber(int64(n)).ToString())); if (bE) { BoxN = FMath::Min(120, int32(n)); n -= BoxN; Box = R; GM->Fx->Play(TEXT("Rounds_Scoop"), 4, Feet(), .5f, .2f, 1500); } }
			if (R == Mine() || BoxN == 0) Refill();
		}
		else { Say(C->InTray() < 1 ? FString(TEXT("The sorting tray is empty. Roll over some more.")) : FString::Printf(TEXT("[Hold E] Help the machine sort     %s waiting"), *FText::AsNumber(int64(C->InTray())).ToString())); C->bHandSort = bHold && C->InTray() > 1; if (C->bHandSort) GunBusy = 0; }
		break;
	case ECityThing::Hopper:
		if (BoxN > 0) { const bool bFit = T.R == Box || T.N < 1 || T.R == Round::Count; Say(bFit ? FString::Printf(TEXT("[E] Tip in %d %s"), BoxN, *Rn(Box)) : FString::Printf(TEXT("This one is for %s. You are holding %s."), *Rn(T.R), *Rn(Box)), !bFit); if (bE && bFit) { if (T.R != Box) { T.R = Box; ++C->Version; if (T.Sign) T.Sign->SetText(FText::FromString(Rn(Box).ToUpper())); } const int32 n = FMath::Min(BoxN, int32(400 - T.N)); T.N += n; BoxN -= n; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } }
		else Say(FString::Printf(TEXT("%s hopper  %d / 400     %s"), T.R == Round::Count ? TEXT("Empty") : *Rn(T.R), int32(T.N), T.R == Round::Count ? TEXT("Takes its caliber from the nearest gun") : TEXT("Fill it by bucket, or end a belt against it")));
		break;
	case ECityThing::Silo:
	{
		if (BoxN > 0) { const bool bFit = Box != Round::Junk && (T.R == Box || T.N < 1); Say(bFit ? FString::Printf(TEXT("[E] Tip in %d %s"), BoxN, *Rn(Box)) : FString::Printf(TEXT("This one holds %s"), *Rn(T.R)), !bFit); if (bE && bFit) { T.R = Box; const int32 n = FMath::Min(BoxN, int32(AWCCity::SiloMax - T.N)); T.N += n; BoxN -= n; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } break; }
		if (T.N < 1 && !T.bOpen) { Say(TEXT("Empty silo. End a belt against it, or tip in a bucket")); break; }
		Say(FString::Printf(TEXT("%s of 12,000 %s     [E] %s the chute     [T] %s"), *FText::AsNumber(int64(T.N)).ToString(), *Rn(T.R), T.bOpen ? TEXT("Shut") : TEXT("Open"), T.bSell ? TEXT("Keep it after all") : *FString::Printf(TEXT("Sell it, $%.0f"), T.N * C->Pays(T.R))));
		if (bE) { T.bOpen = !T.bOpen; Act = .25f; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); if (T.bOpen && !C->Line.Is(FCityLine::At(T.P + CityTurn(FVector2D(200, 0), T.Yaw)))) GM->Toast(TEXT("There is no belt under the chute yet")); } if (Pressed(EKeys::T)) { T.bSell = !T.bSell; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } break;
	}
	case ECityThing::Gun:
	{
		const int32 h = C->HopperFor(LookAt); if (BoxN > 0 && Box == T.R && !T.bOnly) { Say(TEXT("[E] Load it by hand")); if (bE) { const int32 n = FMath::Min(BoxN, kTurretDefs[int(T.R)].magazine * 2 - T.Mag); T.Mag += n; BoxN -= n; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } break; }
		int32 Tn = 0, On = 0; for (int32 k = 1; k < int32(ECityTrigger::Count); ++k) Tn += C->Triggers[k]; for (int32 k = 1; k < int32(ECityOddity::Count); ++k) On += C->Oddities[k]; if (T.Make.On()) Tn = On = 0;
		FString S = FString::Printf(TEXT("%s turret  %d kills     %s"), *AWCCity::Built(T).Name(), T.Kills, h >= 0 ? *(FString(C->TriggerName(T.Trigger)) + TEXT(", ") + FString(C->OddityName(T.Oddity)).ToLower()) : C->FeedCell(T) >= 0 ? *FString::Printf(TEXT("On the edge lane, %d waiting"), int32(T.N)) : TEXT("Nothing feeds this one. Edge lane, hopper or bucket")); if (Tn || int(T.Trigger)) S += TEXT("     [T] Trigger"); if (On || int(T.Oddity)) S += TEXT("     [G] Muzzle"); S += TEXT("     [1] ") + AWCCity::LoadName(T); if (T.Pref) S += T.bOnly ? TEXT("     [2] Plain is fine too") : TEXT("     [2] Nothing else"); if (T.Make.On()) { S += TEXT("     [E] Open it up"); if (bE && BoxN == 0) { SetOpen(T.Make.Id); return; } } Say(S, T.Fine < 1 && (T.bOnly || (h < 0 && T.Mag < 1 && T.N < 1))); if (Pressed(EKeys::T)) C->Fit(LookAt, false); if (Pressed(EKeys::G)) C->Fit(LookAt, true); break;
	}
	case ECityThing::Core: Say(C->CoreSay(T)); if (bE) { C->NextCradle(T); Snd(true); } break;
	case ECityThing::Press:
	{
		const Round To = C->Pressing(T); if (BoxN > 0) { const bool bFit = Box != To; Say(bFit ? FString::Printf(TEXT("[E] Tip %d %s into the hopper"), BoxN, *Rn(Box)) : FString(TEXT("That is what it is making. Try another bucket")), !bFit); if (bE && bFit && C->Press(T, Box, BoxN)) { BoxN = 0; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } break; }
		Say(FString::Printf(TEXT("%s %s     %s     [E] Make something else%s"), T.R == Round::Count ? TEXT("Making what you are short of:") : TEXT("Making only"), *Rn(To), T.Pace > .1f ? *FString::Printf(TEXT("Metal for %d more"), int32(T.Ore / AWCCity::Price(To))) : TEXT("Hungry. End a belt at the hopper, or bring a bucket"), T.R == Round::Count ? TEXT("") : TEXT("     [T] Let it decide")));
		if (bE) { int32 r = T.R == Round::Count ? int(To) : int(T.R); do r = (r + 1) % 6; while (!C->Known[r]); T.R = Round(r); T.Think = 0; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } if (Pressed(EKeys::T) && T.R != Round::Count) { T.R = Round::Count; T.Think = 0; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } break;
	}
	case ECityThing::Assembly:
	{
		const FCityBuilt G = AWCCity::Built(T); if (T.Work >= 14) { Say(FString::Printf(TEXT("[E] Take the %s turret. Place it with [B]"), *G.Name())); if (bE) C->TakeBuilt(T); break; } if (T.Work >= 0) { Say(FString::Printf(TEXT("%s turret  %d%%"), *G.Name(), int32(T.Work / 14 * 100))); break; }
		static const FKey Num[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four}; for (int32 k = 0; k < 4; ++k) if (Pressed(Num[k])) C->Choose(T, k); const bool b = C->Orders.Parts > 0 && C->Money >= C->BuildCost(T);
		Say(FString::Printf(TEXT("[1] %s     [2] %s     [3] %s     [4] %s     [E] Build: a crate of parts (%d here) and $%.0f"), *Rn(T.R), kCityBarrels[T.Barrel].Name, C->TriggerName(T.Trigger), C->OddityName(T.Oddity), C->Orders.Parts, C->BuildCost(T)), !b); if (bE) { FString Why; if (!C->StartBuild(T, &Why)) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); GM->Toast(Why); } } break;
	}
	case ECityThing::Quad: case ECityThing::Twin:
		if (BoxN > 0 && Box == T.R) { Say(TEXT("[E] Tip it in at the belt port")); if (bE) { T.N += BoxN; BoxN = 0; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } break; }
		Say(FString::Printf(TEXT("%s  %d kills     %d ready, %d waiting     %s"), kCityThings[int(T.Kind)].Name, T.Kills, T.Mag, int32(T.N), T.bDry ? *FString::Printf(TEXT("Empty. End a belt of %s against any side"), *Rn(T.R)) : TEXT("It cannot aim down. Close work is for the others")), T.bDry); break;
	case ECityThing::Heavy: if (BoxN > 0 && Box == Round::R762) { Say(TEXT("[E] Load the belt")); if (bE) { T.Mag += BoxN; BoxN = 0; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } } else { Say(FString::Printf(TEXT("[E] Man the water-cooled gun     %d loaded"), T.Mag)); if (bE && BoxN == 0) { C->Manned = LookAt; Where = ECityWhere::Gun; Look(C->Frame().Yaw + T.Yaw, -3); } } break;
	case ECityThing::House: Say(C->Lock > 0 ? TEXT("Resetting the breaker") : C->bGo ? TEXT("[E] Take the wheel     [F] Hold here     [Q] Plan the route") : TEXT("[E] Take the wheel     [Q] Plan the route     [F] Roll out")); if (bE && C->Lock <= 0 && BoxN == 0) TakeWheel(true); break;
	case ECityThing::Dock:
	{
		FCityOrders& O = C->Orders; const auto& W = O.Now(); const FString Other = TEXT("     [T] Next order"); if (Pressed(EKeys::T)) { O.Next(); GM->Fx->PlayUI(TEXT("XP_Tick"), .4f); }
		if (!O.Open(O.At)) Say(O.Flight == FCityOrders::Landed ? FString(TEXT("Your delivery is on the courier pad")) : O.Busy() ? FString(TEXT("Gone to the works. It will be back shortly.")) : FString(TEXT("Nothing left to order")));
		else if (O.Full()) { Say(O.Busy() ? TEXT("Loaded. The courier is still out with the last one.") : TEXT("[E] Pull the lever. Off it goes.")); if (bE && !O.Busy()) { FString Why; if (O.Pull(&Why)) GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .6f); else GM->Toast(Why); } }
		else if (BoxN > 0) { const double Nd = O.Need(Box); if (Nd > 0) { Say(FString::Printf(TEXT("[E] Tip in %d %s     %s to go"), FMath::Min(BoxN, int32(Nd)), *Rn(Box), *FText::AsNumber(int64(Nd)).ToString())); if (bE) { BoxN -= int32(O.Give(Box, BoxN)); GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } } else Say(FString::Printf(TEXT("This order has no use for %s"), *Rn(Box)) + Other, true); }
		else if (O.WantsParts() && O.Parts > 0) { Say(FString::Printf(TEXT("[E] Load a crate of parts     %d in store"), O.Parts) + Other); if (bE && O.GiveParts()) GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); }
		else Say(FString(O.WantsParts() && O.Need(Round::Slug) <= 0 ? TEXT("It wants crates of parts. The truck finds them.") : TEXT("Fill it by bucket, or end a picked belt here")) + Other); break;
	}
	case ECityThing::Skip: { double W = 0; const double n = C->Surplus(&W); Say(FString::Printf(TEXT("What lands here is counted and sold. %s spare, about $%.0f     [C] Courier"), *FText::AsNumber(int64(n)).ToString(), W)); break; }
	case ECityThing::Bench: if (C->Marks > 0) { Say(TEXT("[E] Read the marked round     [T] Requisitions")); if (bE) C->ReadMark(); if (Pressed(EKeys::T)) SetShop(true); break; } Say(TEXT("[E] Requisitions and spare parts")); if (bE) SetShop(true); break;
	case ECityThing::Pad: { double W = 0; const double n = C->Surplus(&W); if (C->Orders.Flight == FCityOrders::Landed && C->Skiff != ECitySkiff::Loading) { Say(TEXT("[E] Open the delivery")); if (bE) C->Orders.OpenBox(); break; } if (C->Skiff != ECitySkiff::Away) Say(TEXT("Courier skiff. Mind the fans.")); else if (n < 200) Say(TEXT("Nothing spare to sell. It buys anything over 400 of a caliber.")); else { Say(FString::Printf(TEXT("[E] Call the courier     %s spare rounds, about $%.0f"), *FText::AsNumber(int64(n)).ToString(), W)); if (bE) C->CallSkiff(); } break; }
	case ECityThing::Cradle: { auto& Q = C->Drone; if (Q.S != FCityDrone::Parked) { Say(TEXT("The drone is out. The cradle misses it.")); break; } Say(FString::Printf(TEXT("[N] Fly the drone     [E] Change head: %s%s     %.0f%% charged"), FCityDrone::Name(Q.Head), Q.Rounds > 0 ? *FString::Printf(TEXT(", %d %s"), Q.Rounds, *Rn(Q.Kind)) : TEXT(""), Q.Charge * 100)); if (bE) { if (Q.Rounds <= 0) Q.Kind = Mine(); Q.Swap(); } break; }
	case ECityThing::Kiosk: Say(FString::Printf(TEXT("Newsagent's. The courier reads the magazines, so everything sells for %d%% more%s"), C->Bolted(T.P) ? 15 : 10, C->Bolted(T.P) ? TEXT(". Bolted to its plot") : TEXT(""))); break;
	case ECityThing::Gunsmith: { int32 n = 0; for (auto& G : C->Things) n += G.Is(ECityThing::Gun) && FVector2D::Distance(G.P, T.P) < AWCCity::SmithR; Say(FString::Printf(TEXT("Gunsmith's. Turrets within nine metres fire %s faster. That is %d of them."), C->Bolted(T.P) ? TEXT("over a third") : TEXT("a quarter"), n)); break; }
	case ECityThing::Signal: Say(FString::Printf(TEXT("Signal cabin. Every turret sees %s further"), C->Bolted(T.P) ? TEXT("almost a third") : TEXT("a fifth"))); break;
	case ECityThing::Chemist: Say(FString::Printf(TEXT("Chemist's. You heal %s while aboard, even while being bitten. One bottle left"), C->Bolted(T.P) ? TEXT("twice as fast") : TEXT("much faster"))); break;
	case ECityThing::Welder: Say(FString::Printf(TEXT("Welder's. Armour panels mend %s as fast. The NO is just the sign"), C->Bolted(T.P) ? TEXT("five and a half times") : TEXT("four times"))); break;
	case ECityThing::Pawn: Say(FString::Printf(TEXT("Pawnbroker's. Every visitor is worth %d%% more. Teeth, mostly"), C->Bolted(T.P) ? 75 : 50)); break;
	case ECityThing::Wreck: case ECityThing::Bus:
	{
		const bool bBus = T.Is(ECityThing::Bus); if (bHold) Break += Dt; else Break = 0; const float Need = bBus ? 5 : 2.5f; Say(Break > 0 ? FString::Printf(TEXT("Breaking it up  %d%%"), int32(Break / Need * 100)) : bBus ? FString(TEXT("[Hold E] Break up the bus: three crates of parts, three armour panels, $280")) : FString(TEXT("[Hold E] Break it up: a crate of parts, an armour panel, $90")));
		if (bHold && FMath::Fmod(Break, .5f) < Dt) GM->Fx->Play(TEXT("Wall_Hit"), 3, C->Frame().Out(FVector(T.P, 480)), .4f, .2f, 2500); if (Break >= Need) { Break = 0; Act = .4f; C->Crane.Scrap(LookAt); LookAt = -1; } break;
	}
	default: Say(FString::Printf(TEXT("%s  %d%%"), kCityThings[int(T.Kind)].Name, int32(100 * T.HP / C->PanelMax()))); if (T.HP > C->PanelMax() * .97f) Prompt.Reset(); else Prompt += TEXT("     It is mending"); break;
	}
}

// ---------------------------------------------------------------- the cart
void AWCCityPlayer::Board()
{
	if (!bDocked) return; Where = ECityWhere::Cart; Dock = 0; bBuild = false; BoxN = 0; const FCityFrame& F = GM->City->Frame(); CartP = F.Out(GBayAt()); CartYaw = F.Yaw + 180; CartPitch = CartRoll = 0; Truck.bLow = false; Look(CartYaw, -6); LastYaw = CartYaw; Fade = .6f; LoadT = -1; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}
void AWCCityPlayer::Drive(float Dt)
{
	const FCityFrame& F = GM->City->Frame(); AWCField* G = GM->Field; const float Gas = bShop ? 0 : float(Down(EKeys::W)) - float(Down(EKeys::S)), Side = bShop ? 0 : float(Down(EKeys::D)) - float(Down(EKeys::A)); Steer = FMath::FInterpTo(Steer, Side, Dt, 6);
	if (bDocked)
	{
		// In the bay, or on the ramp. 0 parked, 1 clear.
		if (LoadT >= 0) { Dock = FMath::Max(0.f, Dock - Dt * .42f); if (Dock <= 0) { LoadT = -1; GM->Bring(Cargo); Cargo.Reset(); } }
		else if (Gas > 0 && GM->City->Lock <= 0) Dock += Dt * .42f; else if (Gas < 0) Dock = FMath::Max(0.f, Dock - Dt * .42f);
		// The wheels carry it: whatever is under the axles, floor, ramp or road, decides how it leans.
		const float a = FMath::Clamp(Dock, 0.f, 1.f), Turned = DockYaw * FMath::SmoothStep(.35f, 1.f, a); const FVector To = LoadT >= 0 ? DockFrom : GFootAt(); Truck.bLow = false;
		Stand(F.Out(FVector(FMath::Lerp(GBayAt().X, To.X, a), To.Y * FMath::SmoothStep(.3f, 1.f, a), 0)), F.Yaw + 180 + Turned, a <= 0 || a >= 1 ? 0 : Dt, [&](const FVector& W) { return GroundUnder(float(F.In(W).X)); });
		Prompt = a <= 0 ? Truck.In() > 1 ? TEXT("Tipping it into the sorter     [W] Roll out     [E] Climb back up") : TEXT("[W] Roll out     [T] Change the truck     [E] Climb back up") : TEXT(""); if (a <= 0 && Pressed(EKeys::E)) { Where = ECityWhere::Aboard; L = GHatchAt() + FVector(0, 0, 2); Look(F.Yaw, -5); Fade = .6f; Act = .25f; } if (Dock >= 1 && LoadT < 0) { bDocked = false; CartV = 350; LoadT = 3; DockYaw = 0; }
		return;
	}
	const FVector Fwd = FRotator(0, CartYaw, 0).Vector(); const bool bRun = Down(EKeys::LeftShift); const float Deep = G->HeightAt(CartP.X, CartP.Y); if (!bShop && Pressed(EKeys::LeftMouseButton)) { Truck.bLow = !Truck.bLow; GM->Fx->Play(TEXT("Purchase_Clunk"), 1, CartP, .5f, .1f, 3000); } const bool bDig = Truck.Arm > .5f; const float Top = bDig ? 480 : bRun ? Truck.Fast() : Truck.Top(), Soft = FMath::GetMappedRangeValueClamped(FVector2f(40, 160), FVector2f(1, Truck.Soft()), Deep);
	if (Gas > 0) CartV = CartV < Top * Soft ? FMath::Min(Top * Soft, CartV + (CartV < 0 ? 1500 : Truck.Pull()) * Dt) : FMath::FInterpTo(CartV, Top * Soft, Dt, bDig ? 3.f : 1.5f); else if (Gas < 0) CartV = FMath::Max(-420.f, CartV - (CartV > 0 ? 1500 : 500) * Dt); else CartV = FMath::FInterpTo(CartV, 0, Dt, 1.1f); if (Down(EKeys::SpaceBar)) CartV = FMath::FInterpTo(CartV, 0, Dt, 5);
	CartYaw += Steer * FMath::Clamp(CartV / 380, -1.f, 1.f) * FMath::GetMappedRangeValueClamped(FVector2f(400, 1700), FVector2f(92, 46), FMath::Abs(CartV)) * Truck.Turn() * Dt;
	const FVector D = Fwd * CartV * Dt; FVector N = CartP + D; const float Dir = CartV >= 0 ? 1 : -1, Ahead = Gnd(N + Fwd * Dir * 190, 80), Here = Gnd(CartP, 80);
	if (Ahead - Here > Truck.Climbs()) { if (FMath::Abs(CartV) > 500) { GM->Fx->Dust(CartP + Fwd * 160, 90); Kick += 1; } CartV *= -.15f; N = CartP; }       // too steep to climb
	auto Bump = [&](const FCityBlock& B)
	{
		// It is long, so the nose and the tail are looked at separately.
		for (float e : {135.f, -135.f})
		{
			const FVector2D Pt = FVector2D(N) + FVector2D(Fwd) * e; FVector2D q = CityTurn(Pt - B.C, -B.Yaw); const FVector2D h = B.Half + FVector2D(112, 112); if (FMath::Abs(q.X) >= h.X || FMath::Abs(q.Y) >= h.Y) continue; const double px = h.X - FMath::Abs(q.X), py = h.Y - FMath::Abs(q.Y); if (px < py) q.X += q.X > 0 ? px : -px; else q.Y += q.Y > 0 ? py : -py;
			const FVector2D w = B.C + CityTurn(q, B.Yaw) - Pt; if (FMath::Abs(CartV) > 400) { Kick += 1; Truck.HP -= (FMath::Abs(CartV) - 300) * .012f * Truck.Guard(); GM->Fx->Play(TEXT("Wall_Hit"), 3, CartP, .6f, .2f, 3000); } CartV *= .5f; N.X += w.X; N.Y += w.Y;
		}
	};
	for (auto& B : GM->City->Walls()) if (!B.bHollow) Bump(B); Bump(GM->City->HullBlock(F, 0)); { static TArray<CityPlaces::FNear> Nr; Nr.Reset(); CityPlaces::Walls(N, 300, 62, Truck.Got(FCityTruck::Gun) ? 300 : 220, Nr); for (auto& B : Nr) Bump({B.C, B.H, B.Yaw, B.High}); } if (GM->City->Train.Hits(FVector2D(N), CartP.Z, 140) && !GM->City->Train.Hits(FVector2D(CartP), CartP.Z, 140)) { if (FMath::Abs(CartV) > 300) { Kick += 1; GM->Fx->Play(TEXT("Wall_Hit"), 3, CartP, .6f, .2f, 3000); } CartV *= -.2f; N = CartP; } N.X = FMath::Clamp(N.X, CityLand::X0 + 3000, CityLand::X0 + CityLand::Side - 3000); N.Y = FMath::Clamp(N.Y, CityLand::Y0 + 3000, CityLand::Y0 + CityLand::Side - 3000); CartP = N;
	const FVector R = FVector(-Fwd.Y, Fwd.X, 0); Stand(CartP, CartYaw, Dt, [&](const FVector& W) { return Gnd(W, 80); });
	if (bDig)
	{
		// Down on the ground the blade takes a slice of whatever the truck is pushed through.
		const double Got = Truck.Scrape(G, CartP, CartYaw, CartV * Dt); if (Got > 0) { CartV -= CartV * FMath::Min(.5f, Dt * .5f); GM->Fx->Play(TEXT("Rounds_Pour"), 4, CartP + Fwd * 230, .5f, .2f, 4000); if (Rng.FRand() < Dt * 9) GM->Fx->Dust(CartP + Fwd * 240 + R * Rng.FRandRange(-50.f, 50.f), 60); }
		const FTransform T(FRotator(CartPitch, CartYaw, CartRoll), CartP); for (float k = float(Got) * .16f; k > 0 && Rng.FRand() < k; --k) { float u = Rng.FRand() * float(Truck.In()); int32 r = 0; for (; r < kRounds - 1 && (u -= float(Truck.Load[r])) > 0; ++r) {} GM->City->Toss(Round(r), F.In(T.TransformPosition(Truck.Lip() + FVector(0, Rng.FRandRange(-45.f, 45.f), 0))), F.In(T.TransformPosition(Truck.Heap() + FVector(Rng.FRandRange(-40.f, 40.f), Rng.FRandRange(-50.f, 50.f), 0)) + Fwd * CartV * .7f), .7f, 190); }
	}
	if (FMath::Abs(CartV) > 250) { if (Rng.FRand() < Dt * 12) GM->Fx->Dust(CartP - Fwd * 190 * Dir + R * Rng.FRandRange(-70.f, 70.f), 45); GM->Fx->Play(TEXT("Rounds_Pour"), 4, CartP, .12f, .5f, 2000); }
	if (FMath::Abs(CartV) > 420) { const int32 K = GM->Mobs->HitArea(CartP + Fwd * Dir * 190, 150, 500, 3); if (K) { Truck.HP -= K * (Truck.Got(FCityTruck::Buffer) ? .35f : .7f) * Truck.Guard(); CartV *= FMath::Pow(Truck.Got(FCityTruck::Buffer) ? .92f : .86f, float(K)); Kick += .7f; GM->Fx->Blood(CartP + Fwd * Dir * 240 + FVector(0, 0, 90), Fwd); GM->Fx->Play(TEXT("Impact_Flesh"), 5, CartP, .8f, .05f, 4000); } }

	if (Truck.HP <= 0)
	{
		// It stops here, and so do its contents. Neither is lost.
		Truck.HP = 0; Truck.bWreck = true; Truck.bLow = false; CartV = 0; Where = ECityWhere::Ground; StepOut(175); Kick += 2; GM->Fx->Dust(CartP + FVector(0, 0, 80), 260); GM->Fx->Play(TEXT("Wall_Hit"), 3, CartP, 1, .1f, 6000); GM->Announce(TEXT("THE TRUCK HAS STOPPED"), TEXT("Patch it with twelve steel, or go home and have it fetched")); return;
	}
	// Pick things up without getting out. Nobody wants to get out.
	Near = GM->LootNear(CartP, 420); LoadT = FMath::Max(0.f, LoadT - Dt); if (Near >= 0) { const int32 K = GM->Land->Loot[Near].Kind; const bool bRoom = K == 0 ? Drums() < Truck.DrumMax() : Cargo.Num() - Drums() < Truck.CrateMax(); Prompt = !bRoom ? (K == 0 ? TEXT("No room for another drum. Take that home first.") : TEXT("The truck is full")) : K == 0 ? TEXT("[E] Hoist the fuel drum aboard") : TEXT("[E] Take the crate of parts"); if (!bRoom) PromptColor = CWarn; if (bRoom && Pressed(EKeys::E)) { Cargo.Add(K); GM->TakeLoot(Near); } }
	else if (Pressed(EKeys::E) && FMath::Abs(CartV) < 160) { Where = ECityWhere::Ground; StepOut(165); CartV = 0; Act = .25f; return; }
	const FVector l = F.In(CartP); const double Dk = FVector2D::Distance(FVector2D(l), FVector2D(GFootAt().X - 40, GFootAt().Y)); if (Dk < 900 && Near < 0) Prompt = GM->City->Lock > 0 ? TEXT("The garage is shut until the breaker resets") : TEXT("Drive up to the ramp"); if (Prompt.IsEmpty()) { if (Truck.In() >= Truck.Most() - 1) { Prompt = TEXT("The tray is full. Take it home."); PromptColor = CWarn; } else if (bDig || FMath::Abs(CartV) < 120) Prompt = Truck.bLow ? TEXT("[Left mouse] Lift the shovel") : TEXT("[Left mouse] Lower the shovel     [E] Get out"); } if (Dk < 230 && LoadT <= 0 && GM->City->Lock <= 0) { bDocked = true; Dock = 1; LoadT = 1; DockFrom = l; CartV = 0; Truck.bLow = false; DockYaw = Norm(CartYaw - F.Yaw - 180); if (FMath::Abs(DockYaw) > 50) { DockYaw = 0; Fade = 1; Look(F.Yaw + 180, -6); LastYaw = F.Yaw + 180; } }
}
float AWCCityPlayer::GroundUnder(float X) const
{
	const float Sill = -Ship::HalfL, Foot = Sill - Ship::RampRun; if (X >= Sill) return Ship::BayZ; const FVector W = GM->City->Frame().Out(FVector(X, 0, 0)); const float G = GM->Field->DriveAt(W.X, W.Y); return X <= Foot ? G : FMath::Max(G, FMath::Lerp(0.f, Ship::BayZ, (X - Foot) / Ship::RampRun));
}
void AWCCityPlayer::Stand(const FVector& At, float YawDeg, float Dt, TFunctionRef<float(const FVector&)> Z)
{
	// Four tyres on whatever is there. The frame goes where they say. No time given: at once.
	const float Xf = Truck.FrontX(), Xb = Truck.BackX(), Gy = Truck.Gauge; const FVector Fw = FRotator(0, YawDeg, 0).Vector(), Rt(-Fw.Y, Fw.X, 0); auto H = [&](float x, float y) { return Z(At + Fw * x + Rt * y); }; const float A = H(Xf, -Gy), B = H(Xf, Gy), C = H(Xb, -Gy), E = H(Xb, Gy);
	const float Fr = (A + B) / 2, Bk = (C + E) / 2, High = FMath::Lerp(Bk, Fr, -Xb / (Xf - Xb)), Pt = FMath::RadiansToDegrees(FMath::Atan2(Fr - Bk, Xf - Xb)), Rl = FMath::RadiansToDegrees(FMath::Atan2((A + C - B - E) / 2, 2 * Gy)); const bool bNow = Dt <= 0;
	CartP = FVector(At.X, At.Y, bNow ? High : FMath::FInterpTo(float(CartP.Z), High, Dt, 16)); CartYaw = YawDeg; CartPitch = bNow ? Pt : FMath::FInterpTo(CartPitch, Pt, Dt, 14); CartRoll = bNow ? Rl : FMath::FInterpTo(CartRoll, Rl, Dt, 10);
}
void AWCCityPlayer::ShowCart(float Dt)
{
	const FCityFrame& F = GM->City->Frame(); if (bDocked && Where != ECityWhere::Cart) { CartP = F.Out(GBayAt()); CartYaw = F.Yaw + 180; CartPitch = CartRoll = 0; } CartActor->SetActorLocationAndRotation(CartP, FRotator(CartPitch, CartYaw, CartRoll)); Spin -= CartV * Dt / Truck.WheelR * 57.3f; if (bDocked) { const float Now = -float(F.In(CartP).X); if (Where == ECityWhere::Cart && FMath::Abs(Now - RolledAt) < 60) Spin -= (Now - RolledAt) / Truck.WheelR * 57.3f; RolledAt = Now; } bool bTip = false; if (bDocked && (Where != ECityWhere::Cart || Dock <= 0) && Truck.In() > 0) { if (Truck.Empty(GM->City, Dt) > 0) { bTip = true; if (Where == ECityWhere::Cart || FVector2D::Distance(FVector2D(L), FVector2D(GBayAt())) < 700) GM->Fx->Play(TEXT("Rounds_Pour"), 4, CartP, .6f, .2f, 3000); } }
	if (bDocked) Truck.HP = FMath::Min(100.f, Truck.HP + 3 * Dt); GM->Mobs->Hush = 1 - Wear.Sum(FCityKit::Quiet); if (Truck.bWreck && Rng.FRand() < Dt * 5) GM->Fx->Dust(CartP + FVector(Rng.FRandRange(-30.f, 30.f), Rng.FRandRange(-30.f, 30.f), 110), 55); Truck.Shoot(Dt, GM, FTransform(FRotator(CartPitch, CartYaw, CartRoll), CartP), bDocked);
	Truck.Show(Dt, Steer, Spin, Drums(), Cargo.Num() - Drums(), bTip);
	// The ramp folds up against the hull while nobody needs it.
	const bool bOpen = Panel == 1 || !bDocked ? FVector2D::Distance(FVector2D(CartP), F.P) < 4500 : Where == ECityWhere::Cart || (Where == ECityWhere::Aboard && Ship::InBay(L)) || (Where == ECityWhere::Ground && F.In(P).X < 50 - Ship::HalfL && FVector2D::Distance(FVector2D(F.In(P)), FVector2D(-200 - Ship::HalfL, 0)) < 900); GM->City->bGarageOpen = bOpen; RampT = FMath::FInterpConstantTo(RampT, bOpen ? 0.f : 1.f, Dt, .8f); if (GM->City->RampPart) GM->City->RampPart->SetRelativeRotation(FRotator(GM->City->bRear ? FMath::Lerp(9.f, -20.f, RampT) : FMath::Lerp(19.5f, -86.f, RampT), 0, 0));
}

// ---------------------------------------------------------------- the wheel
void AWCCityPlayer::TakeWheel(bool b)
{
	AWCCity* C = GM->City; SetBuild(false); Where = b ? ECityWhere::Helm : ECityWhere::Aboard; C->Gas = C->Wheel = 0; if (b) { Look(C->Frame().Yaw, -9); HelmBack = HelmShown = 1700; if (!C->bGo) C->bHand = true; } else C->bHand = false; Fade = .45f; Act = .3f; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}
// ---------------------------------------------------------------- the crane
void AWCCityPlayer::TakeCrane(bool b)
{
	AWCCity* C = GM->City; SetBuild(false); SetPlan(false); if (b) { const FVector T = C->Crane.Tip(); const float s = L.Y < 0 ? -1 : 1; CraneAt = T; CraneBack = CraneShown = 1500; L = FVector(-350, s * 835, C->Body().DeckZ); Look(C->Frame().Yaw + s * 62, -32); bAir = false; VZ = 0; } else Look(C->Frame().Yaw + (L.Y < 0 ? 90 : -90), -4);
	Where = b ? ECityWhere::Crane : ECityWhere::Aboard; C->Crane.bManned = b; Fade = .45f; Act = .3f; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f);
}
void AWCCityPlayer::Hoist(float Dt)
{
	AWCCity* C = GM->City; FCityCrane& Q = C->Crane; if (bShop) return; const FVector2D In(float(Down(EKeys::W)) - float(Down(EKeys::S)), float(Down(EKeys::D)) - float(Down(EKeys::A))); const FVector2D Dr = CityTurn(In.GetSafeNormal(), Yaw() - C->Frame().Yaw);
	Q.Push = FVector(Dr, FMath::Clamp(float(Down(EKeys::SpaceBar) || Down(EKeys::RightMouseButton)) - float(Down(EKeys::LeftControl) || Down(EKeys::C) || Down(EKeys::LeftMouseButton)), -1.f, 1.f)); Q.Twist = float(Down(EKeys::R)) - float(Down(EKeys::Q));
	if (Pressed(EKeys::MouseScrollDown)) CraneBack = FMath::Min(3000.f, CraneBack + 250); if (Pressed(EKeys::MouseScrollUp)) CraneBack = FMath::Max(700.f, CraneBack - 250);
	if (Q.bAuto && !Q.Push.IsNearlyZero() && Act <= 0) Q.bAuto = false;
	if (Q.Up >= 1 && Q.Load < 0 && Act <= 0) { if (Pressed(EKeys::Q)) { Act = .3f; if (!Q.Swap()) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); GM->Toast(Q.Why); } } else if (Q.bGrab && Pressed(EKeys::R)) { Act = .3f; Q.Send(); } }
	const TCHAR* Nm = Q.Load >= 0 ? kCityThings[int(Q.Finds[Q.Load].Kind)].Name : Q.Near >= 0 ? kCityThings[int(Q.Finds[Q.Near].Kind)].Name : TEXT(""); const FString Low = FString(Nm).ToLower();
	if (Q.Up < 1) Prompt = TEXT("Jacking up"); else if (Q.Load < 0) { if (Q.Near >= 0) Prompt = FString::Printf(TEXT("[E] Hook on to the %s"), *Low); } else if (Q.OverDeck()) { const bool bOk = Q.CanSet(); const bool bDown = Q.Bottom() < C->Body().DeckZ + 45; Prompt = !bOk ? Q.Why : bDown ? FString::Printf(TEXT("[E] Leave the %s here"), *Low) : TEXT("Room for it here. Lower it."); if (!bOk) PromptColor = CWarn; } else Prompt = FString::Printf(TEXT("[E] Let go of the %s"), *Low);
	if (Q.Up >= 1 && Q.bGrab) { bool bW = false; Prompt = Q.Tell(bW); if (bW) PromptColor = CWarn; } else if (Q.Up >= 1 && Q.Load < 0 && Q.Near < 0 && Q.CanSwap()) Prompt = TEXT("[Q] Change to the bucket");
	if (Q.StuckT > 0) { Prompt = Q.Stuck; PromptColor = CWarn; }
	if (Pressed(EKeys::E) && Act <= 0 && Q.Up >= 1) { Act = .25f; if (!Q.Act()) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); GM->Toast(Q.Why); } } else if (Pressed(EKeys::X) && Act <= 0) TakeCrane(false);
}

void AWCCityPlayer::Helm(float Dt)
{
	AWCCity* C = GM->City; if (C->Lock > 0) { TakeWheel(false); return; } if (bShop) return; const float G = float(Down(EKeys::W)) - float(Down(EKeys::S)), S = float(Down(EKeys::D)) - float(Down(EKeys::A));
	// Touch the levers and the autopilot lets go. The beacons stay where they are.
	if (!C->bHand && (G != 0 || S != 0)) { C->bHand = true; C->bGo = false; GM->Toast(TEXT("By hand. F gives it back to the beacons.")); } if (C->bHand) { C->Gas = G; C->Wheel = S; }
	if (Pressed(EKeys::MouseScrollDown)) HelmBack = FMath::Min(4200.f, HelmBack < 100 ? 1700 : HelmBack + 500); if (Pressed(EKeys::MouseScrollUp)) HelmBack = HelmBack <= 1700 ? 0 : HelmBack - 500; if (Pressed(EKeys::E) && Act <= 0) TakeWheel(false);
}

// ---------------------------------------------------------------- the old gun
void AWCCityPlayer::Gunner(float Dt)
{
	AWCCity* C = GM->City; const int32 h = C->HeavyThing(); if (h < 0) { Where = ECityWhere::Aboard; return; } FCityThing& T = C->Things[h]; const EmplacementDef& D = kEmplacementDefs[0]; FWCGunRig& Rig = T.Rig; auto* PC = Cast<APlayerController>(GetController()); if (!PC) return;
	FRotator R = PC->GetControlRotation(); const float Base = C->Frame().Yaw + T.Yaw; const float Y = FMath::Clamp(Norm(float(R.Yaw) - Base), -78.f, 78.f); R.Yaw = Base + Y; R.Pitch = FMath::Clamp(Norm(float(R.Pitch)) + Kick * Dt * 5, -42.f, 24.f); Kick = FMath::FInterpTo(Kick, 0, Dt, 18); PC->SetControlRotation(R); Rig.Aim(Y, R.Pitch); if (Rig.Feed) Rig.Feed->SetVisibility(T.Mag > 0, true);
	const FVector At = C->Frame().Out(FVector(T.P, C->Body().DeckZ + C->Lift(T))); L = FVector(T.P + CityTurn(FVector2D(-95, 0), T.Yaw), C->Body().DeckZ + C->Lift(T)); const bool bAim = Down(EKeys::RightMouseButton); Aim = FMath::FInterpTo(Aim, bAim ? 1.f : 0.f, Dt, 14); Camera->SetWorldLocationAndRotation(At + FVector(0, 0, 95) + R.RotateVector(FVector(FMath::Lerp(-76.f, -58.f, Aim) - Kick * 1.5f, 0, 14.8f + FMath::Lerp(9.f, .3f, Aim))), R); WantFov = bAim ? 46 : AWCPlayer::Fov - 5;
	if (T.Mag < 60) if (const int32 q = C->HopperFor(h); q >= 0 && C->Things[q].N >= 1) { const int32 n = FMath::Min(200, int32(C->Things[q].N)); T.Mag += n; C->Things[q].N -= n; } if (T.Mag <= 0) { int32 q = C->HopperFor(h); if (q < 0 && C->Bins[int(Round::R762)] >= 1) { Prompt = TEXT("[R] Haul a belt up from the bin"); if (Pressed(EKeys::R)) { const int32 n = FMath::Min(150, int32(C->Bins[int(Round::R762)])); C->Bins[int(Round::R762)] -= n; T.Mag += n; Cool = 1.4f; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet(), .6f, .2f, 1500); } } else Prompt = TEXT("Out of 7.62. The deep ground is full of it."); PromptColor = CWarn; } else Prompt = TEXT("[E] Step away");
	Heat = FMath::Max(0.f, Heat - Dt * (SinceShot > .35f ? .24f : .05f)); if (bHot && Heat < .3f) bHot = false; SinceShot += Dt;
	if (!bShop && Down(EKeys::LeftMouseButton) && !bHot) for (int32 i = 0; i < 4 && Cool <= 0 && T.Mag > 0 && !bHot; ++i)
	{
		--T.Mag; Cool += float(1 / D.shotsPerSec); SinceShot = 0; Rig.Kick(); C->Noise(.12f); Heat += float(D.heat); if (Heat >= 1) { Heat = 1; bHot = true; GM->Fx->PlayUI(TEXT("Error_Buzz"), .3f); } const FVector From = Camera->GetComponentLocation(), Mz = Rig.Muzzle(), A = (R.Vector() + FMath::VRand() * (.005f + Heat * .007f)).GetSafeNormal(); FVector End = From + A * 12000; GM->Field->Trace(From, A, 12000, End); { double Fr = 0; if (const int32 g = GM->Rigs ? GM->Rigs->Look(From, A, float(FVector::Dist(From, End)), &Fr) : -1; g >= 0) { End = From + A * Fr; GM->Rigs->Shot(g, float(D.damage) * 1.5f, End); if (g == AWCRigs::Pirate) HitMark = .12f; } }
		TArray<FCityHit> Hs; GM->Mobs->HitRay(From, A, D.maxHits + 1, float(D.damage) * 1.5f, Hs, 7); for (auto& q : Hs) { GM->Fx->Blood(q.Point, A); HitMark = .12f; if (q.bKilled) KillMark = .22f; } if (Hs.Num()) GM->Fx->Play(TEXT("Impact_Flesh"), 5, Hs[0].Point, .6f, .05f, 5000); else GM->Fx->Dust(End, 40);
		GM->Fx->Tracer(Mz, Hs.Num() ? Hs.Last().Point : End, WCA::RoundColor(Round::R762) * .4f + FLinearColor(1, .6f, .3f) * .6f, 3.2f); GM->Fx->Flash(Mz, A, .75f, true); GM->Fx->Play(TEXT("MachineGun_762"), 4, Mz, .75f, .02f, 12000); GM->Fx->Casing(Round::R762, Rig.Pitch->GetComponentLocation(), FVector(-A.Y, A.X, .1) * 150, C->Body().DeckZ); Kick += .18f;
	}
	if (!bShop && Pressed(EKeys::E)) { Where = ECityWhere::Aboard; WantFov = AWCPlayer::Fov; Rig.Aim(0, 0); }
}

// ---------------------------------------------------------------- planning: looking down from the survey mast
void AWCCityPlayer::SetPlan(bool b) { if (b == bPlan) return; bPlan = b; if (b) { SetBuild(false); bShop = false; const FCityStake* S = GM->City->Route.Num() > GM->City->Drive.Leg ? &GM->City->Route.Last() : nullptr; PlanYaw = S ? S->Yaw : GM->City->Frame().Yaw; PlanAt = GM->City->Tail() + CityTurn(FVector2D(2500, 0), PlanYaw); bLow = false; } GM->Draft(nullptr); }
void AWCCityPlayer::Plan(float Dt)
{
	AWCCity* C = GM->City; float MX = 0, MY = 0; auto* PC = Cast<APlayerController>(GetController()); if (PC && !Ghost.Num()) PC->GetInputMouseDelta(MX, MY); const float View = C->Frame().Yaw, S = PlanHigh * .011f * AWCPlayer::Sensitivity;
	PlanAt += CityTurn(FVector2D(MY, MX) * S + FVector2D(float(Down(EKeys::W)) - float(Down(EKeys::S)), float(Down(EKeys::D)) - float(Down(EKeys::A))) * PlanHigh * .75f * Dt, View); const FVector2D T = C->Tail(); if (const double Far = C->Tower.bOn ? 24000 : 12000; (PlanAt - T).Size() > Far) PlanAt = T + (PlanAt - T).GetSafeNormal() * Far; PlanAt.X = FMath::Clamp(PlanAt.X, CityLand::X0 + 5000, CityLand::X0 + CityLand::Side - 5000); PlanAt.Y = FMath::Clamp(PlanAt.Y, CityLand::Y0 + 5000, CityLand::Y0 + CityLand::Side - 5000);
	const float Whl = float(Pressed(EKeys::MouseScrollUp)) - float(Pressed(EKeys::MouseScrollDown)); if (Down(EKeys::LeftShift)) PlanHigh = FMath::Clamp(PlanHigh - Whl * (C->Tower.bOn ? 800 : 400), 2200.f, C->Tower.bOn ? 12000.f : 7000.f); else PlanYaw = Norm(PlanYaw + Whl * 15);
	Camera->SetWorldLocationAndRotation(FVector(PlanAt - CityTurn(FVector2D(PlanHigh * .55f, 0), View), PlanHigh), FRotator(-61, View, 0)); WantFov = 78; Stake = {PlanAt, PlanYaw}; const int32 Q = C->Beacons(); const int32 Mx = C->BeaconMax(); bStakeOk = Q < Mx && GM->Way.Blocked < 0; Prompt = Q < Mx ? TEXT("") : Mx > 4 ? TEXT("Eight beacons. Beyond that it is called a prophecy.") : TEXT("Four beacons is as far ahead as anyone should plan"); if (Q >= Mx) PromptColor = CWarn;
	if (Pressed(EKeys::LeftMouseButton)) { if (bStakeOk && C->AddStake(Stake)) { GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); PlanAt += CityTurn(FVector2D(1200, 0), PlanYaw); GM->Draft(nullptr); } else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); }
	if (Pressed(EKeys::X)) { C->DropStake(); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); } if (Pressed(EKeys::RightMouseButton) || Pressed(EKeys::E)) SetPlan(false);
}

// ---------------------------------------------------------------- building
void AWCCityPlayer::ListKit()
{
	Kit.Reset(); AWCCity* C = GM->City; for (int32 r = 0; r < kRounds; ++r) if (C->SpareGun[r] > 0) Kit.Add({ECityThing::Gun, Round(r), C->SpareGun[r]}); for (int32 k = 0; k < C->Rack.Num(); ++k) Kit.Add({ECityThing::Gun, C->Rack[k].R, 1, k}); for (int32 k = 1; k < int32(ECityThing::Count); ++k) if (C->Spare[k] > 0) Kit.Add({ECityThing(k), Round::Count, C->Spare[k]}); Slot = Kit.Num() ? FMath::Clamp(Slot, 0, Kit.Num() - 1) : 0;
}
void AWCCityPlayer::SetBuild(bool b) { if (b && (Where != ECityWhere::Aboard || L.Z < 400)) { GM->Toast(TEXT("You have to be standing on the deck")); b = false; } bBuild = b; Held = -1; if (b) { SetPlan(false); bShop = false; ListKit(); if (BoxN) { GM->City->PutBack(Box, BoxN, BoxV); BoxN = 0; } } SetGhost(); }
void AWCCityPlayer::SetGhost()
{
	const FCityPick K = !bBuild ? FCityPick() : Held >= 0 && GM->City->Things.IsValidIndex(Held) ? FCityPick{GM->City->Things[Held].Kind, GM->City->Things[Held].R, 1} : Kit.IsValidIndex(Slot) ? Kit[Slot] : FCityPick(); const int32 Key = K.Kind == ECityThing::Count ? -1 : int32(K.Kind) * 10 + int32(K.R) + 1000 * (K.Built >= 0 ? GM->City->Rack[K.Built].Barrel : Held >= 0 ? GM->City->Things[Held].Barrel : 0) + 10000 * (K.Built >= 0 ? GM->City->Rack[K.Built].Make.Id : Held >= 0 ? GM->City->Things[Held].Make.Id : 0); if (Key == GhostKey) return;
	GhostKey = Key; DragFrom = -1; GM->City->Line.NoGhost(); AWCCity::DropParts(GhostT); if (Key < 0) return; if (!GhostRoot) { GhostRoot = NewObject<USceneComponent>(GM->City); GhostRoot->SetMobility(EComponentMobility::Movable); GhostRoot->SetupAttachment(GM->City->GetRootComponent()); GhostRoot->RegisterComponent(); if (auto* M = WCA::Mat(TEXT("M_Ghost"))) GhostMat = UMaterialInstanceDynamic::Create(M, this); }
	GhostT = FCityThing(); GhostT.Kind = K.Kind; GhostT.R = K.R; GhostT.Barrel = Key / 1000 % 10; if (K.Built >= 0) GhostT.Make = GM->City->Rack[K.Built].Make; else if (Held >= 0) GhostT.Make = GM->City->Things[Held].Make; GM->City->MakeParts(GhostT, GhostRoot, true); if (GhostMat) for (auto* Ls : {&GhostT.Parts, &GhostT.Rig.Parts}) for (auto& Pa : *Ls) if (auto* M = Cast<UStaticMeshComponent>(Pa)) for (int32 i = 0; i < M->GetNumMaterials(); ++i) M->SetMaterial(i, GhostMat);
}
bool AWCCityPlayer::Place()
{
	AWCCity* C = GM->City; if (!bPutOk) return false; if (Held >= 0) { C->Move(Held, PutAt, Turn); Held = -1; } else { if (!Kit.IsValidIndex(Slot)) return false; const FCityPick K = Kit[Slot]; const FCityBuilt Own = K.Built >= 0 ? C->Rack[K.Built] : FCityBuilt(); if (K.Built >= 0) C->Rack.RemoveAt(K.Built); else if (K.Kind == ECityThing::Gun) --C->SpareGun[int(K.R)]; else --C->Spare[int(K.Kind)]; const int32 i = C->Put(K.Kind, PutAt, Turn, K.R); if (K.Built >= 0) C->Dress(i, Own); if (K.Kind == ECityThing::Heavy) { const int32 n = FMath::Min(150, int32(C->Bins[int(Round::R762)])); C->Things[i].Mag = n; C->Bins[int(Round::R762)] -= n; } ListKit(); }
	GM->Mobs->Forget(); GM->Fx->Play(TEXT("Wall_Hit"), 3, C->Frame().Out(FVector(PutAt, 430)), .5f, .05f, 3000); GM->Fx->Dust(C->Frame().Out(FVector(PutAt, 430)), 60); SetGhost(); return true;
}
void AWCCityPlayer::BuildLine(float Dt, const FVector2D& G)
{
	AWCCity* C = GM->City; FCityLine& Ln = C->Line; const bool bEdge = Kit[Slot].Kind == ECityThing::Edge, bBelt = bEdge || Kit[Slot].Kind == ECityThing::Belt; const int32 q = AimedCell(900), At = Aimed(900), i = q >= 0 ? q : bBelt && DragFrom >= 0 && At >= 0 && !C->Things[At].Is(ECityThing::Pad) ? FCityLine::At(C->Things[At].P) : FCityLine::At(G); if (Down(EKeys::LeftShift) == false && FMath::Abs(FRotator::NormalizeAxis(Turn / 90 - FMath::RoundToFloat(Turn / 90))) > .01f) Turn = 90 * FMath::RoundToFloat(Turn / 90 + (Pressed(EKeys::MouseScrollUp) ? .45f : Pressed(EKeys::MouseScrollDown) ? -.45f : 0)); const int32 d = FMath::RoundToInt32(Turn / 90) & 3; PutWhy.Reset();
	if (Pressed(EKeys::X) && q >= 0) { if (Down(EKeys::LeftShift)) Ln.TakeRun(q); else Ln.Take(q); GM->Mobs->Forget(); DragFrom = -1; ListKit(); SetGhost(); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); return; } if (Pressed(EKeys::RightMouseButton)) { if (DragFrom >= 0) DragFrom = -1; else SetBuild(false); return; }
	if (!bBelt)
	{
		bPutOk = Ln.CanPick(i, &PutWhy); const int32 o = Ln.Is(i) ? Ln.C[i].Out : 0, Side = d == (o + 1 & 3) ? 1 : -1; if (GhostRoot && i >= 0) { GhostRoot->SetRelativeLocationAndRotation(FVector(FCityLine::Mid(i), C->Body().DeckZ + 1), FRotator(0, 90 * o + (Side > 0 ? 0 : 180), 0)); if (GhostMat) GhostMat->SetVectorParameterValue(TEXT("Color"), bPutOk ? FLinearColor(.35f, .9f, .6f, .35f) : FLinearColor(1, .2f, .1f, .4f)); }
		Prompt = bPutOk ? FString(TEXT("[Wheel] Which side it drops to. Set its caliber afterwards with E")) : PutWhy; if (!bPutOk) PromptColor = CWarn; if (Pressed(EKeys::LeftMouseButton)) { if (bPutOk) { Ln.PutPicker(i, Mine(), Side); --C->Spare[int(ECityThing::Picker)]; GM->Fx->Play(TEXT("Wall_Hit"), 3, C->Frame().Out(FVector(FCityLine::Mid(i), 460)), .5f, .05f, 3000); ListKit(); SetGhost(); } else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); } return;
	}
	if (Pressed(EKeys::R)) bBend = !bBend; if (Pressed(EKeys::LeftMouseButton)) DragFrom = i; const bool bDrag = DragFrom >= 0; TArray<int32> Way = bDrag ? Ln.Path(DragFrom, i, bBend) : TArray<int32>{i};
	// Dragging away from a picker leads off a branch on that side.
	int32 Side = 0, Lead = d; if (bDrag && i != DragFrom && Ln.C[DragFrom].bPicker) { auto Of = [&] { const int32 e = Way[1] - Way[0], s = e == 1 ? 0 : e == -1 ? 2 : e > 0 ? 1 : 3; Lead = s; return s == (Ln.C[DragFrom].Out + 1 & 3) ? 1 : s == (Ln.C[DragFrom].Out + 3 & 3) ? -1 : 0; }; Side = Of(); if (!Side) { Way = Ln.Path(DragFrom, i, !bBend); Side = Of(); } if (Side) Way.RemoveAt(0); }
	const bool bJust = Side && Way.Num() == 1 && Ln.Is(Way[0]); while (Way.Num() > 1 && Ln.OnThing(Way.Last())) Way.Pop(); bPutOk = i >= 0 && (bJust || Ln.Can(Way, &PutWhy, bEdge)); Ln.Ghost(Way, Lead, bPutOk, GhostMat); if (GhostMat) GhostMat->SetVectorParameterValue(TEXT("Color"), bPutOk ? FLinearColor(.35f, .9f, .6f, .35f) : FLinearColor(1, .2f, .1f, .4f));
	const int32 n = Ln.Cost(Way), Left = C->Spare[int(Kit[Slot].Kind)]; Prompt = !bPutOk ? PutWhy : bDrag ? FString::Printf(TEXT("%d of %d metres     [R] Bend the other way     Let go to lay it"), n, Left) : i == FCityLine::Outlet(0) || i == FCityLine::Outlet(1) ? FString(TEXT("The depot lets mixed rounds out here. Hold and drag.")) : Ln.Is(i) ? FString(TEXT("[X] Take up this metre     [Shift + X] Take up the whole run     Or drag to lead on from it")) : (bEdge ? FString::Printf(TEXT("Hold and drag to lay edge belt past your guns. %d metres left"), Left) : FString::Printf(TEXT("Hold and drag to lay belt. %d metres left"), Left)); if (!bPutOk && (bDrag || !Ln.Is(i))) PromptColor = CWarn;
	if (bDrag && !Down(EKeys::LeftMouseButton)) { if (bPutOk) { if (Side) Ln.C[DragFrom].Side = int8(Side); if (bJust) Ln.Join(); else Ln.Lay(Way, Lead, bEdge); GM->Mobs->Forget(); GM->Fx->Play(TEXT("Wall_Hit"), 3, C->Frame().Out(FVector(FCityLine::Mid(i), 440)), .5f, .05f, 3000); } else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); DragFrom = -1; ListKit(); SetGhost(); }
}
void AWCCityPlayer::BuildUp()
{
	// Upstairs there are seats, and guns go on seats. Nothing else does.
	AWCCity* C = GM->City; const FCityFrame& F = C->Frame(); Held = -1; LookAt = -1; SetGhost(); const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector()); const float Z = C->Body().DeckZ + FCityUpstairs::Seat; const FVector G = E + D * (D.Z < -.02 ? FMath::Min((Z - E.Z) / D.Z, 700.) : 400.);
	const int32 g = AimedUp(700); const bool bGun = Kit.IsValidIndex(Slot) && Kit[Slot].Kind == ECityThing::Gun; const int32 s = bGun && g < 0 ? C->Attic.SeatNear(FVector2D(G), 170) : -1; bPutOk = s >= 0 && C->Attic.GunOn(s) < 0;
	if (GhostRoot) { GhostRoot->SetRelativeLocationAndRotation(g >= 0 || !bGun ? FVector(0, 0, -9000) : s >= 0 ? FVector(FCityUpstairs::SeatAt(s), Z + 1) : FVector(G.X, G.Y, Z), FRotator(0, s >= 0 ? FCityUpstairs::SeatYaw(s) : L.Y > 0 ? 90 : -90, 0)); if (GhostMat) GhostMat->SetVectorParameterValue(TEXT("Color"), bPutOk ? FLinearColor(.35f, .9f, .6f, .35f) : FLinearColor(1, .2f, .1f, .4f)); }
	if (g >= 0) Prompt = TEXT("[X] Pack this turret away"); else if (!bGun) { Prompt = TEXT("Only turrets go up here. Pick one, or look at one to pack it."); PromptColor = CWarn; } else if (!bPutOk) { Prompt = TEXT("Turrets stand on the round seats"); PromptColor = CWarn; } else if (C->Attic.HoistOf(s) < 0) { Prompt = TEXT("There is no edge belt under the lift on this side. Nothing will come up."); PromptColor = CWarn; }
	if (Pressed(EKeys::X) && g >= 0) { C->PackUp(g); ListKit(); SetGhost(); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); return; }
	if (Pressed(EKeys::LeftMouseButton))
	{
		if (!bPutOk) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); return; } const FCityPick K = Kit[Slot]; const FCityBuilt Own = K.Built >= 0 ? C->Rack[K.Built] : FCityBuilt(); if (K.Built >= 0) C->Rack.RemoveAt(K.Built); else --C->SpareGun[int(K.R)]; const int32 i = C->PutUp(K.R, s); if (K.Built >= 0) C->Dress(C->Upper[i], Own); ListKit(); GM->Fx->Play(TEXT("Wall_Hit"), 3, F.Out(FVector(FCityUpstairs::SeatAt(s), Z)), .5f, .05f, 3000); SetGhost();
	}
	if (Pressed(EKeys::RightMouseButton)) SetBuild(false);
}
void AWCCityPlayer::Build(float Dt)
{
	AWCCity* C = GM->City; const FCityFrame& F = C->Frame(); if (Where != ECityWhere::Aboard) { SetBuild(false); return; } static const FKey Num[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero}; for (int32 i = 0; i < 10; ++i) if (Pressed(Num[i]) && i < Kit.Num()) { Slot = i; Held = -1; }
	if (C->Attic.Up(L)) { BuildUp(); return; } const float Whl = float(Pressed(EKeys::MouseScrollUp)) - float(Pressed(EKeys::MouseScrollDown)); if (Whl != 0) Turn = Norm(Turn + Whl * 15); FVector At; LookAt = Aimed(900, &At); const bool bNone = Held < 0 && !Kit.IsValidIndex(Slot);
	// Free placement, on a quarter-metre rhythm unless you hold Shift. Belts keep to their own grid.
	const FVector E = F.In(Camera->GetComponentLocation()), D = F.DirIn(Camera->GetForwardVector()); const float DZ = C->Body().DeckZ; FVector G = D.Z < -.02 ? E + D * FMath::Min((DZ - E.Z) / D.Z, 900.) : E + D * 900; PutAt = FVector2D(G); if (!Down(EKeys::LeftShift)) { PutAt.X = FMath::RoundToDouble(PutAt.X / 25) * 25; PutAt.Y = FMath::RoundToDouble(PutAt.Y / 25) * 25; }
	SetGhost(); if (!bNone && Held < 0 && (Kit[Slot].Kind == ECityThing::Belt || Kit[Slot].Kind == ECityThing::Edge || Kit[Slot].Kind == ECityThing::Picker)) { BuildLine(Dt, FVector2D(G)); return; }
	if (!bNone) { const ECityThing K = Held >= 0 ? C->Things[Held].Kind : Kit[Slot].Kind; if (K == ECityThing::Silo || K == ECityThing::Jig || K == ECityThing::Returns) { Turn = FMath::RoundToFloat(Turn / 90) * 90; const FVector2D Lip = CityTurn(FVector2D(K == ECityThing::Jig ? AWCCity::Port : K == ECityThing::Returns ? 109 : 0, 0), Turn); PutAt += Lip; PutAt = FVector2D(FMath::RoundToDouble((PutAt.X + 50) / 100) * 100 - 50, FMath::RoundToDouble(PutAt.Y / 100) * 100) - Lip; }      // so the chute lands on a belt square
		if (CityPlotted(K)) { PutAt = C->SnapPlot(K, PutAt); const float Step = CityPaired(K) ? 180 : 90; Turn = Norm(FMath::RoundToFloat(Turn / Step) * Step + (CityOddOf(K) >= 0 ? PutAt.Y > 0 ? 90 : -90 : 0)); }
		if (CityRim(K))
		{
			// The ones that reach over the side stand with their face against the rail, whichever rail is nearest.
			const float ex = C->Body().HalfL - FMath::Abs(float(PutAt.X)), ey = C->Body().HalfW - FMath::Abs(float(PutAt.Y)), In = float(kCityThings[int(K)].Half.X) + 8; if (ex < ey) { PutAt.X = FMath::Sign(PutAt.X) * (C->Body().HalfL - In); Turn = PutAt.X > 0 ? 0 : 180; } else { PutAt.Y = FMath::Sign(PutAt.Y) * (C->Body().HalfW - In); Turn = PutAt.Y > 0 ? 90 : -90; }
		}
		// Guns step up to the rail and face the street by themselves.
		bool bTop = false; if (FVector2D Cn; K == ECityThing::Gun && C->bCorner)
		{
			// Up on a corner platform a turret stands wherever you like, and looks outward until you turn it.
			FVector2D On(PutAt); if (D.Z < -.02) On = FVector2D(E + D * FMath::Min((DZ + AWCCity::TubTop - E.Z) / D.Z, 900.)); float Yw = 0; if (AWCCity::Tub(On, &Cn, &Yw) && FVector2D::Distance(On, Cn) < 190) { FVector2D V = On - Cn; if (const double d = V.Size(); d > AWCCity::TubGun) V *= AWCCity::TubGun / d; else if (d < 24) V = FVector2D::ZeroVector; PutAt = Cn + V; if (!bTubTurn) Turn = Yw; bTop = true; }
		}
		if (Whl != 0) bTubTurn = true; if (!bTop) bTubTurn = false;
		if (!bTop && (K == ECityThing::Gun || K == ECityThing::Heavy) && Ship::OnWalk(PutAt)) { const float ex = C->Body().HalfL - FMath::Abs(float(PutAt.X)), ey = C->Body().HalfW - FMath::Abs(float(PutAt.Y)), Edge = K == ECityThing::Gun ? Ship::RimGun : 82.f; if (ex < ey) { PutAt.X = FMath::Sign(PutAt.X) * (C->Body().HalfL - Edge); Turn = PutAt.X > 0 ? 0 : 180; } else { PutAt.Y = FMath::Sign(PutAt.Y) * (C->Body().HalfW - Edge); Turn = PutAt.Y > 0 ? 90 : -90; } if (K == ECityThing::Heavy && C->bCorner) { FVector2D Cn; float Yw = 0; if (AWCCity::Tub(PutAt, &Cn, &Yw)) { PutAt = Cn; Turn = Yw; } } } const FVector2D H = kCityThings[int(K)].Half; const float s = FMath::Abs(FMath::Sin(FMath::DegreesToRadians(Turn))), c = FMath::Abs(FMath::Cos(FMath::DegreesToRadians(Turn))); const double ex = C->Body().HalfL - 8 - H.X * c - H.Y * s, ey = C->Body().HalfW - 8 - H.X * s - H.Y * c; if (!bTop && !(C->bCorner && K == ECityThing::Heavy && AWCCity::Tub(PutAt))) { PutAt.X = FMath::Clamp(PutAt.X, -ex, ex); PutAt.Y = FMath::Clamp(PutAt.Y, -ey, ey); } bPutOk = C->CanPut(K, PutAt, Turn, Held, &PutWhy); if (GhostRoot) { GhostRoot->SetRelativeLocationAndRotation(FVector(PutAt, DZ + 1 + ((K == ECityThing::Gun || K == ECityThing::Heavy) && C->OnTub(PutAt) ? AWCCity::TubTop : 0)), FRotator(0, Turn, 0)); if (GhostMat) GhostMat->SetVectorParameterValue(TEXT("Color"), bPutOk ? FLinearColor(.35f, .9f, .6f, .35f) : FLinearColor(1, .2f, .1f, .4f)); } }
	const bool bCan = LookAt >= 0 && Held < 0 && !C->Things[LookAt].Is(ECityThing::Depot) && !C->Things[LookAt].Is(ECityThing::Pad) && !C->Things[LookAt].Is(ECityThing::Dock) && !FCityCrane::Liftable(C->Things[LookAt].Kind) && !(C->Tower.Any() && C->Things[LookAt].Is(ECityThing::House)); if (bPutOk || bNone) Prompt = bCan ? FString::Printf(TEXT("[E] Move the %s     [X] Pack it away"), *FString(kCityThings[int(C->Things[LookAt].Kind)].Name).ToLower()) : bNone ? FString(TEXT("Nothing left to place. Look at something to move it, or buy more  [Tab]")) : FString(); else { Prompt = PutWhy; PromptColor = CWarn; if (bCan) Prompt += TEXT("     [E] Move it     [X] Pack it away"); }
	if (Pressed(EKeys::LeftMouseButton) && !bNone && !Place()) GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f); if (Pressed(EKeys::E)) { if (Held >= 0) Place(); else if (bCan) { Held = LookAt; Turn = C->Things[Held].Yaw; } } if (const int32 q = AimedCell(900); q >= 0 && LookAt < 0 && Held < 0 && C->Line.Is(q)) { Prompt = C->Line.C[q].bPicker ? TEXT("[X] Take the picker off") : TEXT("[X] Take up this metre     [Shift + X] Take up the whole run"); PromptColor = CPlain; if (Pressed(EKeys::X)) { if (Down(EKeys::LeftShift)) C->Line.TakeRun(q); else C->Line.Take(q); GM->Mobs->Forget(); ListKit(); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); } } if (Pressed(EKeys::X) && bCan && !C->Things[LookAt].Is(ECityThing::House)) { C->Pack(LookAt); LookAt = -1; ListKit(); GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); } if (Pressed(EKeys::RightMouseButton)) { if (Held >= 0) Held = -1; else SetBuild(false); }
}

// ---------------------------------------------------------------- every frame
void AWCCityPlayer::Tick(float Dt)
{
	Super::Tick(Dt); if (!GM || !GM->City || !GM->City->Things.Num()) return; auto* PC = Cast<APlayerController>(GetController()); const FCityFrame& F = GM->City->Frame();
	if (GM->Page != ECityPage::None || GM->bCam)
	{
		GM->City->bBack = false; GM->City->Gas = GM->City->Wheel = 0; if (GM->Page != ECityPage::None && Pressed(EKeys::Escape)) GM->Back(); GhostTap.Reset(); if (GM->CineOn()) { Camera->SetWorldLocationAndRotation(GM->CineAt, GM->CineLook); Camera->SetFieldOfView(GM->CineFov); HandNode->SetVisibility(false, true); Pail->SetVisibility(false, true); HandShown = -1; } if (!UGameplayStatics::IsGamePaused(this)) ShowCart(Dt); if (GM->Page != ECityPage::None || !GM->bCam) return; LastYaw = F.Yaw; return;
	}
	if (Pressed(EKeys::Escape)) { if (Open) SetOpen(0); else if (bFly) SetFly(false); else if (bMap) SetMap(false); else if (Panel) SetPanel(0); else if (bPaint) SetPaint(false); else if (bShop) SetShop(false); else if (bPlan) SetPlan(false); else if (bBuild) SetBuild(false); else if (Where == ECityWhere::Crane) TakeCrane(false); else GM->OpenPage(ECityPage::Pause); GhostTap.Reset(); return; }
	if (GM->City->bPaintAsk) SetPaint(true); if (GM->City->PanelAsk) SetPanel(GM->City->PanelAsk);
	GM->City->bBack = !bShop && !Busy() && Rides() && Where != ECityWhere::Crane && Down(EKeys::V); GM->City->Gas = GM->City->Wheel = 0; if (Where != ECityWhere::Helm) GM->City->bHand = false;
	if (Pressed(EKeys::Tab)) { SetPanel(0); if (Open) SetOpen(0); SetPaint(false); SetMap(false); SetShop(!bShop); } if (Pressed(EKeys::M) && !bShop && !Open && !bPaint && !bFly && !Panel) SetMap(!bMap); if (Pressed(EKeys::N) && !bShop && !Open && !bPaint && !bMap && !Panel) SetFly(!bFly); if (!Panel && !bShop && !Busy() && !bPlan && !bBuild) { if (Pressed(EKeys::K)) { SetPanel(2); GhostTap.Remove(EKeys::K); return; } if (Pressed(EKeys::T) && Where == ECityWhere::Cart && bDocked && Dock <= 0) { SetPanel(1); GhostTap.Remove(EKeys::T); return; } } if (UGameplayStatics::IsGamePaused(this)) return; Prompt.Reset(); PromptColor = CPlain; LookAt = -1; Near = -1;
	GM->City->Crane.bManned = Where == ECityWhere::Crane; GM->City->Crane.Push = FVector::ZeroVector; GM->City->Crane.Twist = 0;
	if (!bShop && !Busy() && Where != ECityWhere::Crane) { if (Pressed(EKeys::Q)) { SetPlan(!bPlan); if (bPlan && Where == ECityWhere::Gun) Where = ECityWhere::Aboard; } if (Pressed(EKeys::B)) SetBuild(!bBuild); if (Pressed(EKeys::F))
		{
			// From the wheel, F hands over to the beacons.
			AWCCity* C = GM->City; if (Where == ECityWhere::Helm && C->bHand && C->Hold != ECityHold::LastBite) { if (C->Route.IsValidIndex(C->Drive.Leg)) { C->bHand = false; C->bGo = true; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } else GM->Toast(TEXT("No beacons to follow. Plan a route first  [Q]")); } else C->ToggleGo();
		}
		if (Pressed(EKeys::C) && !GM->City->CallSkiff()) GM->Toast(GM->City->Skiff != ECitySkiff::Away ? TEXT("The courier is already on its way") : TEXT("Nothing spare to sell yet")); }
	HitMark = FMath::Max(0.f, HitMark - Dt); KillMark = FMath::Max(0.f, KillMark - Dt); Cool = FMath::Max(Cool - Dt, -Dt); Spread = FMath::Max(0.f, Spread - Dt * 1.6f); GunBusy = FMath::Max(0.f, GunBusy - Dt); Fade = FMath::Max(0.f, Fade - Dt * 1.3f); Act = FMath::Max(0.f, Act - Dt); if (GetWorld()->GetTimeSeconds() - HurtAt > 5) HP = FMath::Min(100.f, HP + 9 * (1 + Wear.Sum(FCityKit::Mend)) * Dt); if (Rides()) HP = FMath::Min(100.f, HP + 6 * GM->City->Perk(ECityThing::Chemist) * Dt);
	// The view turns with whatever you are standing on.
	const float Base = Where == ECityWhere::Cart ? CartYaw : Where == ECityWhere::Ground ? LastYaw : F.Yaw; float MX = 0, MY = 0; if (PC)
	{
		FRotator R = PC->GetControlRotation(); if (Where != ECityWhere::Ground && FMath::Abs(Norm(Base - LastYaw)) < 20) R.Yaw += Norm(Base - LastYaw); if (!bShop && !bPlan && !bMap && Panel != 2) { PC->GetInputMouseDelta(MX, MY); const float Tn = 1.6f * AWCPlayer::Sensitivity * Camera->FieldOfView / 85; R.Yaw += MX * Tn; R.Pitch = FMath::Clamp(Norm(float(R.Pitch)) + (AWCPlayer::bInvert ? -MY : MY) * Tn, -85.f, 85.f); } if (Where == ECityWhere::Cart && FMath::Abs(MX) < .1f && FMath::Abs(CartV) > 300) R.Yaw += Norm(CartYaw - float(R.Yaw)) * FMath::Min(1.f, Dt * .9f); PC->SetControlRotation(R);
	}
	LastYaw = Base; Sway = FMath::Vector2DInterpTo(Sway, FVector2D(FMath::Clamp(MX, -6.f, 6.f), FMath::Clamp(MY, -6.f, 6.f)), Dt, 9); WantFov = AWCPlayer::Fov; const ECityWhere Was = Where;
	if (Where == ECityWhere::Cart) { if (!bFly && !Panel) Drive(Dt); } else if (Where != ECityWhere::Gun && Where != ECityWhere::Helm && Where != ECityWhere::Crane && !bPlan && !Busy()) { if (Rung >= 0) Climb(Dt); else Walk(Dt); }
	if (Where != Was) LastYaw = Where == ECityWhere::Cart ? CartYaw : F.Yaw; const FRotator Vw = PC ? PC->GetControlRotation() : FRotator::ZeroRotator; SetActorLocation(Feet());
	if (Where == ECityWhere::Cart) { const FRotator Tilt(CartPitch, CartYaw, CartRoll); Camera->SetWorldLocationAndRotation(CartP + Tilt.RotateVector(Truck.Seat()) + FVector(0, 0, FMath::Sin(Spin * .02f) * FMath::Min(1.f, FMath::Abs(CartV) / 900) * 1.2f), FRotator(Vw.Pitch + CartPitch * .5f, Vw.Yaw, CartRoll * .4f)); WantFov = AWCPlayer::Fov + FMath::Clamp((CartV - 800) / 700, 0.f, 1.f) * 9; }
	else if (Where == ECityWhere::Helm) { HelmShown = FMath::FInterpTo(HelmShown, HelmBack, Dt, 7); const bool bHigh = GM->City->Tower.Down > 2; const FVector Eye = bHigh ? FVector(Ship::HouseX + 42, 36, GM->City->Body().DeckZ + FCityTower::Helm) : FVector(Ship::HouseX + 70, 0, 775); /* outside, look past the mast and not through it */ const FVector Aside = bHigh ? FRotationMatrix(FRotator(0, Vw.Yaw, 0)).GetScaledAxis(EAxis::Y) * FMath::Min(520.f, HelmShown * .31f) : FVector::ZeroVector; Camera->SetWorldLocationAndRotation(F.Out(Eye) + Aside - Vw.Vector() * HelmShown + FVector(0, 0, HelmShown * .22f), FRotator(Vw.Pitch, Vw.Yaw, 0)); }
	else if (Where == ECityWhere::Crane)
	{
		// Watching the hook from the air, as crane drivers wish they could.
		const FCityCrane& Q = GM->City->Crane; const FVector T = Q.Tip(); const FVector To(T.X, T.Y, FMath::Lerp(double(Q.Bottom()), T.Z + 120, .55)); CraneAt = FMath::VInterpTo(CraneAt, To, Dt, 9); CraneShown = FMath::FInterpTo(CraneShown, CraneBack, Dt, 7); const FVector At = F.Out(CraneAt); FVector E = At - Vw.Vector() * CraneShown; E.Z = FMath::Max(E.Z, GM->Field->HeightAt(E.X, E.Y) + 90.); Camera->SetWorldLocationAndRotation(E, (At - E).Rotation());
	}
	else if (Where != ECityWhere::Gun) { Camera->SetWorldLocationAndRotation(Feet() + FVector(0, 0, GEye + FMath::Abs(FMath::Cos(Bob)) * 2.2f), FRotator(Vw.Pitch, Vw.Yaw, 0)); }
	if (Open) Forge(Dt); else if (bFly) Fly(Dt); else if (bMap) ReadMap(Dt); else if (Panel) Panels(Dt); else if (bPaint) Painting(Dt); else if (bPlan) Plan(Dt); else if (Where == ECityWhere::Gun) Gunner(Dt); else if (Where == ECityWhere::Helm) Helm(Dt); else if (Where == ECityWhere::Crane) Hoist(Dt); else if (bBuild) Build(Dt); else { Use(Dt); Shoot(Dt); } if (!bBuild && GhostKey >= 0) SetGhost(); if (bPlan) GM->City->bHandSort = false;
	// The winch: always a way home.
	if (!bFly) if (Where == ECityWhere::Ground || (Where == ECityWhere::Cart && !bDocked) || (Where == ECityWhere::Aboard && !bDocked && FVector2D::Distance(FVector2D(L), FVector2D(GHatchAt())) < 130))
	{
		if (Where == ECityWhere::Ground && FVector::Dist2D(P, CartP) < 300 && !bDocked && !Truck.bWreck && Prompt.IsEmpty()) { Prompt = TEXT("[E] Get in the truck"); if (Pressed(EKeys::E) && Act <= 0) { Where = ECityWhere::Cart; LastYaw = CartYaw; } }
		if (Where == ECityWhere::Ground && Rung < 0 && Prompt.IsEmpty()) for (int32 k = 0; k < GM->City->Ladders.Num(); ++k) if (!GM->City->Ladders[k].bUp && FVector2D::Distance(FVector2D(F.In(P)), FVector2D(GM->City->Ladders[k].Foot(0))) < 190) { Prompt = TEXT("[E] Drop the ladder and climb aboard"); if (Pressed(EKeys::E) && Act <= 0) Grab(k); break; }
		if (Down(EKeys::R) && !bShop && Reload <= 0) { Winch += Dt; if (Winch > .35f) Prompt = TEXT("Winching home..."); if (Winch > 2) Home(false); } else Winch = 0;
	}
	GM->AtPump(Dt); GM->Rummage(Dt); ShowSelf(Dt);
	if (Panel && !Lantern) { Lantern = NewObject<UPointLightComponent>(this); Lantern->SetIntensityUnits(ELightUnits::Candelas); Lantern->SetIntensity(420); Lantern->SetLightColor(FLinearColor(1, .86f, .66f)); Lantern->SetAttenuationRadius(1400); Lantern->SetSourceRadius(24); Lantern->SetCastShadows(false); Lantern->SetAbsolute(true, true, true); Lantern->SetupAttachment(RootComponent); Lantern->RegisterComponent(); } if (Lantern) { Lantern->SetVisibility(Panel > 0); if (Panel) Lantern->SetIntensity(Panel == 1 ? 420 : 150 * FMath::Square(FMath::Max(.4f, MirrorFar))); if (Panel == 2) Lantern->SetWorldLocation(Camera->GetComponentLocation() + Camera->GetRightVector() * -190 * MirrorFar + FVector(0, 0, 120)); if (Panel == 1) Lantern->SetWorldLocation(CartP + FRotator(0, Vw.Yaw + 180 + 38, 0).Vector() * 430 + FVector(0, 0, 300)); }
	Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, WantFov, Dt, 14)); GM->Mobs->PlayerAt = Feet(); GM->Mobs->PlayerWhere = Fade > .4f || (Where == ECityWhere::Cart && bDocked) ? 0 : Rides() ? (L.Z > 380 && !GM->City->Tower.Up(L) && !GM->City->Attic.Up(L) ? 2 : 0) : 1;
	if (GM->bWatch) { Camera->SetWorldLocationAndRotation(GM->CineAt, GM->CineLook); Camera->SetFieldOfView(GM->CineFov); }
	ShowCart(Dt); ShowHands(Dt); GhostTap.Reset();
}

// ---------------------------------------------------------------- the gun in hand
bool AWCCityPlayer::FireHand(const FVector& Dir)
{
	const HandDef& D = Hand(); const Round Q = Mine(); if (Reload > 0 || Cool > 0) return false; if (Mag <= 0) { if (Pocket > 0) Reload = float(D.reload); else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f, .8f); return false; }
	--Mag; Cool += float(1 / D.shotsPerSec); GM->City->Noise(kRoundDefs[int(Q)].noise * .06f); const FCityLook& K = GHands[GM->City->Caliber][FMath::Min(GM->City->Level[4], 3)]; const FVector From = Camera->GetComponentLocation(), Mz = HandNode->GetComponentTransform().TransformPosition(FVector(K.Muzzle, 0, 0)), A = (Dir + FMath::VRand() * ((D.spread + Spread * .02f) * (1 - Wear.Sum(FCityKit::Steady)) * (Aim > .5f ? .35f : 1.f))).GetSafeNormal(); FVector End = From + A * 9000; GM->Field->Trace(From, A, 9000, End); { double Fr = 0; if (const int32 g = GM->Rigs ? GM->Rigs->Look(From, A, float(FVector::Dist(From, End)), &Fr) : -1; g >= 0) { End = From + A * Fr; GM->Rigs->Shot(g, float(D.damage) * D.maxHits * 1.5f, End); if (g == AWCRigs::Pirate) HitMark = .12f; } }
	TArray<FCityHit> Hs; GM->Mobs->HitRay(From, A, D.maxHits, float(D.damage), Hs, 7); bool bK = false; for (auto& h : Hs) { GM->Fx->Blood(h.Point, A); bK |= h.bKilled; HitMark = .12f; } if (bK) KillMark = .22f; if (Hs.Num()) GM->Fx->Play(TEXT("Impact_Flesh"), 5, Hs[0].Point, .6f, .05f, 5000); else { GM->Fx->Dust(End, 30); GM->Fx->Play(TEXT("Impact_Dirt"), 5, End, .3f, .07f, 4000); }
	GM->Fx->Tracer(Mz, Hs.Num() >= D.maxHits ? Hs.Last().Point : End, WCA::RoundColor(Q) * .4f + FLinearColor(1, .6f, .3f) * .6f, 2.2f); GM->Fx->Flash(Mz, A, Q == Round::Slug ? .7f : .42f, true); GM->Fx->Play(Q == Round::R9mm ? TEXT("SMG_9mm") : Q == Round::R556 ? TEXT("Rifle_556") : TEXT("Shotgun"), Q == Round::R9mm ? 3 : 4, Mz, .7f, .02f, 9000);
	if (!(GM->City->Caliber == 2 && GM->City->Level[4] == 0)) GM->Fx->Casing(Q, HandNode->GetComponentLocation() + A * 10 + FVector(0, 0, 4), Camera->GetRightVector() * Rng.FRandRange(110.f, 190.f) + FVector(0, 0, 90), Feet().Z); Kick += (Q == Round::Slug ? 1.5f : .5f) * (Aim > .5f ? .7f : 1.f); Slide = 1; Spread = FMath::Min(1.f, Spread + .16f); GunBusy = 2.2f; if (Mag <= 0 && Pocket > 0) Reload = float(D.reload) * (1 - Wear.Sum(FCityKit::Quick)) + .1f; return true;
}
void AWCCityPlayer::Shoot(float Dt)
{
	const HandDef& D = Hand(); if (Reload > 0 && (Reload -= Dt) <= 0) { const int32 n = FMath::Min(D.magazine - Mag, Pocket); Mag += n; Pocket -= n; } if (Pocket + Mag <= 0 && (LoadT += Dt) > 1.6f && Where != ECityWhere::Cart) { LoadT = 0; Pocket = 1; Reload = .25f; }
	const bool bFree = !bShop && BoxN == 0 && !GM->City->bHandSort && Where != ECityWhere::Cart, bRun = Down(EKeys::LeftShift) && !Down(EKeys::LeftMouseButton) && !Down(EKeys::RightMouseButton); if (bFree && Pressed(EKeys::R) && Reload <= 0 && Mag < D.magazine && Pocket > 0) Reload = float(D.reload) * (1 - Wear.Sum(FCityKit::Quick));
	const bool bAim = bFree && Down(EKeys::RightMouseButton); Aim = FMath::FInterpTo(Aim, bAim && Reload <= 0 ? 1.f : 0.f, Dt, 14); if (bAim) WantFov = AWCPlayer::Fov * .68f; if (bFree && !bRun && (D.automatic ? Down(EKeys::LeftMouseButton) : Pressed(EKeys::LeftMouseButton))) for (int32 i = 0; i < 3 && Cool <= 0; ++i) if (!FireHand(Camera->GetForwardVector()) || !D.automatic) break;
	if (Kick > 0) if (auto* PC = Cast<APlayerController>(GetController())) { FRotator R = PC->GetControlRotation(); R.Pitch = FMath::Clamp(Norm(float(R.Pitch)) + Kick * Dt * 9, -85.f, 85.f); PC->SetControlRotation(R); } if (Aim > .5f || GunBusy > 1.6f) Prompt.Reset(); Kick = FMath::FInterpTo(Kick, 0, Dt, 13); bLow = bRun || GM->City->bHandSort || BoxN > 0;
}
void AWCCityPlayer::BuildHand()
{
	const int32 T = FMath::Min(GM->City->Level[4], 3), Key = GM->City->Caliber * 10 + T; if (Key == HandShown) return; if (HandShown >= 0 && Key > HandShown) { Mag = Hand().magazine; Pocket = PocketMax(); } HandShown = Key; for (auto& Pa : HandParts) if (Pa) Pa->DestroyComponent(); HandParts.Reset(); const FString N = GHands[GM->City->Caliber][T].Name;
	auto Add = [&](USceneComponent* Pa, const FString& X) { if (!WCA::Mesh(X)) return; auto* C = WCA::AddMesh(this, Pa, X, FTransform::Identity); C->SetCastShadow(false); HandParts.Add(C); }; Add(HandNode, N); Add(HandSlide, N + TEXT("_Slide")); Add(HandMag, N + TEXT("_Mag")); HandMag->SetRelativeRotation(FRotator::ZeroRotator); HandSlide->SetRelativeRotation(FRotator::ZeroRotator); Slide = 0;
}
void AWCCityPlayer::ShowHands(float Dt)
{
	BuildHand(); const bool bShow = !bPlan && !Busy() && Where != ECityWhere::Gun && Where != ECityWhere::Helm && Where != ECityWhere::Crane && Where != ECityWhere::Cart && !bBuild; BoxUp = FMath::FInterpTo(BoxUp, BoxN > 0 ? 1.f : 0.f, Dt, 8); HandNode->SetVisibility(bShow, true); const bool bPail = bShow && BoxUp > .02f; Pail->SetVisibility(bPail, true); for (int32 k = 0; k < 5; ++k) PailSets[k]->SetVisibility(bPail && AWCCity::BinRound(k) == Box);
	Pail->SetRelativeLocationAndRotation(FVector(55, -14 + FMath::Sin(Bob) * .7f, FMath::Lerp(-100.f, -50.f, BoxUp) + FMath::Abs(FMath::Cos(Bob)) * 1.1f), FRotator(9, 0, FMath::Sin(Bob) * 1.5f)); if (!bShow) return;
	const FCityLook& K = GHands[GM->City->Caliber][FMath::Min(GM->City->Level[4], 3)]; const float Rt = float(Hand().reload), Re = Reload > 0 ? FMath::Clamp(1 - Reload / Rt, 0.f, 1.f) : 1.f, Dip = Reload > 0 ? FMath::Sin(FMath::Min(1.f, Re * 1.05f) * PI) : 0.f; GunUp = FMath::FInterpTo(GunUp, bLow || bShop ? 0.f : 1.f, Dt, 9); Slide = FMath::Max(0.f, Slide - Dt * 11);
	const FVector Hip(K.bShort ? 40 : 30, K.bShort ? 13 : 12, K.bShort ? -15 : -17), Sight(K.bShort ? 40 : 36, 0, -K.Sight), Lo(24, 15, -52); FVector Q = FMath::Lerp(FMath::Lerp(Lo, Hip, GunUp), Sight, Aim); FRotator R(FMath::Lerp(-38.f, 0.f, GunUp), FMath::Lerp(-24.f, 0.f, GunUp), 0);
	Q += FVector(-Kick * 3.2f, FMath::Sin(Bob) * .7f * (1 - Aim * .8f) - Sway.X * .25f, FMath::Abs(FMath::Cos(Bob)) * .7f * (1 - Aim * .8f) - Dip * 9 + Kick * .3f - Sway.Y * .2f); R.Pitch += Kick * 2.2f - Dip * 16; R.Roll = Dip * 24 - Sway.X * .7f; R.Yaw += Dip * 10; HandNode->SetRelativeLocationAndRotation(Q, R);
	const bool bBreak = GM->City->Caliber == 2 && GM->City->Level[4] == 0; const float Bolt = Slide > 0 ? FMath::Sin(Slide * PI) : 0.f;
	if (bBreak) { const float Gape = Reload > 0 ? FMath::Clamp(FMath::Min(Re * 5, (1 - Re) * 5), 0.f, 1.f) : 0.f; const FVector Hinge(12, 0, -3); const FRotator Tip(-34 * Gape, 0, 0); HandSlide->SetRelativeLocationAndRotation(Hinge - Tip.RotateVector(Hinge), Tip); HandMag->SetRelativeLocationAndRotation(Hinge - Tip.RotateVector(Hinge), Tip); if (Reload > 0 && Re > .25f && Re < .6f) HandMag->SetVisibility(false, true); }
	else { HandSlide->SetRelativeLocation(FVector(-K.Travel * (Mag <= 0 && K.bShort ? 1.f : Bolt), 0, 0)); const float Out = Reload > 0 ? FMath::Clamp(FMath::Min((Re - .12f) * 6, (.78f - Re) * 6), 0.f, 1.f) : 0.f; HandMag->SetRelativeLocation(FVector(-2 * Out, 0, -24 * Out)); if (Reload > 0 && Re > .3f && Re < .55f) HandMag->SetVisibility(false, true); }
}
