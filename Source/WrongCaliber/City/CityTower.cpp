#include "City/CityTower.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Game/WCFx.h"

static float Norm(float A) { return FRotator::NormalizeAxis(A); }
static constexpr float LiftGap = 7, LiftDown = 11;      // seconds between lifts, and from the first sight of one to its landing
static FVector2D Mid() { return FVector2D(Ship::HouseX, 0); }

USceneComponent* FCityTower::Pin(USceneComponent* P, const FVector& At) { auto* C = NewObject<USceneComponent>(City); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(P); C->SetRelativeLocation(At); C->RegisterComponent(); City->AddInstanceComponent(C); return C; }
bool FCityTower::Under(const FCityBlock& B) const { return CityOverlap(B, {Mid(), FVector2D(296, 256), 0}); }
bool FCityTower::Room(FString* Why)
{
	auto No = [&](const FString& S) { if (Why) *Why = S; return false; }; if (Ship::Tier < 2) return No(TEXT("This ship is not wide enough to hold it up")); if (City->Crane.Load >= 0 || City->Crane.Out()) return No(TEXT("Put away the crane first. They do not want to meet it in the air."));
	int32 h = -1; for (int32 i = 0; i < City->Things.Num(); ++i) if (City->Things[i].Is(ECityThing::House)) h = i; if (h < 0) return No(TEXT("There is no control house to put it on"));
	// The tower only fits where the house was built. If somebody moved it, move it back.
	auto& H = City->Things[h]; if (FVector2D::Distance(H.P, Mid()) > 1 || FMath::Abs(Norm(H.Yaw)) > 1) { FString W; if (!City->CanPut(ECityThing::House, Mid(), 0, h, &W)) return No(TEXT("The control house has to go back in the middle of the bow. ") + W); City->Move(h, Mid(), 0); }
	const FVector2D F(City->TowerFoot()); for (int32 i = 0; i < City->Things.Num(); ++i)
	{
		const auto& X = City->Things[i]; if (i == h || X.Is(ECityThing::Pad)) continue; const FString N = FString(kCityThings[int(X.Kind)].Name).ToLower(); const FCityBlock B = City->Foot(X);
		if (kCityThings[int(X.Kind)].High > 295 && Under(B)) return No(FString::Printf(TEXT("The gallery would land on the %s. Move it first."), *N)); if (CityOverlap(B, {F, FVector2D(40, 44), 0})) return No(FString::Printf(TEXT("The ladder would land on the %s. Move it first."), *N));
	}
	return true;
}
void FCityTower::Begin()
{
	if (Any()) return; T = 0; Down = 0; Root = Pin(City->GetRootComponent(), FVector(Mid(), City->Body().DeckZ)); City->bGo = City->bBack = false; City->Drive.V = 0;
	static const TCHAR* const Load[] = {TEXT("BT_Base"), TEXT("BT_Tower"), TEXT("BT_Wheelhouse"), TEXT("BT_Mast")}; static const float Top[] = {300, 595, 957, 639};
	for (int32 k = 0; k < Lifts; ++k)
	{
		auto* N = Pin(City->GetRootComponent(), FVector(0, 0, -9000)); Lifters.Add(N); WCA::AddMesh(City, N, TEXT("BW2_BigSkiff"), FTransform::Identity); WCA::AddMesh(City, N, TEXT("BW2_BigSkiff_Lens"), FTransform::Identity);
		for (float X : {-326.f, 326.f}) for (float Y : {-228.f, 228.f}) Fans.Add(WCA::AddMesh(City, N, TEXT("BW2_BigSkiff_Fan"), FTransform(FVector(X, Y, 171)))); auto* L = WCA::AddMesh(City, N, Load[k], FTransform(FVector(0, 0, -Top[k] - 40))); L->ComponentTags.Add(TEXT("Load"));
	}
	if (City->Announce) City->Announce(TEXT("HOLD STILL"), TEXT("Four lifts, one on top of the other. They have asked for a steady hand and no sneezing.")); City->Sound(TEXT("Purchase_Clunk"));
}
void FCityTower::Land(int32 k)
{
	const float DZ = City->Body().DeckZ; Down = k + 1; City->FxDust(City->Frame().Out(FVector(Mid(), DZ + (k ? 300 + 290 * (k - 1) : 20))), 240); City->FxPlay(TEXT("Wall_Hit"), City->Frame().Out(FVector(Mid(), DZ + 200)), .8f); auto Mesh = [&](const TCHAR* N, float Z) { return WCA::AddMesh(City, Root, N, FTransform(FVector(0, 0, Z))); };
	if (k == 0) { for (auto& X : City->Things) if (X.Is(ECityThing::House)) { AWCCity::DropParts(X); City->MakeParts(X, City->GetRootComponent(), false); } }
	else if (k == 1)
	{
		Mesh(TEXT("BT_Tower"), 0);
		Hard = {{FVector(33, 0, 451.5), FVector(136, 132, 131.5)}, {FVector(18, 0, 589), FVector(168, 135, 6)}, {FVector(44, 0, 310), FVector(246, 250, 10)}, {FVector(-246, -97, 310), FVector(44, 153, 10)}, {FVector(-246, 203, 310), FVector(44, 47, 10)}};
		for (float s : {-1.f, 1.f}) Hard.Add({FVector(0, s * 246, 375), FVector(290, 4, 55)}); Hard.Append({{FVector(286, 0, 375), FVector(4, 250, 55)}, {FVector(-286, -97, 375), FVector(4, 153, 55)}, {FVector(-286, 203, 375), FVector(4, 47, 55)}, {FVector(-246, 52, 375), FVector(44, 4, 55)}, {FVector(-246, 160, 375), FVector(44, 4, 55)}});
		Hard.Add({FVector(-202, 106, 375), FVector(4, 50, 55)});      // the bars across the ladder. They lift for whoever is on it
		City->HangTower();
	}
	else if (k == 2)
	{
		Mesh(TEXT("BT_Wheelhouse"), 0); Hard.Append({{FVector(0, 0, 721), FVector(208, 172, 126)}, {FVector(0, 0, 874), FVector(224, 188, 28)}});
		for (int32 i = 0; i < 2; ++i)
		{
			Lamp[i].Yoke = Pin(Root, FVector(190, i ? 187 : -187, 951)); WCA::AddMesh(City, Lamp[i].Yoke, TEXT("BT_Lamp"), FTransform::Identity); WCA::AddMesh(City, Lamp[i].Yoke, TEXT("BT_Lamp_Lens"), FTransform::Identity);
			auto* L = NewObject<USpotLightComponent>(City); L->SetupAttachment(Lamp[i].Yoke); L->SetRelativeLocation(FVector(34, 0, 0)); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(2200); L->SetLightColor(FLinearColor(1, .9f, .7f)); L->SetInnerConeAngle(5); L->SetOuterConeAngle(9); L->SetAttenuationRadius(8000); L->SetCastShadows(false); L->RegisterComponent(); City->AddInstanceComponent(L);
		}
	}
	else { Mesh(TEXT("BT_Mast"), Mast); Dish = Mesh(TEXT("BT_Dish"), Mast); Flag = Pin(Root, FVector(-141, 0, Mast + 581)); WCA::AddMesh(City, Flag, TEXT("BT_Flag"), FTransform::Identity); }
	++City->Version; City->Forget();
}
void FCityTower::Advance(float Dt)
{
	if (T >= 0)
	{
		T += Dt; City->Heat = FMath::Max(City->Heat, 60.f); const float DZ = City->Body().DeckZ; static const float Seat[] = {340, 635, 997, Mast + 679}; for (int32 k = 0; k < Lifters.Num(); ++k)
		{
			// In from the west, stop above the bow, straight down, let go, away.
			const float t = T - LiftGap * k, In = FMath::Clamp(t / 6, 0.f, 1.f), Dn = FMath::SmoothStep(0.f, 1.f, FMath::Clamp((t - 6) / (LiftDown - 6), 0.f, 1.f)), Out = FMath::Clamp((t - LiftDown - .6f) / 7, 0.f, 1.f); const FVector Set(Mid(), DZ + Seat[k]), Hover = Set + FVector(0, 0, 720), Far = Hover + FVector(7000, (k & 1 ? 1 : -1) * 4200, 3200);
			const float a = FMath::InterpEaseOut(0.f, 1.f, In, 2.5f), b = Out * Out; const FVector At = Out > 0 ? FMath::Lerp(Set, Far, b) + FVector(0, 0, 900 * FMath::Sin(Out * PI)) : FMath::Lerp(FMath::Lerp(Far, Hover, a), Set, Dn); const FVector Bob = FVector(FMath::Sin(T * 1.3f + k), FMath::Cos(T * 1.1f + k * 2), 0) * 7 * (1 - Dn);
			Lifters[k]->SetRelativeLocation(t <= 0 || Out >= 1 ? FVector(0, 0, -9000) : At + Bob); Lifters[k]->SetRelativeRotation(FRotator(Out > 0 ? -7 * Out : 8 * (1 - a), 0, 0));
			if (Down == k && t >= LiftDown) { TArray<USceneComponent*> All; Lifters[k]->GetChildrenComponents(false, All); for (auto* C : All) if (C->ComponentHasTag(TEXT("Load"))) C->SetVisibility(false); Land(k); }
		}
		for (int32 i = 0; i < Fans.Num(); ++i) Fans[i]->AddLocalRotation(FRotator(0, 1500 * Dt * (i & 1 ? 1 : -1), 0));
		if (T > LiftGap * (Lifts - 1) + LiftDown + 8)
		{
			for (auto* L : Lifters) { TArray<USceneComponent*> All; L->GetChildrenComponents(true, All); for (auto* C : All) C->DestroyComponent(); L->DestroyComponent(); } Lifters.Reset(); Fans.Reset(); T = -1; bOn = true; WCA::AddMesh(City, Root, TEXT("BT_Lens"), FTransform::Identity); City->Sound(TEXT("Unlock_Chime"));
			if (City->Announce) City->Announce(TEXT("A ROOM WITH A VIEW"), TEXT("Eight beacons, twice as far. The ladder is behind the control house."));
		}
	}
	if (Down < 3) return; Clock += Dt; if (Dish) Dish->SetRelativeRotation(FRotator(0, FMath::Fmod(Clock * 16, 360.f), 0)); if (Flag) { const float w = FMath::Sin(Clock * 1.7f) * 7 + FMath::Sin(Clock * 4.1f) * 3; Flag->SetRelativeRotation(FRotator(FMath::Sin(Clock * 2.3f) * 3, w, 0)); }
	// Each lamp follows the nearest visitor on its own side.
	const bool bLook = (LookIn -= Dt) <= 0; if (bLook) LookIn = .4f; for (int32 i = 0; i < 2; ++i)
	{
		FLamp& L = Lamp[i]; if (!L.Yoke) continue; const float s = i ? 1 : -1; const FVector O(Ship::HouseX + 190, s * 187, City->Body().DeckZ + 951); auto* M = City->Mob(); if (bLook && M) L.Prey = M->Nearest(City->Frame().Out(O + FVector(1500, s * 3500, -900)), 5200, {});
		float Y = s * (35 + 30 * FMath::Sin(Clock * .35f + i)), P = -14; if (M && L.Prey >= 0 && M->Live(L.Prey)) { const FRotator R = (City->Frame().In(M->Chest(L.Prey)) - O).Rotation(); if (R.Yaw * s > -20 && FMath::Abs(R.Yaw) < 150) { Y = R.Yaw; P = FMath::Clamp(float(R.Pitch), -30.f, 10.f); } }
		L.Yaw = FMath::FInterpTo(L.Yaw, Y, Dt, 2.2f); L.Tilt = FMath::FInterpTo(L.Tilt, P, Dt, 2.2f); L.Yoke->SetRelativeRotation(FRotator(L.Tilt, L.Yaw, 0));
	}
}

// ---------------------------------------------------------------- standing on it
bool FCityTower::OnFloor(const FVector2D& Q) const { if (Down < 2) return false; const FVector2D D = Q - Mid(); return FMath::Abs(D.X) <= 290 && FMath::Abs(D.Y) <= 250 && !(D.X < -202 && D.Y > 56 && D.Y < 156); }
bool FCityTower::Up(const FVector& L) const { return Down > 1 && L.Z > City->Body().DeckZ + Walk - 30 && FMath::Abs(L.X - Ship::HouseX) < 300 && FMath::Abs(L.Y) < 260; }
bool FCityTower::Stops(const FVector2D& A, const FVector2D& B, float Z) const
{
	// Being inside one thing already is no licence to walk through the next.
	if (Down < 2) return false; const FVector2D a = A - Mid(), b = B - Mid(); if (FMath::Abs(b.X) > 330 || FMath::Abs(b.Y) > 290) return false; auto In = [](const FVector2D& D, const FSolid& S) { return FMath::Abs(D.X - S.C.X) < S.H.X + 24 && FMath::Abs(D.Y - S.C.Y) < S.H.Y + 24; };
	for (auto& S : Hard) if (Z + 8 < S.C.Z + S.H.Z && Z + 172 > S.C.Z - S.H.Z && In(b, S) && !In(a, S)) return true; return false;
}
