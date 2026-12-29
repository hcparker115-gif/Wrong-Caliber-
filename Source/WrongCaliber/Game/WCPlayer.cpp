#include "Game/WCPlayer.h"
#include "Misc/ConfigCacheIni.h"
#include "Game/WCFx.h"
#include "Game/WCGameMode.h"
#include "Game/WCHorde.h"
#include "Game/WCPile.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

using namespace wc;

AWCPlayer::AWCPlayer()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true;
	GetCapsuleComponent()->InitCapsuleSize(32, 88);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera")); Camera->SetupAttachment(GetCapsuleComponent()); Camera->SetRelativeLocation(FVector(0, 0, 76)); Camera->bUsePawnControlRotation = true; Camera->SetFieldOfView(85);
	auto* M = GetCharacterMovement(); M->MaxWalkSpeed = 520; M->JumpZVelocity = 380; M->MaxAcceleration = 3600; M->BrakingDecelerationWalking = 2600; M->AirControl = .4f; M->MaxStepHeight = 48; M->SetWalkableFloorAngle(50);
	bUseControllerRotationYaw = true;
}

void AWCPlayer::BeginPlay()
{
	Super::BeginPlay(); Rng.Initialize(3);
	GM = AWCGameMode::Get(this);
	GConfig->GetFloat(TEXT("WrongCaliber"), TEXT("MouseSpeed"), Sensitivity, GGameUserSettingsIni);
	Pail = WCA::AddMesh(this, Camera, TEXT("Bucket"), FTransform(FRotator(-4, 0, 0), FVector(47, 21, -45))); Bail = WCA::AddMesh(this, Pail, TEXT("Bucket_Handle"), FTransform(FVector(0, 0, 22.2)));
	auto* Glove = WCA::AddMesh(this, Bail, TEXT("Hand_Bucket"), FTransform::Identity);
	for (auto* C : {Pail.Get(), Bail.Get(), Glove}) C->SetCastShadow(false);
	for (int32 r = 0; r < kRounds; ++r)
	{
		UStaticMesh* S = WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(Round(r))); if (!S) S = WCA::Mesh(FString(TEXT("Ammo_")) + WCA::RoundId(Round(r)));
		auto* C = WCA::AddInstanced(this, Pail, S, false, false); TArray<FTransform> H; H.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), 70); C->AddInstances(H, false, false, false); PailRounds.Add(C);
	}
	if (auto* PC = Cast<APlayerController>(GetController())) { PC->bShowMouseCursor = false; PC->SetInputMode(FInputModeGameOnly()); PC->SetControlRotation(FRotator(-2, 180, 0)); }
	if (GM) SetTurret(Gun::MachineGun);
}

bool AWCPlayer::Down(const FKey& K) const { auto* PC = Cast<APlayerController>(GetController()); return Ghost.Contains(K) || PC && PC->IsInputKeyDown(K); }
bool AWCPlayer::Pressed(const FKey& K) const { auto* PC = Cast<APlayerController>(GetController()); return GhostTap.Contains(K) || PC && PC->WasInputKeyJustPressed(K); }

void AWCPlayer::SetTurret(Gun G)
{
	if (!GM || !GM->Rules.TurretAllowed(G)) return;
	if (Rig.Root && Rig.Type == G && Rig.Tier == GM->Rules.Get().gunTier[int(G)]) return;
	LooseShots = 0; Turret = G; Rig.Build(GM->Yard, GM->Yard->GetRootComponent(), FTransform(AWCYard::TurretPos() + FVector(0, 0, 118 - FWCGunRig::PivotZ(G))), G, GM->Rules.Get().gunTier[int(G)]);
	Hands.Reset(); const FVector Off(0, 0, -FWCGunRig::PivotZ(G));       // the rig owns and destroys these along with its other parts
	if (G == Gun::HeavyGun) for (const TCHAR* N : {TEXT("Hand_Turret_L"), TEXT("Hand_Turret_R")}) Hands.Add(WCA::AddMesh(GM->Yard, Rig.Pitch, N, FTransform(Off)));
	if (G == Gun::MachineGun) Hands.Add(WCA::AddMesh(GM->Yard, Rig.Barrel, TEXT("Hand_Turret762_R"), FTransform(Off)));
	for (auto& H : Hands) { Rig.Parts.Add(H); H->SetVisibility(bOnTurret); }
	GM->Fx->Play(TEXT("Purchase_Clunk"), 1, AWCYard::TurretPos(), .5f);
}
FVector AWCPlayer::EyeOfTurret() const { return AWCYard::TurretPos() + FVector(0, 0, 118); }

void AWCPlayer::ManTurret(bool bOn)
{
	if (bOn == bOnTurret) return; bOnTurret = bOn;
	if (bOn)
	{
		GetCharacterMovement()->DisableMovement(); SetActorLocation(AWCYard::TurretPos() + FVector(-46, 0, 90), false, nullptr, ETeleportType::TeleportPhysics);
		if (GetController()) GetController()->SetControlRotation(FRotator(-3, 0, 0)); GM->Say(TEXT("manGun"), 40);
	}
	else { GetCharacterMovement()->SetMovementMode(MOVE_Walking); Camera->SetRelativeLocation(FVector(0, 0, 76)); }
	Pail->SetVisibility(!bOn, true); for (auto& H : Hands) if (H) H->SetVisibility(bOn);
}

void AWCPlayer::DisableForShots() { GetCharacterMovement()->DisableMovement(); Pail->SetVisibility(true, true); }

void AWCPlayer::SetShop(bool b)
{
	bShopOpen = b; if (b) bMenuOpen = false;
	if (auto* PC = Cast<APlayerController>(GetController())) { PC->bShowMouseCursor = b; if (b) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)); else PC->SetInputMode(FInputModeGameOnly()); }
}
void AWCPlayer::SetMenu(bool b)
{
	bMenuOpen = b; if (b) bShopOpen = false;
	if (auto* PC = Cast<APlayerController>(GetController())) { PC->bShowMouseCursor = b; if (b) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)); else PC->SetInputMode(FInputModeGameOnly()); }
	UGameplayStatics::SetGamePaused(this, b);
}

// ---------------------------------------------------------------- requests
int32 AWCPlayer::Scoop(const FVector& At, int32 Want)
{
	if (bCarrying && InBucket() > 0) return 0;
	bCarrying = false; Want = FMath::Min(Want, GM->Rules.BucketSize() - InBucket()); int32 n = 0;
	for (; n < Want && GM->Pile->CanDig(At, GM->Rules); ++n)
	{
		int32 L = FMath::Min(GM->Pile->LayerAt(At), GM->Rules.DeepestLayer()); Round R; Result Res = GM->Rules.Dig(L, Rng.FRand(), R);
		for (int32 k = 0; k < kLayers && Res != Result::Ok; ++k) Res = GM->Rules.Dig(k, Rng.FRand(), R);
		if (Res != Result::Ok) break;
		++Bucket[int(R)]; GM->Yard->Toss(R, At + FVector(Rng.FRandRange(-20.f, 20.f), Rng.FRandRange(-20.f, 20.f), 8), Pail->GetComponentLocation() + FVector(0, 0, 18), .28f, 22);
		GM->Pile->Dig(At, 1, GM->Rules);
	}
	return n;
}
int32 AWCPlayer::PourInto(Round Bay, int32 Want)
{
	const int32 n = FMath::Min(Want, Bucket[int(Bay)]); if (n <= 0) return 0;
	Bucket[int(Bay)] -= n; GM->Yard->Deliver(Bay, n, Pail->GetComponentLocation() + FVector(0, 0, 20), true); return n;
}
int32 AWCPlayer::TakeFrom(Round Bay, int32 Want)
{
	Want = FMath::Min(Want, GM->Rules.BucketSize() - InBucket()); const int32 n = int32(GM->Rules.Draw(Bay, Want)); if (n <= 0) return 0;
	bCarrying = true; Bucket[int(Bay)] += n; GM->Yard->Toss(Bay, AWCYard::BayPos(Bay) + FVector(60, 0, 70), Pail->GetComponentLocation() + FVector(0, 0, 18), .3f, 25); return n;
}
int32 AWCPlayer::LoadRack(Round R, int32 Want)
{
	const int32 n = int32(FMath::Min<int64>(FMath::Min(Want, Bucket[int(R)]), GM->Rules.FrontRoom(R))); if (n <= 0) return 0;
	Bucket[int(R)] -= n; GM->Rules.Stock(R, n); GM->Rules.Learn(Lesson::Rack); GM->Yard->Toss(R, Pail->GetComponentLocation() + FVector(0, 0, 18), AWCYard::RackPos(R) + FVector(0, Rng.FRandRange(-40.f, 40.f), 60), .3f, 30);
	if (InBucket() == 0) bCarrying = false;
	return n;
}

float AWCPlayer::FireGap() const
{
	const float Base = Turret == Gun::HeavyGun ? 5.f : Turret == Gun::Launcher ? 1.4f : Turret == Gun::Railgun ? .7f : 10.f;
	return 1 / float(Base * GM->Rules.TurretRate() * kTierRate[GM->Rules.Get().gunTier[int(Turret)]]);
}

bool AWCPlayer::FireTurret(const FVector& Dir)
{
	const GunDef& D = kGunDefs[int(Turret)];
	if (bHot || ShotCool > 0) return false;
	if (LooseShots <= 0 && GM->Rules.DrawFront(D.round, 1) == 1) LooseShots = kShotsPerRound[int(D.round)];
	if (LooseShots-- <= 0) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .25f, .8f); return false; }
	ShotCool += FireGap(); Rig.Kick();
	const float HeatPer = (Turret == Gun::HeavyGun ? .06f : Turret == Gun::Launcher ? .20f : Turret == Gun::Railgun ? .40f : .030f) / float(GM->Rules.TurretCooling()); Heat += HeatPer; if (Heat >= 1) { Heat = 1; bHot = true; GM->Fx->PlayUI(TEXT("Error_Buzz"), .3f); }
	const FVector From = Camera->GetComponentLocation(), Muzzle = Rig.Muzzle(); const float Dmg = float(GM->Rules.GunDamage(Turret) * GM->Rules.TurretDamage()) * 1.5f; TArray<FWCHit> Hits; int32 Kills = 0;
	const FVector Aim = (Dir + FMath::VRand() * (Turret == Gun::MachineGun ? .006 + Heat * .008 : .002)).GetSafeNormal(); FVector End = From + Aim * 12000;
	// Where the shot meets the hill, if it meets nobody first.
	for (float t = 200; t < 12000; t += 60) { const FVector P = From + Aim * t; if (P.X > 100 && P.Z < WCHillZ(P.X, P.Y)) { End = P; break; } }
	if (Turret == Gun::Launcher)
	{
		TArray<FWCHit> Touch; GM->Horde->HitRay(From, Aim, 1, 1, Touch, 10); const FVector At = Touch.Num() && Touch[0].Point.X < End.X ? Touch[0].Point : End;
		Kills = GM->Horde->HitArea(At, 460, Dmg, 14); GM->Fx->Explosion(At, 230); GM->Fx->Play(TEXT("Launcher_40mm"), 4, Muzzle, .8f, .02f, 6000); GM->Fx->Play(TEXT("Explosion_40mm"), 4, At, .9f, .05f, 14000); HitMark = Kills ? .15f : HitMark;
		GM->Fx->Tracer(Muzzle, At, FLinearColor(1, .7f, .4f), 6, 26000);
	}
	else
	{
		GM->Horde->HitRay(From, Aim, D.maxHits + (Turret == Gun::MachineGun ? 1 : 0), Dmg, Hits, Turret == Gun::Railgun ? 60.f : 6.f);
		for (const FWCHit& H : Hits) { GM->Fx->Blood(H.Point, Aim); Kills += H.bKilled; HitMark = .12f; }
		if (Hits.Num()) GM->Fx->Play(TEXT("Impact_Flesh"), 5, Hits[0].Point, .6f, .05f, 5000); else { GM->Fx->Dust(End, 40); GM->Fx->Play(TEXT("Impact_Dirt"), 5, End, .4f, .07f, 4000); }
		const FVector Stop = Hits.Num() && D.maxHits <= Hits.Num() ? Hits.Last().Point : End;
		if (Turret == Gun::Railgun) { GM->Fx->Beam(Muzzle, From + Aim * 11000, FLinearColor(.35f, .8f, 1), 20, .5f); GM->Fx->Play(TEXT("Rail_Discharge"), 4, Muzzle, 1, .05f, 16000); }
		else { GM->Fx->Tracer(Muzzle, Stop, WCA::RoundColor(D.round) * .4f + FLinearColor(1, .6f, .3f) * .6f, Turret == Gun::HeavyGun ? 6.f : 3.5f); GM->Fx->Play(Turret == Gun::HeavyGun ? TEXT("Heavy_50") : TEXT("MachineGun_762"), 4, Muzzle, .8f, .02f, 12000); }
		if (Turret != Gun::Railgun) GM->Fx->Casing(D.round, AWCYard::TurretPos() + FVector(0, 0, FWCGunRig::PivotZ(Turret)) + FRotationMatrix(Aim.Rotation()).GetScaledAxis(EAxis::Y) * 16, FRotationMatrix(Aim.Rotation()).GetScaledAxis(EAxis::Y) * Rng.FRandRange(110.f, 210.f) + FVector(-20, 0, Rng.FRandRange(10.f, 70.f)));
	}
	if (Kills) KillMark = .22f;
	GM->Fx->Flash(Muzzle, Aim, Turret == Gun::HeavyGun ? 1.3f : Turret == Gun::Railgun ? 1.6f : .75f, true);
	Kick += Turret == Gun::HeavyGun ? .55f : Turret == Gun::Launcher ? 1.1f : Turret == Gun::Railgun ? 2.4f : .2f;
	return true;
}

// ---------------------------------------------------------------- every frame
void AWCPlayer::Tick(float Dt)
{
	Super::Tick(Dt); if (!GM) return;
	if (!GM->bBot)
	{
		if (Pressed(EKeys::Escape)) { if (bShopOpen) SetShop(false); else SetMenu(!bMenuOpen); }
		if (Pressed(EKeys::Tab) && !bMenuOpen) SetShop(!bShopOpen);
	}
	if (UGameplayStatics::IsGamePaused(this)) return;
	HitMark = FMath::Max(0.f, HitMark - Dt); KillMark = FMath::Max(0.f, KillMark - Dt); ShotCool = FMath::Max(ShotCool - Dt, bOnTurret ? -Dt : 0.f);
	Heat = FMath::Max(0.f, Heat - Dt * .22f * float(GM->Rules.TurretCooling())); if (bHot && Heat < .3f) bHot = false;
	Rig.Advance(Dt); if (Rig.Tier != GM->Rules.Get().gunTier[int(Turret)]) SetTurret(Turret);
	auto* PC = Cast<APlayerController>(GetController());
	if (PC && !GM->bBot && !bShopOpen && !bMenuOpen)
	{
		float X = 0, Y = 0; PC->GetInputMouseDelta(X, Y); const float Zoom = Camera->FieldOfView / 85; FRotator R = PC->GetControlRotation(); R.Yaw += X * 1.6f * Sensitivity * Zoom; R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch) + Y * 1.6f * Sensitivity * Zoom, -85.f, 85.f); PC->SetControlRotation(R);
	}
	Prompt.Reset(); bCanDig = false;
	if (bOnTurret) AtTurret(Dt); else OnFoot(Dt);
	Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, WantFov, Dt, 14));
	ShowBucket(Dt); GhostTap.Reset();
}

void AWCPlayer::AtTurret(float Dt)
{
	auto* PC = Cast<APlayerController>(GetController()); if (!PC) return;
	FRotator R = PC->GetControlRotation(); R.Yaw = FMath::Clamp(FRotator::NormalizeAxis(R.Yaw), -72.f, 72.f); R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch) + Kick * .35f, -38.f, 24.f); R.Roll = 0; Kick = FMath::FInterpTo(Kick, 0, Dt, 18); PC->SetControlRotation(R);
	Rig.Aim(R.Yaw, R.Pitch);
	const FVector Off = Turret == Gun::Railgun ? FVector(-120, 0, 46) : Turret == Gun::HeavyGun ? FVector(-92, 0, 34) : Turret == Gun::Launcher ? FVector(-72, 0, 32) : FVector(-78, 0, 27);
	Camera->SetWorldLocation(EyeOfTurret() + R.RotateVector(Off + FVector(-Kick * 1.5f, 0, 0)));
	if (GM->bBot) return;
	WantFov = Down(EKeys::RightMouseButton) ? 48.f : 80.f;
	const bool bBusy = bShopOpen || bMenuOpen;
	if (!bBusy && Down(EKeys::LeftMouseButton)) for (int32 i = 0; i < 4 && ShotCool <= 0; ++i) if (!FireTurret(R.Vector())) break;
	static const Gun G[] = {Gun::MachineGun, Gun::HeavyGun, Gun::Launcher, Gun::Railgun}; static const FKey K[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four};
	for (int32 i = 0; i < 4; ++i) if (Pressed(K[i])) SetTurret(G[i]);
	Prompt = TEXT("[E] Step away"); if (!bBusy && Pressed(EKeys::E)) { ManTurret(false); WantFov = 85; }
}

void AWCPlayer::OnFoot(float Dt)
{
	const bool bBusy = bShopOpen || bMenuOpen || GM->bBot; const FVector Me = GetActorLocation(), Feet = Me - FVector(0, 0, 88); WantFov = 85;
	if (!bBusy)
	{
		const FRotator Y(0, GetControlRotation().Yaw, 0); const float F = float(Down(EKeys::W)) - float(Down(EKeys::S)), S = float(Down(EKeys::D)) - float(Down(EKeys::A));
		AddMovementInput(Y.Vector(), F); AddMovementInput(FRotationMatrix(Y).GetScaledAxis(EAxis::Y), S);
		GetCharacterMovement()->MaxWalkSpeed = Down(EKeys::LeftShift) ? 780 : 520; if (Pressed(EKeys::SpaceBar)) Jump();
	}
	const float V = float(GetVelocity().Size2D()); if (GetCharacterMovement()->IsMovingOnGround()) { StepDist += V * Dt; Bob += V * Dt * .016f; if (StepDist > 190) { StepDist = 0; GM->Fx->Play(TEXT("Footstep_Concrete"), 6, Feet, .25f, .1f, 1500); } }

	const bool bUse = !bBusy && Down(EKeys::E); if (!bUse) HoldMode = 0;
	const float Rate = 18 + GM->Rules.BucketSize() * .35f; MoveAcc = FMath::Min(MoveAcc + Rate * Dt, 8.f); int32 Moves = int32(MoveAcc);

	// Digging.
	FVector Hit; const bool bRoom = InBucket() < GM->Rules.BucketSize() && !(bCarrying && InBucket() > 0); bool bScooping = false;
	if (GM->Pile->Trace(Camera->GetComponentLocation(), Camera->GetForwardVector(), 330, Hit))
	{
		bCanDig = GM->Pile->CanDig(Hit, GM->Rules);
		if (!bCanDig) Prompt = TEXT("Packed solid. Clear more of the layer above first."); else if (!bRoom) Prompt = bCarrying ? TEXT("These are for the wall") : TEXT("Bucket full. Take it along the bays."); else Prompt = TEXT("[Left mouse] Scoop");
		if (bCanDig && bRoom && !bBusy && Down(EKeys::LeftMouseButton)) { bScooping = true; DigAcc += Dt * Rate; while (DigAcc >= 1) { DigAcc -= 1; if (!Scoop(Hit, 1)) break; } GM->Fx->Play(TEXT("Rounds_Scoop"), 4, Hit, .5f, .28f, 1500); }
	}
	ScoopPose = FMath::FInterpTo(ScoopPose, bScooping ? 1.f : 0.f, Dt, 9);

	// Bays take what belongs to them as you walk past.
	for (int32 r = 0; r < int(Round::Junk); ++r)
	{
		const Round B = Round(r); const FVector D = Feet - AWCYard::BayPos(B); if (FMath::Abs(D.Y) > 185 || FMath::Abs(D.X) > 330 || Feet.Z > 80) continue;
		if (!bCarrying && Bucket[r] > 0) { if (Moves > 0) { PourInto(B, 1 + GM->Rules.BucketSize() / 60); MoveAcc -= 1; --Moves; } }
		else if (GM->Rules.Get().bay[r] > 0 && (InBucket() == 0 || (bCarrying && Bucket[r] == InBucket() && InBucket() < GM->Rules.BucketSize())))
		{
			Prompt = FString::Printf(TEXT("[Hold E] Take %s to the wall"), *WCA::RoundName(B).ToString());
			if (bUse && Moves > 0) { TakeFrom(B, 2); MoveAcc -= 1; --Moves; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet, .35f, .3f, 1200); }
		}
	}
	if (Bucket[int(Round::Junk)] > 0 && FVector::Dist2D(Feet, AWCYard::ScrapPos()) < 330 && Moves > 0) { PourInto(Round::Junk, 2); MoveAcc -= 1; }
	for (int32 r = 0; r < int(Round::Junk); ++r)
	{
		const FVector D = Feet - AWCYard::RackPos(Round(r)); if (FMath::Abs(D.Y) > 170 || FMath::Abs(D.X) > 230) continue;
		if (bCarrying && Bucket[r] > 0) { if (GM->Rules.FrontRoom(Round(r)) <= 0) Prompt = TEXT("This rack is full"); else if (Moves > 0) { LoadRack(Round(r), 2); MoveAcc -= 1; GM->Fx->Play(TEXT("Rounds_Pour"), 4, Feet, .35f, .3f, 1200); } }
	}
	if (Feet.Z > 120 && Feet.X > -190)
	{
		if (FMath::Abs(Feet.Y) < 200) { Prompt = TEXT("[E] Man the turret"); if (!bBusy && Pressed(EKeys::E)) ManTurret(true); }
		else if (GM->Rules.Get().wall < GM->Rules.Get().wallMax - 1) { Prompt = TEXT("[Hold E] Patch the wall"); if (bUse) { GM->Rules.Repair(15 * Dt); GM->Fx->Play(TEXT("Wall_Hit"), 3, Feet, .15f, .45f, 1500); } }
	}
}

void AWCPlayer::ShowBucket(float Dt)
{
	if (bOnTurret) return;
	const float S = FMath::Sin(ScoopPose * PI * .5f + (ScoopPose > .5f ? FMath::Sin(GetWorld()->GetTimeSeconds() * 11) * .25f : 0));
	Pail->SetRelativeLocationAndRotation(FVector(55 + S * 6, 29 + S * 2 + FMath::Sin(Bob) * .7f, -49 - S * 4 + FMath::Abs(FMath::Cos(Bob)) * 1.1f), FRotator(9 - S * 26, 0, FMath::Sin(Bob) * 1.5f));
	const int32 n = InBucket(); int32 Key = bCarrying ? 1 : 0; for (int32 v : Bucket) Key = Key * 31 + v; if (Key == PailShown) return; PailShown = Key;
	// A sample of what is really in there, topped up as it fills.
	const int32 Show = FMath::Min(70, n); const float Level = 5 + 16 * FMath::Min(1.f, float(n) / GM->Rules.BucketSize()); FRandomStream K(19); int32 Used[kRounds] = {};
	const FTransform Hidden(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector); TArray<FTransform> T[kRounds]; for (auto& A : T) A.Init(Hidden, 70);
	int32 Cum = 0; for (int32 r = 0; r < kRounds; ++r) { Cum += Bucket[r]; Used[r] = n ? Bucket[r] * Show / n + (Bucket[r] > 0) : 0; }
	for (int32 r = 0; r < kRounds; ++r) for (int32 i = 0; i < FMath::Min(70, Used[r]); ++i)
	{
		const float a = K.FRandRange(0.f, 6.28f), d = FMath::Sqrt(K.FRand()) * 10.5f; T[r][i] = FTransform(FRotator(K.FRandRange(-40.f, 40.f), K.FRandRange(0.f, 360.f), 0), FVector(FMath::Cos(a) * d, FMath::Sin(a) * d, Level + K.FRandRange(-2.f, 2.5f)), FVector(1.35f));
	}
	for (int32 r = 0; r < kRounds; ++r) PailRounds[r]->BatchUpdateInstancesTransforms(0, T[r], false, true, true);
}
