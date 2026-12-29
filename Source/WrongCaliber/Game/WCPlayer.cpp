#include "Game/WCPlayer.h"
#include "Misc/ConfigCacheIni.h"
#include "Game/WCFx.h"
#include "Game/WCGameMode.h"
#include "Game/WCHorde.h"
#include "Game/WCPile.h"
#include "Game/WCYard.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
using namespace wc;

float AWCPlayer::Sensitivity = 1, AWCPlayer::Fov = 85; bool AWCPlayer::bInvert = false;

// How each held gun sits in the hand: muzzle, sight height above the bore, how far the moving part travels, and whether one hand is enough.
struct FHandLook { const TCHAR* Name; const TCHAR* Stand; float Muzzle, Sight, Travel; bool bShort; };
static const FHandLook GHands[3][kHandTiers] = {
	{{TEXT("H556_1"), TEXT("Rifle"), 60.6f, 6.5f, 3.5f, false}, {TEXT("H556_2"), TEXT("Rifle"), 50.1f, 6.0f, 3.5f, false}, {TEXT("H556_3"), TEXT("Rifle"), 55.7f, 6.0f, 3.5f, false}, {TEXT("H556_4"), TEXT("Rifle"), 71.2f, 6.0f, 3.5f, false}},
	{{TEXT("H9_1"), TEXT("SMG"), 15.0f, 2.0f, 4.0f, true}, {TEXT("H9_2"), TEXT("SMG"), 20.35f, 2.0f, 4.0f, false}, {TEXT("H9_3"), TEXT("SMG"), 35.35f, 3.9f, 4.0f, false}, {TEXT("H9_4"), TEXT("SMG"), 37.3f, 4.4f, 4.0f, false}},
	{{TEXT("H12_1"), TEXT("Shotgun"), 64.2f, 2.7f, 0.0f, false}, {TEXT("H12_2"), TEXT("Shotgun"), 65.0f, 3.5f, 6.0f, false}, {TEXT("H12_3"), TEXT("Shotgun"), 70.4f, 3.5f, 3.5f, false}, {TEXT("H12_4"), TEXT("Shotgun"), 67.0f, 6.0f, 3.5f, false}}};

AWCPlayer::AWCPlayer()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true;
	GetCapsuleComponent()->InitCapsuleSize(30, 88);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera")); Camera->SetupAttachment(GetCapsuleComponent()); Camera->SetRelativeLocation(FVector(0, 0, 76)); Camera->bUsePawnControlRotation = true; Camera->SetFieldOfView(85);
	auto* M = GetCharacterMovement(); M->MaxWalkSpeed = 520; M->JumpZVelocity = 420; M->MaxAcceleration = 3600; M->BrakingDecelerationWalking = 2600; M->AirControl = .4f; M->MaxStepHeight = 54; M->SetWalkableFloorAngle(50);
	bUseControllerRotationYaw = true;
}

void AWCPlayer::BeginPlay()
{
	Super::BeginPlay(); Rng.Initialize(3); GM = AWCGameMode::Get(this);
	GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("MouseSpeed"), Sensitivity, GGameUserSettingsIni); GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("Fov"), Fov, GGameUserSettingsIni); GConfig->GetBool(TEXT("WrongCaliber"), TEXT("Invert"), bInvert, GGameUserSettingsIni);
	Pail = WCA::AddMesh(this, Camera, TEXT("Bucket"), FTransform(FRotator(-4, 0, 0), FVector(47, -26, -80))); Bail = WCA::AddMesh(this, Pail, TEXT("Bucket_Handle"), FTransform(FVector(0, 0, 22.2)));
	auto* Glove = WCA::AddMesh(this, Bail, TEXT("Hand_Bucket"), FTransform::Identity);
	for (auto* C : {Pail.Get(), Bail.Get(), Glove}) C->SetCastShadow(false);
	for (int32 r = 0; r < kRounds; ++r)
	{
		const FString A = FString(TEXT("Rounds_")) + WCA::RoundId(Round(r)), B = FString(TEXT("Ammo_")) + WCA::RoundId(Round(r)); auto* C = WCA::AddInstanced(this, Pail, WCA::Mesh(WCA::Best({*A, *B})), false, false);
		TArray<FTransform> H; H.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), 70); C->AddInstances(H, false, false, false); PailRounds.Add(C);
	}
	auto Node = [&](USceneComponent* P) { USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->RegisterComponent(); return C; };
	Hand = Node(Camera); HandSlide = Node(Hand); HandMag = Node(Hand); if (GetController()) GetController()->SetControlRotation(FRotator(-2, 180, 0));
}

void AWCPlayer::Fresh() { if (!GM) GM = AWCGameMode::Get(this); Bucket.fill(0); bSortedLoad = false; ManGun(false); SetPlan(false); bShopOpen = false; HandShown = -1; Mag = GM->Rules.Hand().magazine; Pocket = PocketMax() / 2; EmpBox = 0; Heat = 0; bHot = false; Reload = 0; PailShown = -1; }
bool AWCPlayer::Down(const FKey& K) const { auto* PC = Cast<APlayerController>(GetController()); return Ghost.Contains(K) || (PC && PC->IsInputKeyDown(K)); }
bool AWCPlayer::Pressed(const FKey& K) const { auto* PC = Cast<APlayerController>(GetController()); return GhostTap.Contains(K) || (PC && PC->WasInputKeyJustPressed(K)); }
void AWCPlayer::DisableForShots() { GetCharacterMovement()->DisableMovement(); }
void AWCPlayer::SyncCursor()
{
	auto* PC = Cast<APlayerController>(GetController()); if (!PC) return; if (!GM) GM = AWCGameMode::Get(this); const bool b = bPlan || bShopOpen || GM->Page != EWCPage::None; PC->bShowMouseCursor = b;
	if (b) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)); else PC->SetInputMode(FInputModeGameOnly());
}
void AWCPlayer::SetShop(bool b) { bShopOpen = b; if (b) SetPlan(false); SyncCursor(); }
void AWCPlayer::ManGun(bool bOn)
{
	if (bOn == bOnGun || (bOn && GM->Rules.Get().emplacement < 0)) return;
	bOnGun = bOn; if (bOn) { SetPlan(false); CancelTool(); GetCharacterMovement()->DisableMovement(); if (GetController()) GetController()->SetControlRotation(FRotator(-3, 0, 0)); GM->Say(TEXT("manGun"), 40); }
	else { GetCharacterMovement()->SetMovementMode(MOVE_Walking); Camera->SetRelativeLocation(FVector(0, 0, 76)); }
}

// ---------------------------------------------------------------- requests
int32 AWCPlayer::Scoop(const FVector& At, int32 Want)
{
	if (bSortedLoad && InBucket() > 0) return 0;
	bSortedLoad = false; Want = FMath::Min(Want, GM->Rules.BucketSize() - InBucket()); int32 n = 0;
	for (; n < Want && GM->Pile->CanDig(At, GM->Rules); ++n)
	{
		Round R; Result Res = GM->Rules.Dig(FMath::Min(GM->Pile->LayerAt(At), GM->Rules.DeepestLayer()), Rng.FRand(), R); for (int32 k = 0; k < kLayers && Res != Result::Ok; ++k) Res = GM->Rules.Dig(k, Rng.FRand(), R);
		if (Res != Result::Ok) break;
		++Bucket[int(R)]; GM->Yard->Toss(R, At + FVector(Rng.FRandRange(-20.f, 20.f), Rng.FRandRange(-20.f, 20.f), 8), Pail->GetComponentLocation() + FVector(0, 0, 18), .28f, 22); GM->Pile->Dig(At, 1, GM->Rules);
	}
	return n;
}
int32 AWCPlayer::PocketMax() const { return GM->Rules.Hand().magazine * 6; }

// A shot from the yard stops in the wall. Through the chain link it does not.
bool AWCPlayer::Wall(const FVector& From, const FVector& Dir, FVector& Hit) const
{
	if (From.X > 0 || Dir.X < .01) return false; const FVector P = From + Dir * (-From.X / Dir.X); if (P.Z > AWCYard::ParapetZ - 6 || !GM->Rules.HasWall(FMath::FloorToInt32((P.Y + 2400) / 400))) return false;
	Hit = P - Dir * 40; return true;
}
void AWCPlayer::Tracer(const FVector& From, const FVector& To, Round R, float W) { GM->Fx->Tracer(From, To, WCA::RoundColor(R) * .4f + FLinearColor(1, .6f, .3f) * .6f, W); }

bool AWCPlayer::FireHand(const FVector& Dir)
{
	Rules& R = GM->Rules; const HandDef& D = R.Hand(); const Round Q = HandRound(R.Get().start); if (Reload > 0 || Cool > 0) return false;
	if (Mag <= 0) { if (Pocket > 0) Reload = float(D.reload); else GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f, .8f); return false; }
	--Mag; Cool += float(1 / D.shotsPerSec); R.Noise(GetActorLocation().Y, Q, .6); const FHandLook& L = GHands[R.Get().start][R.Get().handTier];
	const FVector From = Camera->GetComponentLocation(), Muzzle = Hand->GetComponentTransform().TransformPosition(FVector(L.Muzzle, 0, 0)); const float Wide = (D.spread + Spread * .02f) * (Aimed > .5f ? .35f : 1.f); const FVector Aim = (Dir + FMath::VRand() * Wide).GetSafeNormal();
	FVector End = From + Aim * 9000, Block; const bool bWall = Wall(From, Aim, Block); if (bWall) End = Block; else for (float t = 200; t < 9000; t += 60) { const FVector P = From + Aim * t; if (P.X > 100 ? P.Z < WCHillZ(P.X, P.Y) : P.Z < 0) { End = P; break; } }
	TArray<FWCHit> Hits; if (!bWall) GM->Horde->HitRay(From, Aim, D.maxHits, float(D.damage), Hits, 7); int32 Kills = 0; for (const FWCHit& H : Hits) { GM->Fx->Blood(H.Point, Aim); Kills += H.bKilled; HitMark = .12f; } if (Kills) KillMark = .22f;
	if (Hits.Num()) GM->Fx->Play(TEXT("Impact_Flesh"), 5, Hits[0].Point, .6f, .05f, 5000); else { GM->Fx->Dust(End, 30); GM->Fx->Play(TEXT("Impact_Dirt"), 5, End, .3f, .07f, 4000); }
	Tracer(Muzzle, Hits.Num() >= D.maxHits ? Hits.Last().Point : End, Q, 2.2f); GM->Fx->Flash(Muzzle, Aim, Q == Round::Slug ? .7f : .42f, true); GM->Fx->Play(Q == Round::R9mm ? TEXT("SMG_9mm") : Q == Round::R556 ? TEXT("Rifle_556") : TEXT("Shotgun"), Q == Round::R9mm ? 3 : 4, Muzzle, .7f, .02f, 9000);
	const FVector Side = Camera->GetRightVector(); if (!(R.Get().start == 2 && R.Get().handTier == 0)) GM->Fx->Casing(Q, Hand->GetComponentLocation() + Aim * 10 + FVector(0, 0, 4), Side * Rng.FRandRange(110.f, 190.f) + FVector(0, 0, Rng.FRandRange(60.f, 120.f)));
	const float Punch = Q == Round::Slug ? 1.5f : Q == Round::R9mm ? .45f : .5f; Kick += Punch * (Aimed > .5f ? .7f : 1.f); Slide = 1; Spread = FMath::Min(1.f, Spread + .16f); GunBusy = 2.2f; if (Mag <= 0 && Pocket > 0) Reload = float(D.reload) + .1f;
	return true;
}

bool AWCPlayer::FireEmplacement(const FVector& Dir)
{
	Rules& R = GM->Rules; const State& S = R.Get(); const EmplacementDef& D = kEmplacementDefs[S.emplacement]; if (bHot || Cool > 0) return false;
	if (EmpBox <= 0) { EmpBox = R.DrawAt(D.round, S.emplacementY, D.round == Round::Rail ? 1 : 10) * (D.round == Round::Rail ? 1 : S.emplacement == 3 ? 6 : 4); if (EmpBox <= 0) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .2f, .8f); return false; } }
	SinceShot = 0; --EmpBox; Cool += float(1 / D.shotsPerSec); FWCGunRig& Rig = GM->Yard->Emplacement(); Rig.Kick(); R.Noise(S.emplacementY, D.round); Heat += float(D.heat / R.Cooling()); if (Heat >= 1) { Heat = 1; bHot = true; GM->Fx->PlayUI(TEXT("Error_Buzz"), .3f); }
	const FVector From = Camera->GetComponentLocation(), Muzzle = Rig.Muzzle(), Aim = (Dir + FMath::VRand() * (D.round == Round::Rail ? .0005 : .005 + Heat * .007)).GetSafeNormal(); FVector End = From + Aim * 12000; for (float t = 200; t < 12000; t += 60) { const FVector P = From + Aim * t; if (P.X > 100 && P.Z < WCHillZ(P.X, P.Y)) { End = P; break; } }
	TArray<FWCHit> Hits; int32 Kills = 0; GM->Horde->HitRay(From, Aim, D.maxHits, float(D.damage), Hits, D.round == Round::Rail ? 60.f : 7.f); for (const FWCHit& H : Hits) { GM->Fx->Blood(H.Point, Aim); Kills += H.bKilled; HitMark = .12f; } if (Kills) KillMark = .22f;
	if (Hits.Num()) GM->Fx->Play(TEXT("Impact_Flesh"), 5, Hits[0].Point, .6f, .05f, 5000); else { GM->Fx->Dust(End, 40); GM->Fx->Play(TEXT("Impact_Dirt"), 5, End, .4f, .07f, 4000); }
	const FVector Right = FRotationMatrix(Aim.Rotation()).GetScaledAxis(EAxis::Y);
	if (D.round == Round::Rail) { GM->Fx->Beam(Muzzle, From + Aim * 11000, FLinearColor(.35f, .8f, 1), 20, .5f); GM->Fx->Play(TEXT("Rail_Discharge"), 4, Muzzle, 1, .05f, 16000); }
	else { Tracer(Muzzle, Hits.Num() >= D.maxHits ? Hits.Last().Point : End, D.round, D.round == Round::R50 ? 5.f : 3.2f); GM->Fx->Play(D.round == Round::R50 ? TEXT("Heavy_50") : TEXT("MachineGun_762"), 4, Muzzle, .75f, S.emplacement == 3 ? .05f : .02f, 12000); GM->Fx->Casing(D.round, Rig.Pitch->GetComponentLocation() + Right * 14, Right * Rng.FRandRange(110.f, 200.f) + FVector(-20, 0, Rng.FRandRange(10.f, 70.f))); }
	GM->Fx->Flash(Muzzle, Aim, D.round == Round::R50 ? 1.1f : D.round == Round::Rail ? 1.6f : .75f, true); Kick += D.round == Round::Rail ? 2.4f : S.emplacement == 3 ? .12f : D.round == Round::R50 ? .5f : .18f; return true;
}

// ---------------------------------------------------------------- every frame
void AWCPlayer::Tick(float Dt)
{
	Super::Tick(Dt); if (!GM || !GM->Yard) return; auto* PC = Cast<APlayerController>(GetController());
	if (GM->Page != EWCPage::None || GM->bBot || GM->CineOn())
	{
		if (!GM->bBot && Pressed(EKeys::Escape)) GM->Back();
		GhostTap.Reset(); if (GM->CineOn()) { Camera->bUsePawnControlRotation = false; Camera->SetWorldLocationAndRotation(GM->CineAt, GM->CineLook); Camera->SetFieldOfView(GM->CineFov); Pail->SetVisibility(false, true); Hand->SetVisibility(false, true); HandShown = -1; } else if (GM->bBot) { ShowHands(Dt); }
		return;
	}
	if (Pressed(EKeys::Escape)) { if (bShopOpen) SetShop(false); else if (Tool != Kind::None) CancelTool(); else if (bPlan && GM->Rules.Get().phase == Phase::Work) SetPlan(false); else GM->OpenPage(EWCPage::Pause); GhostTap.Reset(); return; }
	if (Pressed(EKeys::Tab) && GM->Rules.Get().phase == Phase::Work && !bOnGun) SetShop(!bShopOpen);
	if (Pressed(EKeys::B) && GM->Rules.Get().phase == Phase::Work) { if (bOnGun) ManGun(false); SetPlan(!bPlan); }
	if (UGameplayStatics::IsGamePaused(this)) return;
	HitMark = FMath::Max(0.f, HitMark - Dt); KillMark = FMath::Max(0.f, KillMark - Dt); Cool = FMath::Max(Cool - Dt, -Dt); SinceShot += Dt; Heat = FMath::Max(0.f, Heat - Dt * (SinceShot > .35f ? .24f : .05f) * float(GM->Rules.Cooling())); if (bHot && Heat < .3f) bHot = false;
	Spread = FMath::Max(0.f, Spread - Dt * 1.6f); GunBusy = FMath::Max(0.f, GunBusy - Dt); Prompt.Reset(); PromptColor = FLinearColor(.86f, .82f, .72f); bCanDig = false; float MX = 0, MY = 0;
	if (PC && !bShopOpen && !bPlan)
	{
		PC->GetInputMouseDelta(MX, MY); const float Zoom = Camera->FieldOfView / 85; FRotator R = PC->GetControlRotation(); const float Turn = 1.6f * Sensitivity * Zoom; R.Yaw += MX * Turn; R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch) + (bInvert ? -MY : MY) * Turn, -85.f, 85.f); PC->SetControlRotation(R);
	}
	Sway = FMath::Vector2DInterpTo(Sway, FVector2D(FMath::Clamp(MX, -6.f, 6.f), FMath::Clamp(MY, -6.f, 6.f)), Dt, 9);
	if (!bPlan && !Camera->bUsePawnControlRotation) { Camera->bUsePawnControlRotation = true; if (!bOnGun) Camera->SetRelativeLocation(FVector(0, 0, 76)); }        // after a screen or the plan has borrowed the camera
	Camera->PostProcessSettings.bOverride_AutoExposureBias = true; Camera->PostProcessSettings.AutoExposureBias = bPlan ? 1.1f : 0.f;
	if (bPlan) Plan(Dt); else if (bOnGun) AtGun(Dt); else OnFoot(Dt);
	if (!bPlan && Tool == Kind::None && CellsOk && GhostKey != -2) { DrawGhost({}, true); }
	Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, WantFov, Dt, 14)); ShowHands(Dt); GhostTap.Reset();
}

void AWCPlayer::AtGun(float Dt)
{
	auto* PC = Cast<APlayerController>(GetController()); if (!PC) return; Rules& G = GM->Rules; const State& S = G.Get(); FWCGunRig& Rig = GM->Yard->Emplacement(); if (S.emplacement < 0) { ManGun(false); return; }
	// The gun and whoever is behind it roll along the deck together.
	const float Push = float(Down(EKeys::D)) - float(Down(EKeys::A)); static float Roll = 0; Roll = FMath::FInterpTo(Roll, Push * 330, Dt, 4); if (!bShopOpen && FMath::Abs(Roll) > 2) { G.SlideEmplacement(Roll * Dt); StepDist += FMath::Abs(Roll) * Dt; if (StepDist > 120) { StepDist = 0; GM->Fx->Play(TEXT("Footstep_Concrete"), 6, GetActorLocation(), .25f, .1f, 1500); } }
	const FVector At = GM->Yard->EmplacementAt(); SetActorLocation(At + FVector(-34, 0, 90), false, nullptr, ETeleportType::TeleportPhysics);
	FRotator R = PC->GetControlRotation(); R.Yaw = FMath::Clamp(FRotator::NormalizeAxis(R.Yaw), -72.f, 72.f); R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch) + Kick * Dt * 5, -38.f, 24.f); R.Roll = 0; Kick = FMath::FInterpTo(Kick, 0, Dt, 18); PC->SetControlRotation(R); Rig.Aim(R.Yaw, R.Pitch); if (Rig.Feed) Rig.Feed->SetVisibility(EmpBox > 0 || G.HopperFor(kEmplacementDefs[S.emplacement].round, S.emplacementY) >= 0, true);
	static const float Sights[] = {14.8f, 14.8f, 27, 23.2f, 40}; const bool bAim = Down(EKeys::RightMouseButton); Aimed = FMath::FInterpTo(Aimed, bAim ? 1.f : 0.f, Dt, 14); const FVector Off(S.emplacement == 4 ? -120 : S.emplacement >= 2 ? -88 : FMath::Lerp(-76.f, -58.f, Aimed), 0, Sights[S.emplacement] + FMath::Lerp(9.f, .3f, Aimed)); Camera->SetWorldLocation(At + FVector(0, 0, 143) + R.RotateVector(Off + FVector(-Kick * 1.5f, 0, 0)));
	WantFov = Down(EKeys::RightMouseButton) ? 46.f : Fov - 5; if (!bShopOpen && Down(EKeys::LeftMouseButton)) for (int32 i = 0; i < 5 && Cool <= 0; ++i) if (!FireEmplacement(R.Vector())) break;
	const Round Q = kEmplacementDefs[S.emplacement].round; if (EmpBox <= 0 && G.HopperFor(Q, S.emplacementY) < 0) { Prompt = FString::Printf(TEXT("Needs a %s hopper within six metres"), *WCA::RoundName(Q).ToString()); PromptColor = FLinearColor(1, .5f, .3f); } else Prompt = TEXT("[A] [D] Roll the gun     [E] Step away");
	if (!bShopOpen && Pressed(EKeys::E)) { ManGun(false); WantFov = Fov; }
}

void AWCPlayer::OnFoot(float Dt)
{
	Rules& R = GM->Rules; const State& S = R.Get(); const bool bBusy = bShopOpen; const FVector Me = GetActorLocation(), Feet = Me - FVector(0, 0, 88), Eye = Camera->GetComponentLocation(), Fwd = Camera->GetForwardVector(); const HandDef& D = R.Hand();
	const bool bRun = Down(EKeys::LeftShift) && !Down(EKeys::LeftMouseButton) && !Down(EKeys::RightMouseButton);
	if (!bBusy)
	{
		const FRotator Y(0, GetControlRotation().Yaw, 0); AddMovementInput(Y.Vector(), float(Down(EKeys::W)) - float(Down(EKeys::S))); AddMovementInput(FRotationMatrix(Y).GetScaledAxis(EAxis::Y), float(Down(EKeys::D)) - float(Down(EKeys::A)));
		GetCharacterMovement()->MaxWalkSpeed = bRun ? 820 : 540; if (Pressed(EKeys::SpaceBar)) Jump();
	}
	const float V = float(GetVelocity().Size2D()); if (GetCharacterMovement()->IsMovingOnGround()) { StepDist += V * Dt; Bob += V * Dt * .016f; if (StepDist > 190) { StepDist = 0; GM->Fx->Play(TEXT("Footstep_Concrete"), 6, Feet, .22f, .1f, 1500); } }

	// Carrying a machine: nothing else until it is down.
	if (Held >= 0)
	{
		if (Held >= S.nThings) { CancelTool(); return; }
		FVector G = Me + Fwd * 220; if (!IsTurret(Tool)) { if (Fwd.Z < -.05) G = Eye + Fwd * FMath::Min(-Eye.Z / Fwd.Z, 700.); } else G.Y = Me.Y + Fwd.Y * 120; if (Pressed(EKeys::R)) ToolDir = (ToolDir + 1) % 4;
		const bool bPut = !bBusy && (Pressed(EKeys::LeftMouseButton) || Pressed(EKeys::E)); AimPlan(G, bPut); if (Pressed(EKeys::RightMouseButton)) CancelTool(); Prompt = PlanNote.IsEmpty() ? FString(TEXT("[E] Put it down     [R] Turn     [Right mouse] Leave it")) : PlanNote; if (!bPlanOk) PromptColor = FLinearColor(1, .5f, .3f); WantFov = Fov; return;
	}

	const bool bUse = !bBusy && Down(EKeys::E); const float Rate = 22 + R.BucketSize() * .40f; MoveAcc = FMath::Min(MoveAcc + Rate * Dt, 8.f); int32 Moves = int32(MoveAcc);
	// The pile: looking at it raises the bucket, clicking fills it.
	FVector Hit; const bool bRoom = InBucket() < R.BucketSize() && !(bSortedLoad && InBucket() > 0); bool bScoop = false, bAtPile = false;
	if (GM->Pile->Trace(Eye, Fwd, 340, Hit))
	{
		bAtPile = true; bCanDig = GM->Pile->CanDig(Hit, R); Prompt = !bCanDig ? TEXT("Packed solid. Clear more of the layer above first.") : bRoom ? TEXT("[Left mouse] Scoop") : bSortedLoad ? TEXT("This load is already sorted. Put it down first.") : TEXT("Bucket full. Walk it past the bays.");
		if (bCanDig && bRoom && !bBusy && Down(EKeys::LeftMouseButton)) { bScoop = true; DigAcc += Dt * Rate; while (DigAcc >= 1) { DigAcc -= 1; if (!Scoop(Hit, 1)) break; } GM->Fx->Play(TEXT("Rounds_Scoop"), 4, Hit, .5f, .28f, 1500); }
	}
	ScoopPose = FMath::FInterpTo(ScoopPose, bScoop ? 1.f : 0.f, Dt, 9);

	// Whatever is close enough to touch.
	int32 Near = -1; float NearD = 1e9f; bool bStore = false; const Round Mine = HandRound(S.start); const FVector Mouth = Pail->GetComponentLocation() + FVector(0, 0, 18);
	for (int32 i = 0; i < S.nThings && Feet.Z < 90; ++i)
	{
		const Thing& T = S.things[i]; if (IsTurret(T.kind) || T.kind == Kind::Belt || T.kind == Kind::Gate || T.kind == Kind::Splitter) continue;
		const FVector At = GM->Yard->Where(T); int W, H; Rules::Dims(T.kind, T.dir, W, H); const float dx = FMath::Max(0.f, float(FMath::Abs(Feet.X - At.X)) - W * 50), dy = FMath::Max(0.f, float(FMath::Abs(Feet.Y - At.Y)) - H * 50), d = FMath::Sqrt(dx * dx + dy * dy); if (d > 190) continue;
		// Pour in anything that belongs here, without being asked.
		bool bPoured = false;
		if (Moves > 0 && InBucket() > 0 && (T.kind == Kind::Bay || T.kind == Kind::Scrap || T.kind == Kind::Hopper)) for (int32 r = 0; r < kRounds; ++r)
		{
			if (!Bucket[r] || (T.kind == Kind::Hopper && T.round != Round(r) && !(T.n == 0 && bSortedLoad)) || (T.kind == Kind::Bay && bSortedLoad && !Down(EKeys::RightMouseButton))) continue; if (T.kind == Kind::Bay && T.round != Round(r) && T.round != Round::Count) continue;
			const int32 Each = 1 + R.BucketSize() / 45, n = R.Put(i, Round(r), FMath::Min(Bucket[r], Each * Moves), bSortedLoad); if (n <= 0) continue;
			const int32 Went = FMath::DivideAndRoundUp(n, Each); Bucket[r] -= n; MoveAcc -= Went; Moves -= Went; bPoured = true; if (T.kind == Kind::Hopper) R.Learn(Lesson::Hopper); GM->Yard->Toss(Round(r), Mouth, At + FVector(Rng.FRandRange(-30.f, 30.f), Rng.FRandRange(-40.f, 40.f), T.kind == Kind::Hopper ? 110 : 60), .4f, 45); GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet, .3f, .3f, 1200); break;
		}
		if (InBucket() == 0) bSortedLoad = false;
		// Your own caliber tops up your pockets as you pass.
		if (!bPoured && T.round == Mine && T.n > 0 && Pocket < PocketMax() && (PocketTick += Dt) > .05f) { PocketTick = 0; Pocket = FMath::Min(PocketMax(), Pocket + 3 * R.Take(i, 1)); }
		// Offer it only if it is in front of the player, or nearly underfoot.
		const FVector2D To(At.X - Feet.X, At.Y - Feet.Y), Face = FVector2D(Fwd.X, Fwd.Y).GetSafeNormal(); bStore = true; if (FVector2D::DotProduct(To.GetSafeNormal(), Face) < .45) continue;
		if (d < NearD) { NearD = d; Near = i; }
	}
	bNearStore = bStore;
	if (Near >= 0 && !bAtPile)
	{
		const Thing& T = S.things[Near]; const FString Name = T.round == Round::Count ? FString() : WCA::RoundName(T.round).ToString();
		if (T.kind == Kind::Bay && T.n > 0 && (InBucket() == 0 || (bSortedLoad && Bucket[int(T.round)] == InBucket() && InBucket() < R.BucketSize())))
		{
			Prompt = FString::Printf(TEXT("[Hold E] Take %s for a hopper%s"), *Name, InBucket() ? TEXT("     [Right mouse] Put back") : TEXT("")); if (bUse && Moves > 0) { const int32 n = R.Take(Near, FMath::Min((1 + R.BucketSize() / 45) * Moves, R.BucketSize() - InBucket())); if (n) { bSortedLoad = true; Bucket[int(T.round)] += n; MoveAcc -= Moves; GM->Yard->Toss(T.round, GM->Yard->Where(T) + FVector(60, 0, 70), Mouth, .3f, 25); GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet, .3f, .3f, 1200); } }
		}
		else if (T.kind == Kind::Hopper) { Prompt = T.round == Round::Count ? FString(TEXT("Empty hopper. It takes the first caliber you give it.     [E] Move it")) : FString::Printf(TEXT("%s hopper  %d / %d     [E] Move it"), *Name, T.n, kHopperCap); if (!bBusy && Pressed(EKeys::E)) PickUp(Near); }
		else if (T.kind == Kind::Digger && GM->Yard->DiggerIdle()) { Prompt = TEXT("Nothing left within reach.     [E] Move it"); if (!bBusy && Pressed(EKeys::E)) PickUp(Near); }
	}
	// Clearing a jam by hand.
	if (Feet.Z < 90 && InBucket() < R.BucketSize()) for (int32 i = 0; i < S.nThings; ++i) if (IsLane(S.things[i].kind) && R.StuckWhy(i) == 2 && FVector::Dist2D(Feet, GM->Yard->Where(S.things[i])) < 190)
	{
		const Item& It = R.lanes[i].it[0]; if (InBucket() > 0 && bSortedLoad != It.sorted) { Prompt = TEXT("Empty your bucket, then clear this jam"); break; }
		Prompt = FString::Printf(TEXT("[E] Clear the jam: %s does not go there"), *WCA::RoundName(It.round).ToString()); PromptColor = FLinearColor(1, .55f, .25f); if (!bBusy && Pressed(EKeys::E)) { Item Out; if (R.Pluck(i, Out)) { bSortedLoad = Out.sorted; Bucket[int(Out.round)] += Out.n; GM->Fx->Play(TEXT("Rounds_Scoop"), 4, Feet, .4f, .1f, 1500); } } break;
	}

	// Up on the deck.
	const bool bDeck = Feet.Z > 120 && Feet.X > -200;
	if (bDeck)
	{
		int32 Mt = -1; float Bd = 95; for (int32 m = 0; m < kMounts; ++m) if (R.Mount(m) >= 0 && FMath::Abs(MountY(m) - (Feet.Y + Fwd.Y * 40)) < Bd) { Bd = FMath::Abs(MountY(m) - (Feet.Y + Fwd.Y * 40)); Mt = R.Mount(m); }
		const int32 Sec = R.SectionAt(Feet.Y); const bool bHurt = S.hp[Sec] < R.WallMax() * .97;
		if (S.emplacement >= 0 && FMath::Abs(Feet.Y - S.emplacementY) < 120) { Prompt = FString::Printf(TEXT("[E] Man the %s"), *FString(kEmplacementDefs[S.emplacement].name).ToLower()); if (!bBusy && Pressed(EKeys::E)) { ManGun(true); return; } }
		else if (bHurt && !(Mt >= 0 && Bd < 45)) { Prompt = FString::Printf(TEXT("[Hold E] Patch the wall  %d%%"), int32(S.hp[Sec] / R.WallMax() * 100)); if (bUse) { R.Repair(Sec, 26 * Dt); GM->Fx->Play(TEXT("Wall_Hit"), 3, Feet, .15f, .45f, 1500); } }
		else if (Mt >= 0) { const Thing& T = S.things[Mt]; const Round Q = TurretDef(T.kind).round; const bool bFed = R.HopperFor(Q, MountY(T.x)) >= 0; Prompt = bFed ? FString::Printf(TEXT("[E] Pick up the %s"), UTF8_TO_TCHAR(kKindDefs[int(T.kind)].name)) : FString::Printf(TEXT("No %s hopper in reach.     [E] Pick it up"), *WCA::RoundName(Q).ToString()); if (!bFed) PromptColor = FLinearColor(1, .55f, .25f); if (!bBusy && Pressed(EKeys::E)) { PickUp(Mt); return; } }
	}

	// The gun: whenever you are not looking at the pile.
	if (Reload > 0) { Reload -= Dt; if (Reload <= 0) { const int32 n = FMath::Min(D.magazine - Mag, Pocket); Mag += n; Pocket -= n; } }
	if (Pocket <= 0 && Mag <= 0 && Reload <= 0 && (PocketTick += Dt) > 1.6f) { PocketTick = 0; Pocket = 1; Reload = .25f; }            // there is always one more at the bottom of a pocket
	if (!bBusy && Pressed(EKeys::R) && Reload <= 0 && Mag < D.magazine && Pocket > 0) Reload = float(D.reload);
	const bool bAim = !bBusy && !bAtPile && Down(EKeys::RightMouseButton) && !bRun; Aimed = FMath::FInterpTo(Aimed, bAim && Reload <= 0 ? 1.f : 0.f, Dt, 14); WantFov = bAim ? Fov * .68f : bRun && V > 600 ? Fov + 5 : Fov;
	if (!bBusy && !bAtPile && !bRun && (D.automatic ? Down(EKeys::LeftMouseButton) : Pressed(EKeys::LeftMouseButton))) for (int32 i = 0; i < 3 && Cool <= 0; ++i) if (!FireHand(Fwd) || !D.automatic) break;
	if (Kick > 0) { auto* PC = Cast<APlayerController>(GetController()); if (PC) { FRotator L = PC->GetControlRotation(); L.Pitch = FMath::Clamp(FRotator::NormalizeAxis(L.Pitch) + Kick * Dt * 9, -85., 85.); PC->SetControlRotation(L); } }
	if (Aimed > .5f || GunBusy > 1.6f) Prompt.Reset();                    // nothing over the sights while there is shooting to do
	Kick = FMath::FInterpTo(Kick, 0, Dt, 13); bGunDown = bRun || bAtPile || bShopOpen; PailUp = FMath::FInterpTo(PailUp, bAtPile || (InBucket() > 0 && GunBusy <= 0 && !bDeck && !bAim) ? 1.f : 0.f, Dt, 8);
}

// ---------------------------------------------------------------- hands
void AWCPlayer::BuildHand()
{
	const State& S = GM->Rules.Get(); const int32 Key = S.start * 10 + S.handTier; if (Key == HandShown) return;
	if (HandShown >= 0 && HandShown / 10 == S.start && HandShown < Key) { Mag = GM->Rules.Hand().magazine; Pocket = PocketMax(); }
	HandShown = Key; for (auto& P : HandParts) if (P) P->DestroyComponent();
	HandParts.Reset(); const FHandLook& L = GHands[S.start][S.handTier]; const FString N = WCA::Best({L.Name, L.Stand}); auto Add = [&](USceneComponent* P, const FString& X) { if (!WCA::Mesh(X)) return; auto* C = WCA::AddMesh(this, P, X, FTransform::Identity); C->SetCastShadow(false); HandParts.Add(C); };
	Add(Hand, N); Add(HandSlide, N + TEXT("_Slide")); Add(HandMag, N + TEXT("_Mag")); HandMag->SetRelativeRotation(FRotator::ZeroRotator); HandSlide->SetRelativeRotation(FRotator::ZeroRotator); Slide = 0; Hand->SetRelativeLocation(FVector(30, 14, -60));
}
void AWCPlayer::ShowHands(float Dt)
{
	const bool bShow = !bPlan && !bOnGun && !GM->CineOn(); BuildHand(); Pail->SetVisibility(bShow && PailUp > .02f, true); Hand->SetVisibility(bShow && Held < 0, true); if (!bShow) return;
	const FHandLook& L = GHands[GM->Rules.Get().start][GM->Rules.Get().handTier]; const float Rt = float(GM->Rules.Hand().reload), Re = Reload > 0 ? FMath::Clamp(1 - Reload / Rt, 0.f, 1.f) : 1.f, Dip = Reload > 0 ? FMath::Sin(FMath::Min(1.f, Re * 1.05f) * PI) : 0.f;
	GunUp = FMath::FInterpTo(GunUp, bGunDown || (PailUp > .6f && !L.bShort) ? 0.f : 1.f, Dt, 9); Slide = FMath::Max(0.f, Slide - Dt * 11);
	const FVector Hip(L.bShort ? 40 : 30, L.bShort ? 13 : 12, L.bShort ? -15 : -17), Sight(L.bShort ? 40 : 36, 0, -L.Sight), Low(24, 15, -52); FVector P = FMath::Lerp(FMath::Lerp(Low, Hip, GunUp), Sight, Aimed); FRotator R(FMath::Lerp(-38.f, 0.f, GunUp), FMath::Lerp(-24.f, 0.f, GunUp) , 0);
	P += FVector(-Kick * 3.2f, FMath::Sin(Bob) * .7f * (1 - Aimed * .8f) - Sway.X * .25f, FMath::Abs(FMath::Cos(Bob)) * .7f * (1 - Aimed * .8f) - Dip * 9 + Kick * .3f - Sway.Y * .2f); R.Pitch += Kick * 2.2f - Dip * 16; R.Roll = Dip * 24 - Sway.X * .7f; R.Yaw += Dip * 10; Hand->SetRelativeLocationAndRotation(P, R);
	const bool bBreak = GM->Rules.Get().start == 2 && GM->Rules.Get().handTier == 0; const float Bolt = Slide > 0 ? FMath::Sin(Slide * PI) : 0.f;
	if (bBreak) { const float Open = Reload > 0 ? FMath::Clamp(FMath::Min(Re * 5, (1 - Re) * 5), 0.f, 1.f) : 0.f; const FVector Hinge(12, 0, -3); const FRotator Tip(-34 * Open, 0, 0); HandSlide->SetRelativeLocationAndRotation(Hinge - Tip.RotateVector(Hinge), Tip); HandMag->SetRelativeLocationAndRotation(Hinge - Tip.RotateVector(Hinge), Tip); HandMag->SetVisibility(Hand->IsVisible() && !(Reload > 0 && Re > .25f && Re < .6f), true); }
	else HandSlide->SetRelativeLocation(FVector(-L.Travel * (Mag <= 0 && L.bShort ? 1.f : Bolt), 0, 0));
	if (!bBreak) { const float Out = Reload > 0 ? FMath::Clamp(FMath::Min((Re - .12f) * 6, (.78f - Re) * 6), 0.f, 1.f) : 0.f; HandMag->SetRelativeLocation(FVector(-2 * Out, 0, -24 * Out)); HandMag->SetVisibility(Hand->IsVisible() && !(Reload > 0 && Re > .3f && Re < .55f), true); }
	const float S = FMath::Sin(ScoopPose * PI * .5f + (ScoopPose > .5f ? FMath::Sin(GetWorld()->GetTimeSeconds() * 11) * .25f : 0));
	Pail->SetRelativeLocationAndRotation(FVector(55 + S * 6, FMath::Lerp(-29.f, -12.f, S) + FMath::Sin(Bob) * .7f, FMath::Lerp(-96.f, -49.f, PailUp) - S * 4 + FMath::Abs(FMath::Cos(Bob)) * 1.1f), FRotator(9 - S * 26, 0, FMath::Sin(Bob) * 1.5f)); ShowBucket();
}

void AWCPlayer::ShowBucket()
{
	const int32 n = InBucket(); int32 Key = bSortedLoad ? 1 : 0; for (int32 v : Bucket) Key = Key * 31 + v;
	if (Key == PailShown) return;
	PailShown = Key;
	// A sample of what is really in there, topped up as it fills.
	const int32 Show = FMath::Min(70, n); const float Level = 5 + 16 * FMath::Min(1.f, float(n) / GM->Rules.BucketSize()); FRandomStream K(19); const FTransform None(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector);
	for (int32 r = 0; r < kRounds; ++r)
	{
		TArray<FTransform> T; T.Init(None, 70); const int32 Used = n ? FMath::Min(70, Bucket[r] * Show / n + (Bucket[r] > 0)) : 0;
		for (int32 i = 0; i < Used; ++i) { const float a = K.FRandRange(0.f, 6.28f), d = FMath::Sqrt(K.FRand()) * 10.5f; T[i] = FTransform(FRotator(K.FRandRange(-40.f, 40.f), K.FRandRange(0.f, 360.f), 0), FVector(FMath::Cos(a) * d, FMath::Sin(a) * d, Level + K.FRandRange(-2.f, 2.5f)), FVector(1.35f)); }
		PailRounds[r]->BatchUpdateInstancesTransforms(0, T, false, true, true);
	}
}
