#include "City/CityPosts.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityMode.h"
#include "City/CityPlaces.h"
#include "City/CityPlayer.h"
#include "City/CityScene.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Game/WCFx.h"
#include "GameFramework/PlayerController.h"
using namespace wc; using FT = FCityTruck; using FK = FCityKit;

namespace
{
	// A to H, the way they were drawn. The first two have a counter to stand behind and do not chat.
	const TCHAR* const GWho8[8] = {TEXT("A_Trader"), TEXT("B_Loader"), TEXT("C_Toll"), TEXT("D_Gunner"), TEXT("E_Pilot"), TEXT("F_Keeper"), TEXT("G_Diver"), TEXT("H_Hermit")};
	const TCHAR* const GSays[8][4] = {{}, {TEXT("\"Heavy ones at the bottom. Always. I have a back that can prove it.\""), TEXT("\"You dig it, we carry it, she counts it. Nobody eats it.\""), TEXT("\"I lifted a shell yesterday that was older than the war. Which war, I asked it.\""), TEXT("\"Mind your toes. Everybody says that after.\"")}, {}, {},
		{TEXT("\"I fly the skiff. No, you may not. Yes, that is what the last one said.\""), TEXT("\"From up there it is all one colour. It is not a good colour.\""), TEXT("\"There is a light in the middle. I flew at it once. It does not get any nearer.\""), TEXT("\"When brass falls I land. When I cannot land I pray, and then I land.\"")}, {},
		{TEXT("\"I go down in the deep ones. There are cars down there. Some of them have their lamps on.\""), TEXT("\"Fifty meters under the brass it is quite warm. I have stopped asking why.\""), TEXT("\"The dam is dry on both sides. Think about that. I do.\""), TEXT("\"Air is free. Going down for it is what costs.\"")},
		{TEXT("\"They walk in rows now. They did not use to walk in rows.\""), TEXT("\"I wore the foil for the noise. There is no noise. It works.\""), TEXT("\"Somebody ordered all this. There will be a receipt. Find the receipt.\""), TEXT("\"The soup is safe. I have been eating it for years, as you can see.\"")}};
	template<class T> T* Got(const FString& N) { return LoadObject<T>(nullptr, *FString::Printf(TEXT("/Game/WC/Hero/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	FString Num(double V) { return FText::AsNumber(int64(V)).ToString(); }
}

void FCityPosts::Begin(AWCCityMode* InGM)
{
	if (GM) return; GM = InGM; const auto& Ts = CityPlaces::Plots(); auto& Pc = CityPlaces::Pieces(); TMap<int32, int32> At;
	for (int32 k = 0; k < Ts.Num(); ++k) if (Ts[k].Kind == EPlace::Outpost && Ts[k].bPut) { FPost& Q = P.AddDefaulted_GetRef(); Q.Plot = k; Q.Place = Ts[k].Place; At.Add(k, P.Num() - 1); }
	for (auto& X : Pc) if (const int32* i = At.Find(X.Plot))
	{
		FPost& Q = P[*i]; const FVector2D O(X.P); if (X.Mesh == TEXT("OP_Stall")) { Q.StallYaw = X.Yaw; Q.Stall = O; } else if (X.Mesh == TEXT("OP_SortingTable")) Q.Table = O; else if (X.Mesh == TEXT("OP_Stove")) Q.Stove = O; else if (X.Mesh == TEXT("OP_TowerHome")) Q.Nest = FVector(O, 792);
		else if (X.Mesh == TEXT("OP_Windmill") && WCA::Mesh(TEXT("OP_Vanes"))) { Q.Vanes = WCA::AddMesh(GM->Scene, GM->Scene->GetRootComponent(), TEXT("OP_Vanes"), FTransform(FRotator(0, X.Yaw, 0), FVector(O + CityTurn(FVector2D(147, 0), X.Yaw), X.P.Z + 1070))); if (auto* M = Cast<UStaticMeshComponent>(Q.Vanes)) M->SetCullDistance(200000); }
	}
	// Everybody is fetched in the background. By the time anybody has driven this far they have arrived.
	Who.SetNum(8);
}
int32 FCityPosts::Closest(const FVector2D& O, double* Far) const { int32 B = -1; double Bd = 1e18; for (int32 i = 0; i < P.Num(); ++i) if (const double d = FVector2D::DistSquared(O, CityPlaces::Plots()[P[i].Plot].P); d < Bd) { Bd = d; B = i; } if (Far) *Far = FMath::Sqrt(Bd); return B; }

void FCityPosts::Crowd(int32 i)
{
	// One set of bodies, wherever you are. There is never more than one of these places in sight.
	auto* Pl = GM->Player(); if (i == Here || !Pl) return; int32 n = 0; Stand.Reset(); if (i >= 0)
	{
		const auto& T = CityPlaces::Plots()[P[i].Plot]; for (auto& S : T.Souls)
		{
			const int32 w = FMath::Clamp(S.Who - 'A', 0, 7); if (!Who[w]) return; if (n >= Body.Num()) { auto* C = NewObject<USkeletalMeshComponent>(GM->Scene); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(GM->Scene->GetRootComponent()); C->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; C->SetGenerateOverlapEvents(false); C->RegisterComponent(); GM->Scene->AddInstanceComponent(C); Body.Add(C); }
			auto* C = Body[n++]; C->SetSkeletalMesh(Who[w].Get()); C->SetBoundsScale(1.5f); if (auto* A = Got<UAnimSequence>(TEXT("A_") + S.Does)) { C->PlayAnimation(A, true); C->SetPosition(n * 1.37f, false); C->SetPlayRate(.9f + n * .03f); } const FVector2D q = T.Out(S.P); const float Z = GM->Field->DriveAt(q.X, q.Y); C->SetWorldLocationAndRotation(FVector(q, Z), FRotator(0, T.Yaw + S.Yaw, 0)); C->SetVisibility(true); Stand.Add(FVector(q, w));
		}
	}
	// A lamp under the awning and one on the table, so that you can see who you are dealing with.
	for (int32 k = 0; k < 2; ++k)
	{
		auto*& L = Lamp[k]; if (!L) { L = NewObject<UPointLightComponent>(GM->Scene); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(GM->Scene->GetRootComponent()); L->SetCastShadows(false); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(k ? 9 : 14); L->SetAttenuationRadius(650); L->SetSourceRadius(12); L->SetLightColor(FLinearColor(1, .74f, .46f)); L->RegisterComponent(); GM->Scene->AddInstanceComponent(L); }
		L->SetVisibility(i >= 0); if (i >= 0) { const auto& Q = P[i]; const float Yw = CityPlaces::Plots()[Q.Plot].Yaw; L->SetWorldLocation(k ? FVector(Q.Table + CityTurn(FVector2D(0, -110), Yw), 205) : FVector(Q.Stall + CityTurn(FVector2D(60, 0), Q.StallYaw), 218)); }
	}
	// And something in the bins.
	for (int32 k = 0; k < 3; ++k)
	{
		auto*& G = Goods[k]; static const Round Rs[] = {Round::R9mm, Round::R762, Round::Slug}; if (!G) { auto* M = WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(Rs[k])); if (!M) continue; G = WCA::AddInstanced(GM->Scene, GM->Scene->GetRootComponent(), M, false, false); FRandomStream S(31 + k); TArray<FTransform> X; for (int32 j = 0; j < 110; ++j) { const double x = S.FRandRange(-16.f, 16.f), y = S.FRandRange(-23.f, 23.f); X.Add(FTransform(FRotator(S.FRandRange(-16.f, 16.f), S.FRandRange(0.f, 360.f), 0), FVector(85 + x, (k - 1) * 86 + y, 114.5 + j * .1), FVector(1.7f))); } G->AddInstances(X, false, false, false); }
		G->SetVisibility(i >= 0); if (i >= 0) G->SetWorldLocationAndRotation(FVector(P[i].Stall, 0), FRotator(0, P[i].StallYaw, 0));
	}
	for (int32 k = n; k < Body.Num(); ++k) Body[k]->SetVisibility(false); Here = i; Shown = n;
}

void FCityPosts::Work(FPost& Q, double Sec)
{
	// Nobody hurries and nobody stops.
	double n = Q.Hands * PerHand * Sec, In = Sum(Q.Pile); if (In > 0) { const double k = FMath::Min(1., n / In); for (int32 r = 0; r < kRounds; ++r) { const double m = Q.Pile[r] * k; Q.Pile[r] -= m; if (Round(r) != Round::Junk) Q.Done[r] += m * (1 - Fee); } }
	else if (Q.Hands > 1) { const float* M = AWCField::Mix(0, AWCField::Rich(CityPlaces::Plots()[Q.Plot].P)); for (int32 r = 0; r < kRounds; ++r) if (Round(r) != Round::Junk) Q.Done[r] += M[r] * .3 * (Q.Hands - 1) * Sec; }
	const double Rd = Sum(Q.Done); if (In > 0 && Sum(Q.Pile) < 1) { Q.bRest = true; Q.Pile = FCityLot(InPlace, 0.); } if (Q.Eta < 0 && (Rd >= Crate || (Q.bRest && Rd > 30))) { Q.bRest = false; Q.Sent = Q.Done; Q.Done = FCityLot(InPlace, 0.); Q.Eta = 20 + float(FVector2D::Distance(CityPlaces::Plots()[Q.Plot].P, GM->City->Frame().P) / 5000); }
	if (Q.Eta >= 0 && (Q.Eta -= float(Sec)) < 0) Arrive(Q);
}
void FCityPosts::Arrive(FPost& Q)
{
	auto* C = GM->City.Get(); const double n = Sum(Q.Sent); ++Q.Trips; for (int32 r = 0; r < kRounds; ++r) if (Q.Sent[r] > 0)
	{
		C->Stock(r, Q.Sent[r]); if (GM->Player() && FVector::Dist2D(GM->Player()->Feet(), FVector(C->Frame().P, 0)) < 9000) for (int32 k = 0; k < 6; ++k) C->Toss(Round(r), FVector(Ship::PadX, FMath::FRandRange(-80.f, 80.f), C->Body().DeckZ + 1500), FVector(C->BinAt(2), C->Body().DeckZ + 100) + FVector(FMath::FRandRange(-40.f, 40.f), FMath::FRandRange(-150.f, 150.f), 0), .8f + k * .09f, 60);
	}
	Q.Sent = FCityLot(InPlace, 0.); Q.Eta = -1; GM->Toast(FString::Printf(TEXT("%s: %s rounds, sorted, set down on the pad. No signature required."), *CityLand::Places()[Q.Place].Name, *Num(n))); GM->Fx->PlayUI(TEXT("Rounds_Pour_01"), .3f);
}

void FCityPosts::Guard(FPost& Q, float Dt)
{
	// There is one gun on the water tower and it has a long memory.
	auto* Mobs = GM->Mobs.Get(); if (!Q.Turret) { auto* S = GM->Scene.Get(); auto Pin = [&](USceneComponent* To, const FVector& At) { auto* C = NewObject<USceneComponent>(S); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(To); C->SetRelativeLocation(At); C->RegisterComponent(); S->AddInstanceComponent(C); return C; }; Q.Turret = Pin(S->GetRootComponent(), Q.Nest); Q.Gun = Pin(Q.Turret, FVector(0, 0, 82)); if (WCA::Mesh(TEXT("RR_Turret"))) { WCA::AddMesh(S, Q.Turret, TEXT("RR_Turret"), FTransform::Identity); WCA::AddMesh(S, Q.Gun, TEXT("RR_Turret_Gun"), FTransform::Identity); } }
	Q.Cool -= Dt; const FVector Eye = Q.Nest + FVector(0, 0, 82); if (Q.Cool <= 0 && !Mobs->Live(Q.Prey)) { Q.Prey = Mobs->Find(Eye, 5200, .3f, [&](const FVector& X) { return (X - Eye).Rotation().Pitch > -62; }); if (Q.Prey < 0) Q.Cool = .5f; }
	float Yw = Q.Aim + Dt * 8, Pt = 0; const bool bOn = Mobs->Live(Q.Prey) && FVector::Dist(Eye, Mobs->Chest(Q.Prey)) < 6000; FVector To = Eye; if (bOn) { To = Mobs->Chest(Q.Prey); const FRotator R = (To - Eye).Rotation(); Yw = float(R.Yaw); Pt = float(R.Pitch); } else Q.Prey = -1;
	const float Off = FRotator::NormalizeAxis(Yw - Q.Aim); Q.Aim = FRotator::NormalizeAxis(Q.Aim + FMath::Clamp(Off, -110 * Dt, 110 * Dt)); Q.Turret->SetWorldRotation(FRotator(0, Q.Aim, 0)); Q.Gun->SetRelativeRotation(FRotator(Pt, 0, 0));
	if (!bOn || Q.Cool > 0 || FMath::Abs(Off) > 5) return; Q.Cool = .4f; ++Q.Shots; const FVector D = (To - Eye).GetSafeNormal(), Mz = Eye + D * 156; GM->Fx->Tracer(Mz, To, FLinearColor(.6f, 1, .5f), 2.6f); GM->Fx->Flash(Mz, D, .6f); GM->Fx->Play(TEXT("MachineGun_762"), 4, Mz, .35f, .05f, 7000); GM->Fx->Blood(To, D); Mobs->Damage(Q.Prey, 75, Mz);
}

void FCityPosts::Advance(float Dt)
{
	if (!GM || !P.Num()) return; auto* Pl = GM->Player(); if (!Pl) return; const FVector2D Me(Pl->Feet()); double Far = 0; const int32 B = Closest(Me, &Far); if (Asked < 8 && (Far < 90000 || GM->Played > 60)) { const FString N = FString::Printf(TEXT("/Game/WC/Hero/SK_EX_%s"), GWho8[Asked]); const int32 w = Asked++; LoadPackageAsync(N, FLoadPackageAsyncDelegate::CreateLambda([this, w, G = TWeakObjectPtr<AWCCityMode>(GM)](const FName&, UPackage*, EAsyncLoadingResult::Type R) { if (G.IsValid() && R == EAsyncLoadingResult::Succeeded) Who[w].Reset(Got<USkeletalMesh>(FString(TEXT("SK_EX_")) + GWho8[w])); })); }
	for (auto& Q : P) { Work(Q, Dt); if ((Q.NewIn -= Dt) < 0) { Q.NewIn = 900; ++Q.Turn; Q.Bought = 0; } }
	const auto& T = CityPlaces::Plots()[P[B].Plot]; const bool bOut = !Pl->Rides(); Crowd(Far < 14000 ? B : Far > 17000 ? -1 : Here); if (Far < 14000 && P[B].Vanes) P[B].Vanes->AddLocalRotation(FRotator(0, 0, Dt * 46)); if (Far < 16000) Guard(P[B], Dt);
	const int32 Was = Near; Near = bOut && CityPlaces::At(Me, 100) == &T ? B : -1; bSoup = false; if (Near < 0) return; FPost& Q = P[Near];
	if (Was != Near) { Offer = 0; Hold = 0; GM->Announce(CityLand::Places()[Q.Place].Name.ToUpper(), Q.bMet ? TEXT("Good Measure. They remember what you owe, which is nothing") : TEXT("Good Measure. They trade, they sort, and the gun on the tower is not for you")); GM->Fx->PlayUI(TEXT("XP_Tick"), .4f); Q.bMet = true; }
	if (Pl->Where != ECityWhere::Ground) return; if (FVector2D::Distance(Me, Q.Stove) < 260) { bSoup = Pl->HP < 99.5f; Pl->HP = FMath::Min(100.f, Pl->HP + 7 * Dt); }
	for (auto& S : Stand) { const FVector2D D = Me - FVector2D(S); const double d = D.Size(); if (d < 52 && d > .1) { const FVector2D q = FVector2D(S) + D / d * 52; if (!CityPlaces::Stops(FVector(q, Pl->P.Z), 54, 175, 20)) { Pl->P.X = q.X; Pl->P.Y = q.Y; } } }
}

// ---------------------------------------------------------------- business
void FCityPosts::Deals(const FPost& Q, TArray<FDeal>& Out) const
{
	Out.Reset(); auto* Pl = GM->Player(); FRandomStream R(CityLand::Places()[Q.Place].Seed + Q.Turn * 977 + 13); auto Add = [&](EDeal K, int32 k, double Price, const FString& S) { if (!(Q.Bought >> int(K) & 1)) Out.Add({K, k, Price, S}); };
	TArray<int32> L; const bool bRare = R.FRand() < .3f; for (int32 Pass = bRare ? 0 : 1; Pass < 2 && !L.Num(); ++Pass) { for (int32 s = 0; s < FT::Shelves; ++s) for (int32 k = 1; k < FT::Kinds(s); ++k) if (!Pl->Truck.Has(s, k) && FT::Part(s, k).bFound == (Pass == 0)) L.Add(s * 8 + k); for (int32 x = 0; x < FT::Extras; ++x) if (!Pl->Truck.HasX(x) && FT::More[x].bFound == (Pass == 0)) L.Add(64 + x); }
	const float u = R.FRand(), v = R.FRand(), w = R.FRand(); if (L.Num()) { const int32 k = L[FMath::Min(L.Num() - 1, int32(u * L.Num()))]; const auto& F = FT::Find(k); const double c = F.bFound ? 950 : FMath::RoundToDouble((F.Cash * 1.5 + 40) / 10) * 10; Add(Part, k, c, FString::Printf(TEXT("%s, for the truck"), F.Name)); }
	L.Reset(); for (int32 s = 0; s < FK::Slots; ++s) for (int32 k = 1; k < FK::Sets; ++k) if (!Pl->Wear.Has(s, k)) L.Add(s * 8 + k); if (L.Num()) { const int32 k = L[FMath::Min(L.Num() - 1, int32(v * L.Num()))]; Add(Gear, k, FMath::RoundToDouble((140 + w * 140) / 10) * 10, FK::Of(k / 8, k % 8).Name); }
	Add(Fuel, 0, 45, TEXT("Half a kilometre of fuel, sent to the ship")); if (!Pl->Truck.bWreck && Pl->Truck.HoldMax() - Pl->Truck.Weighs() >= 30) Add(Steel, 0, 40, TEXT("Thirty steel, in the truck")); if (const double n = FMath::FloorToDouble(Pl->Truck.Steel); n >= 1 && !(Q.Bought >> Steel & 1)) Add(Sell, 0, -FMath::RoundToDouble(n * .6), FString::Printf(TEXT("They will take your %.0f steel"), n));
	Add(Ask, 0, 60, TEXT("Directions: everything within four kilometres, and what is still locked"));
}
bool FCityPosts::Buy(FPost& Q, const FDeal& D)
{
	auto* Pl = GM->Player(); auto* C = GM->City.Get(); if (C->Money < D.Price) { GM->Fx->PlayUI(TEXT("Error_Buzz"), .25f); GM->Toast(FString::Printf(TEXT("\"That is $%.0f. That is not $%.0f.\""), D.Price, C->Money)); return false; }
	C->Money -= D.Price; C->MoneyFlash = C->Time; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); if (D.Kind != Fuel) Q.Bought |= 1 << int(D.Kind);
	switch (D.Kind)
	{
	case Fuel: C->GiveFuel(AWCCity::FuelLeg); GM->Toast(TEXT("It will be there before you are")); break;
	case Part: Pl->Truck.Learn(D.K); GM->Announce(FString(FT::Find(D.K).Name).ToUpper(), TEXT("Sent on to the garage. Fit it from the driver's seat  [T]")); break;
	case Gear: { const int32 s = D.K / 8, k = D.K % 8; const bool bOn = Pl->Wear.Give(s, k); GM->Announce(FString(FK::Of(s, k).Name).ToUpper(), bOn ? FString(FK::Of(s, k).Does) : FString::Printf(TEXT("%s. Wardrobe  [K]"), FK::Of(s, k).Does)); break; }
	case Steel: Pl->Truck.Steel += 30; break;
	case Sell: Pl->Truck.Steel -= FMath::FloorToDouble(Pl->Truck.Steel); GM->Toast(FString::Printf(TEXT("$%.0f. Weighed twice"), -D.Price)); break;
	case Ask: { const FVector2D O = CityPlaces::Plots()[Q.Plot].P; GM->Map.See(O, 400000); if (int32 b = -1; GM->Unopened(O, b)) { const auto& S = CityPlaces::Stores()[b]; GM->Map.Pin = S.P; GM->Map.bPin = true; GM->Toast(FString::Printf(TEXT("\"%s. Somebody locked it for a reason.\"  Pinned on the map"), *CityLand::Places()[CityPlaces::Plots()[S.Plot].Place].Name)); } else GM->Toast(TEXT("\"You have had everything worth having. Go and look at the light.\"")); break; }
	}
	GM->SaveSoon(); return true;
}
double FCityPosts::Leave(FPost& Q) { auto& L = GM->Player()->Truck.Load; double n = 0; for (int32 r = 0; r < kRounds; ++r) { Q.Pile[r] += L[r]; n += L[r]; L[r] = 0; } GM->Fx->Play(TEXT("Rounds_Pour"), 4, FVector(Q.Table, 60), .8f, .1f, 4000); GM->SaveSoon(); return n; }

bool FCityPosts::Use(float Dt, bool bE, bool bNext)
{
	// The stall, the table, and whoever is standing about.
	auto* Pl = GM->Player(); if (Near < 0 || !Pl || Pl->Where != ECityWhere::Ground) { Hold = 0; return false; } FPost& Q = P[Near]; const FVector2D Me(Pl->Feet()); auto Say = [&](const FString& S, bool bWarn = false) { Pl->Prompt = S; Pl->PromptColor = bWarn ? FLinearColor(.95f, .62f, .3f) : FLinearColor(.86f, .82f, .72f); }; static bool bWas = false; const bool bHit = bE && !bWas; bWas = bE; Said = FMath::Max(0.f, Said - Dt);
	const FVector2D q = CityTurn(Me - Q.Stall, -Q.StallYaw); if (q.X > 40 && q.X < 340 && FMath::Abs(q.Y) < 250)
	{
		TArray<FDeal> L; Deals(Q, L); if (!L.Num()) { Say(TEXT("\"Sold out. Come back when there is more of everything.\"")); return true; } if (bNext) { ++Offer; GM->Fx->PlayUI(TEXT("XP_Tick"), .4f); } Offer %= L.Num(); const FDeal& D = L[Offer]; const bool bCan = GM->City->Money >= D.Price;
		Say(FString::Printf(TEXT("%s, $%.0f     [E] %s     [T] What else? %d of %d"), *D.Text, FMath::Abs(D.Price), D.Price < 0 ? TEXT("Sell") : TEXT("Buy"), Offer + 1, L.Num()), !bCan); if (bHit) Buy(Q, D); return true;
	}
	if (FVector2D::Distance(Me, Q.Table) < 270)
	{
		static const TCHAR* const Hn[] = {TEXT("Nobody"), TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four")}; const double In = Pl->Truck.bWreck ? 0 : Pl->Truck.In(), Has = Sum(Q.Pile), Ck = Hire(Q); const bool bTruck = FVector2D::Distance(FVector2D(Pl->CartP), Q.Table) < 3000 && In >= 1; const FString More = Ck > 0 ? FString::Printf(TEXT("     [T] One more pair of hands, $%.0f"), Ck) : FString();
		if (bNext && Ck > 0) { if (GM->City->Money >= Ck) { GM->City->Money -= Ck; GM->City->MoneyFlash = GM->City->Time; ++Q.Hands; GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .5f); GM->Toast(Q.Hands == 2 ? TEXT("Hired. When your pile runs out they go and find their own.") : TEXT("Hired. They have brought their own chair.")); GM->SaveSoon(); } else { GM->Fx->PlayUI(TEXT("Error_Buzz"), .25f); GM->Toast(TEXT("\"They will not do it for the soup.\"")); } }
		if (bTruck) { Hold = bE ? Hold + Dt : 0; Say(Hold > 0 ? FString::Printf(TEXT("Tipping it out  %d%%"), int32(FMath::Min(1.f, Hold / 1.6f) * 100)) : FString::Printf(TEXT("[Hold E] Leave %s mixed rounds. They keep one in five%s"), *Num(In), *More)); if (Hold > 1.6f) { Hold = 0; const double n = Leave(Q); GM->Toast(FString::Printf(TEXT("%s on the pile. They send it to the ship when it is done, about %.0f minutes."), *Num(n), FMath::Max(1., Sum(Q.Pile) / (Q.Hands * PerHand) / 60))); } }
		else { Hold = 0; Say(FString::Printf(TEXT("%s at the table. %s%s"), Hn[Q.Hands], Has >= 1 ? *FString::Printf(TEXT("%s to sort, %s ready"), *Num(Has), *Num(Sum(Q.Done))) : TEXT("They sort whatever you bring in the truck"), *More)); }
		return true;
	}
	Hold = 0; for (auto& S : Stand) if (const int32 w = int32(S.Z); GSays[w][0] && FVector2D::Distance(Me, FVector2D(S)) < 210 && ((FVector2D(S) - Me).GetSafeNormal() | FVector2D(Pl->Camera->GetForwardVector())) > .75) { Say(TEXT("[E] Ask how it is going")); if (bHit && Said <= 0) { Said = 1; GM->Toast(GSays[w][Line++ % 4]); GM->Fx->PlayUI(TEXT("XP_Tick"), .25f); } return true; }
	if (bSoup) { Say(TEXT("Soup. Nobody asks what is in it")); return true; } return false;
}
FString FCityPosts::Note(int32 Place) const { for (auto& Q : P) if (Q.Place == Place && Q.bMet) return Q.Eta >= 0 ? FString(TEXT("skiff on its way")) : Sum(Q.Pile) >= 1 ? FString::Printf(TEXT("%s to sort"), *Num(Sum(Q.Pile))) : Q.Hands > 1 ? FString::Printf(TEXT("%d at the table"), Q.Hands) : FString(TEXT("trades and sorts")); return FString(); }
FString FCityPosts::Todo() const { const auto* Pl = GM->Player(); if (Near < 0) return FString(); return Pl->Truck.In() > 100 ? TEXT("Park by the sorting table and leave the load. They sort it while you are out.") : TEXT("The stall sells. The table sorts what you bring. The soup is by the stove."); }

void FCityPosts::Keep(FArchive& A)
{
	int32 n = P.Num(); A << n; for (int32 i = 0; i < n; ++i)
	{
		FPost X; FPost* Q = &X; int32 Pl = A.IsLoading() ? -1 : P[i].Place; A << Pl; if (!A.IsLoading()) Q = &P[i]; else if (FPost* F = P.FindByPredicate([&](const FPost& q) { return q.Place == Pl; })) Q = F;
		for (FCityLot* L : {&Q->Pile, &Q->Done, &Q->Sent}) for (double& v : *L) A << v; A << Q->Hands; A << Q->Turn; A << Q->Bought; A << Q->Trips; A << Q->Eta; A << Q->NewIn; A << Q->bMet; Q->Hands = FMath::Clamp(Q->Hands, 1, MaxHands);
	}
}

// ---------------------------------------------------------------- the check   -wcposts
void AWCCityMode::Posted(float Real)
{
	static float At = 0, T0 = 0; static int32 K = 0, I = 0; static double A0 = 0, B0 = 0; At += Real; auto* P = Player(); if (!P || At < 5) return; const float S = At - T0; const auto On = [&](float t) { return S >= t && S - Real < t; }; auto Next = [&] { ++K; T0 = At; }; P->HP = K == 6 ? P->HP : 100; Mobs->bPressure = false;
	if (I >= 2 || I >= Posts.P.Num()) { if (K < 99) { K = 99; CityNote(TEXT("POSTS done")); } return; } auto& Q = Posts.P[I]; const auto& T = CityPlaces::Plots()[Q.Plot]; auto Is = [&](const TCHAR* N, bool b, const FString& More = FString()) { const FVector2D L = T.In(FVector2D(P->Feet())); CityNote(FString::Printf(TEXT("POSTS %s %s | post %d at %.0f %.0f %.0f, '%s' %s"), b ? TEXT("ok  ") : TEXT("FAIL"), N, I, L.X, L.Y, P->Feet().Z, *P->Prompt, *More)); };
	auto Put = [&](double x, double y, double z = 0) { return FVector(T.Out(FVector2D(x, y)), z); }; auto Cam = [&](const FVector& A, const FVector& B, float Fov = 70) { bWatch = true; CineAt = A; CineLook = (B - A).Rotation(); CineFov = Fov; }; auto Shot = [&](const TCHAR* N) { Snap(FString::Printf(TEXT("%s_%d"), N, I)); };
	switch (K)
	{
	case 0: Is(TEXT("every outpost has somewhere to stand"), Posts.P.Num() >= 8, FString::Printf(TEXT("%d of them"), Posts.P.Num())); City->Money = 5000; Next(); break;
	case 1: if (On(0) || S < Real * 1.5f) { P->Where = ECityWhere::Ground; P->bDocked = false; P->P = Put(-1000, -3300, 20); Field->Rest(P->P); P->CartP = Put(-1000, -3600, 30); P->CartYaw = T.Yaw + 90; Mobs->Clear(); } Mobs->Clear(); if (S < 5) Cam(Put(-3400, -4200, 1500), Put(0, 0, 100), 66); else if (S < 7) Cam(Put(3000, 3300, 1300), Put(0, 0, 100), 66); else Cam(Put(-1000, -2900, 175), Put(0, 600, 150), 80); if (On(4.5f)) Shot(TEXT("o_all")); if (On(6.5f)) Shot(TEXT("o_back")); if (On(8.5f)) Shot(TEXT("o_gate")); if (S > 9) { bWatch = false; Is(TEXT("everybody is at work"), Posts.People() == 6, FString::Printf(TEXT("%d"), Posts.People())); Next(); } break;
	case 2: Mobs->Clear(); if (On(.05f) || S < Real * 1.5f) { P->Where = ECityWhere::Cart; P->CartP = Put(-1000, -3500, 40); P->CartYaw = T.Yaw + 90; P->CartV = 0; P->Ghost.Add(EKeys::W); } P->Look(P->CartYaw, -6); if (P->CartV > 700) P->Ghost.Remove(EKeys::W); else if (P->CartV < 500) P->Ghost.Add(EKeys::W); if (T.In(FVector2D(P->CartP)).Y > -700 || S > 20) { P->Ghost.Reset(); P->CartV = 0; Is(TEXT("a truck fits through the gap"), T.In(FVector2D(P->CartP)).Y > -700); P->GhostTap.Add(EKeys::E); Next(); } break;
	case 3:
	{
		const FVector2D W = Q.Stall + CityTurn(FVector2D(430, 0), Q.StallYaw); if (On(.5f)) { P->Where = ECityWhere::Ground; P->P = FVector(W, 20); P->Look(Q.StallYaw + 180, -4); P->Ghost.Add(EKeys::W); } if (On(1.6f)) { P->Ghost.Reset(); Shot(TEXT("o_stall")); Is(TEXT("the trader has something to sell"), P->Prompt.Contains(TEXT("[E] Buy")) || P->Prompt.Contains(TEXT("[E] Sell"))); }
		if (S > 1.7f && S < 6) { TArray<FCityPosts::FDeal> L; Posts.Deals(Q, L); static double Tick = 0; if (L.IsValidIndex(Posts.Offer) && L[Posts.Offer].Kind == FCityPosts::Part) { A0 = City->Money; const int32 k = L[Posts.Offer].K; B0 = k; P->Ghost.Add(EKeys::E); T0 = At - 7; } else if (At > Tick) { Tick = At + .3; P->GhostTap.Add(EKeys::T); } }
		if (On(7.4f) || (S > 7.4f && S < 7.4f + Real)) { P->Ghost.Reset(); Is(TEXT("bought a part for the truck"), P->Truck.Knows(int32(B0)) && City->Money < A0, FString::Printf(TEXT("%s, $%.0f"), FT::Find(int32(B0)).Name, A0 - City->Money)); Next(); } if (S > 6 && S < 6.9f) { Is(TEXT("bought a part for the truck"), false); Next(); } break;
	}
	case 4:
	{
		const FVector2D O = T.In(Q.Table); if (On(.2f)) { for (double& v : P->Truck.Load) v = 0; P->Truck.Load[0] = 400; P->Truck.Load[1] = 300; P->Truck.Load[3] = 200; P->Truck.Load[7] = 100; P->P = Put(O.X, O.Y - 190, 20); P->Look(T.Yaw + 90, -8); City->Money = 5000; } if (On(1.2f)) { Shot(TEXT("o_table")); Is(TEXT("the table wants the load"), P->Prompt.Contains(TEXT("mixed rounds"))); P->Ghost.Add(EKeys::E); } if (On(4)) { P->Ghost.Reset(); Is(TEXT("the load is on their pile"), P->Truck.In() < 1 && FCityPosts::Sum(Q.Pile) > 950, FString::Printf(TEXT("%.0f"), FCityPosts::Sum(Q.Pile))); P->GhostTap.Add(EKeys::T); }
		if (On(5)) { Is(TEXT("another pair of hands"), Q.Hands == 2 && City->Money < 4900); A0 = City->Bins[0]; B0 = City->Sorted; for (int32 k = 0; k < 400; ++k) Posts.Work(Q, 1); Is(TEXT("sorted and on its way"), Q.Eta > 0 || Q.Trips > 0, FString::Printf(TEXT("eta %.0f, trips %d, %s"), Q.Eta, Q.Trips, *Posts.Note(Q.Place))); for (int32 k = 0; k < 900; ++k) Posts.Work(Q, 1); Is(TEXT("it arrives, less one in five"), Q.Trips > 0 && City->Bins[0] - A0 > 300 && City->Bins[0] - A0 < 420, FString::Printf(TEXT("%.0f of 400, trips %d, sorted %.0f more"), City->Bins[0] - A0, Q.Trips, City->Sorted - B0)); Next(); } break;
	}
	case 5: { const FVector2D O = T.In(Q.Stove); if (On(.1f)) { P->P = Put(O.X + 60, O.Y - 120, 20); P->Look(T.Yaw + 70, -2); } if (On(1.2f)) { Shot(TEXT("o_talk")); P->HP = 40; } if (S > 1.2f) { static float Low = 0; if (On(1.3f)) Low = 40; if (On(3.2f)) { Next(); } } if (S > 1.2f && S < 3.2f) P->HP = 40; if (On(2)) { const auto& Z = T.Souls; for (auto& s : Z) if (s.Who == 'H') { P->P = Put(s.P.X, s.P.Y - 150, 20); P->Look(T.Yaw + 90, -4); } } if (On(2.6f)) { Is(TEXT("somebody will talk"), P->Prompt.Contains(TEXT("how it is going"))); P->Ghost.Add(EKeys::E); } if (On(3)) P->Ghost.Reset(); if (On(3)) Is(TEXT("and says something"), ToastText.StartsWith(TEXT("\""))); break; }
	case 6: if (On(.05f)) { P->HP = 40; const FVector2D O = T.In(Q.Stove); P->P = Put(O.X, O.Y - 130, 20); } if (On(3)) { Is(TEXT("soup"), P->HP > 52, FString::Printf(TEXT("%.0f"), P->HP)); Next(); } break;
	case 7: if (On(.1f)) { P->P = Put(0, 0, 20); Q.Shots = 0; A0 = Kills; int32 n = 0; for (int32 k = 0; k < 80 && n < 14; ++k) { const FVector2D w = T.Out(FVector2D(Rng.FRandRange(-1800.f, 1800.f), Rng.FRandRange(-5200.f, -3600.f))); if (Mobs->Open(w)) n += Mobs->Spawn(w, false); } } if (S > .2f && S < 9) Cam(Put(-900, -1500, 1500), FVector(FVector2D(Q.Nest), 850), 40); if (On(5)) Shot(TEXT("o_gun")); if (On(16)) { bWatch = false; Is(TEXT("the gun on the tower earns its keep"), Q.Shots > 8 && Mobs->Alive() < 9, FString::Printf(TEXT("%d shots, %d left"), Q.Shots, Mobs->Alive())); Mobs->Clear(); K = 0; ++I; T0 = At; if (I < 2) K = 1; } break;
	}
}
