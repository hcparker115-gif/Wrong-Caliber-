// Going through other people's buildings, wearing what was in them, and changing the truck.
#include "City/CityKit.h"
#include "City/CityMode.h"
#include "City/CityCrawler.h"
#include "City/CityMobs.h"
#include "City/CityPlayer.h"
#include "City/CityScene.h"
#include "City/CityLand.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
using namespace wc; using FK = FCityKit; using FT = FCityTruck;

const FCityWear& FCityKit::Of(int32 s, int32 k)
{
	#define T_(x) TEXT(x)
	static const FCityWear W[Slots][Sets] = {
		{{T_("Cap, goggles, scarf"), T_("Keeps the dust off your opinions"), None, 0}, {T_("Respirator and lamp"), T_("A lamp where you are looking. Searches a fifth quicker"), Search, .2f}, {T_("Welding mask"), T_("An eighth off every bite"), Tough, .12f}, {T_("Glass hood"), T_("Breathe normally. Wades three tenths easier"), Wade, .3f}, {T_("Slit helmet"), T_("A sixth off every bite, and most of the view"), Tough, .16f}},
		{{T_("Plain coverall"), T_("Issued. Worn. Issued again"), None, 0}, {T_("Patched coverall"), T_("More pockets than coverall. Carries a fifth more"), Carry, .2f}, {T_("Leather bib"), T_("A seventh off every bite"), Tough, .15f}, {T_("Rubberised coat"), T_("You mend half as fast again"), Mend, .5f}, {T_("Shoulder plates"), T_("A fifth off every bite"), Tough, .2f}},
		{{T_("Sleeves"), T_("Two of them"), None, 0}, {T_("Rolled sleeves"), T_("Reloads a tenth quicker"), Quick, .1f}, {T_("Long cuffs"), T_("One bite in twelve, gone"), Tough, .08f}, {T_("Taped cuffs"), T_("Nothing gets in. Wades easier"), Wade, .15f}, {T_("Padded sleeves"), T_("Holds a gun a fifth steadier"), Steady, .2f}},
		{{T_("Fingerless wraps"), T_("Warm in principle"), None, 0}, {T_("Work gloves"), T_("Goes through a drawer a seventh quicker"), Search, .15f}, {T_("Gauntlets"), T_("One bite in twelve, gone"), Tough, .08f}, {T_("Rubber gloves"), T_("Good grip. Reloads an eighth quicker"), Quick, .12f}, {T_("Loader's gloves"), T_("Carries a fifth more"), Carry, .2f}},
		{{T_("Work trousers"), T_("They have worked"), None, 0}, {T_("Patched trousers"), T_("Lighter with every hole. A twentieth faster"), Run, .05f}, {T_("Leather apron"), T_("An eighth off every bite"), Tough, .12f}, {T_("Bloused trousers"), T_("Wades a fifth easier"), Wade, .2f}, {T_("Wide trousers"), T_("A quarter more ammunition on you"), Pocket, .25f}},
		{{T_("Boots"), T_("Left and right"), None, 0}, {T_("Laced boots"), T_("A sixteenth faster"), Run, .06f}, {T_("Spark boots"), T_("Soft soles. Sleepers sleep a third longer"), Quiet, .33f}, {T_("Rubber boots"), T_("Up to the knee. Wades a third easier"), Wade, .35f}, {T_("Toecaps"), T_("You stand squarer. Carries a seventh more"), Carry, .15f}},
		{{T_("Pouch and tin"), T_("The tin is empty"), None, 0}, {T_("Pouch, mug, rag"), T_("A quarter more ammunition on you"), Pocket, .25f}, {T_("Tool belt"), T_("Opens things a fifth quicker"), Search, .2f}, {T_("Air bottle"), T_("You mend half as fast again"), Mend, .5f}, {T_("Loader's belt"), T_("Carries a third more"), Carry, .35f}}};
	#undef T_
	return W[FMath::Clamp(s, 0, Slots - 1)][FMath::Clamp(k, 0, Sets - 1)];
}
const TCHAR* FCityKit::SlotName(int32 s) { static const TCHAR* const N[] = {TEXT("Head"), TEXT("Chest"), TEXT("Arms"), TEXT("Hands"), TEXT("Legs"), TEXT("Feet"), TEXT("Belt")}; return N[s]; }
const TCHAR* FCityKit::SetName(int32 s) { static const TCHAR* const N[] = {TEXT("Dust Money"), TEXT("Long Shift"), TEXT("The Very Last Spark"), TEXT("Clean Air Extra"), TEXT("Load Bearing")}; return N[s]; }
const TCHAR* FCityKit::SetDoes(int32 s) { static const TCHAR* const N[] = {TEXT("Five of these: a sixteenth faster. Nothing to slow you down"), TEXT("Five of these: searches a quarter quicker again"), TEXT("Five of these: another tenth off every bite"), TEXT("Five of these: loose ammunition hardly slows you"), TEXT("Five of these: carries two fifths more again")}; return N[s]; }
const TCHAR* FCityKit::StatName(int32 s) { static const TCHAR* const N[] = {TEXT(""), TEXT("Off every bite"), TEXT("Faster on foot"), TEXT("Wades easier"), TEXT("Carries more"), TEXT("Ammunition on you"), TEXT("Reloads quicker"), TEXT("Searches quicker"), TEXT("Quieter"), TEXT("Mends faster"), TEXT("Steadier aim")}; return N[s]; }
float FCityKit::Sum(int32 q) const
{
	float v = 0; for (int32 s = 0; s < Slots; ++s) if (const auto& W = Of(s, On[s]); W.Stat == q) v += W.By; static const TPair<uint8, float> Five[Sets] = {{Run, .06f}, {Search, .25f}, {Tough, .1f}, {Wade, .4f}, {Carry, .4f}}; for (int32 k = 0; k < Sets; ++k) if (Five[k].Key == q && Whole(k)) v += Five[k].Value; return q == Tough ? FMath::Min(v, .6f) : q == Search || q == Quick ? FMath::Min(v, .7f) : v;
}
bool FCityKit::Give(int32 s, int32 k) { Own[s] |= 1 << k; if (On[s] != Scarf) return false; On[s] = uint8(k); return true; }

// ---------------------------------------------------------------- buildings with something in them
namespace
{
	enum { Home, Hotel, Store, Bank, Cinema, Bath, Box, Car, Coach, Hut, Rail, Loco, Shed, Signal, Office, Ship_, Bridge, Shop, Stack, Dock, Plane, Hangar, Lounge, Watch, Magazine, Scout, Turbines, Controls, Volts, Sorts };
	struct FRoom { const TCHAR* Name; float Sec, Steel, Drives, Cash, Gear, Part; };      // how long it takes, and what a good one holds
	const FRoom GRooms[Sorts] = {{TEXT("Search the house"), 3.2f, 9, 3, 10, .13f, .05f}, {TEXT("Search the hotel"), 5.5f, 10, 8, 40, .30f, .04f}, {TEXT("Search the store"), 4.5f, 14, 5, 25, .26f, .10f}, {TEXT("Search the bank"), 5.5f, 8, 4, 190, .10f, .05f}, {TEXT("Search the cinema"), 5.f, 8, 9, 30, .34f, .03f}, {TEXT("Search the baths"), 4.f, 16, 2, 5, .22f, .06f}, {TEXT("Open the container"), 2.6f, 18, 2, 0, .06f, .20f}, {TEXT("Go through the car"), 1.6f, 6, 1, 3, .03f, .05f}, {TEXT("Go through the bus"), 2.4f, 9, 3, 12, .16f, .05f}, {TEXT("Search the hut"), 2.4f, 12, 4, 10, .14f, .16f},
		{TEXT("Go through the boxcar"), 3.f, 26, 3, 0, .16f, .24f}, {TEXT("Search the locomotive"), 5.f, 34, 12, 0, .2f, .4f}, {TEXT("Search the workshop"), 5.5f, 30, 10, 0, .3f, .4f}, {TEXT("Search the signal room"), 4.f, 8, 16, 20, .4f, .12f}, {TEXT("Search the office"), 4.5f, 6, 10, 160, .35f, .1f}, {TEXT("Search the hold"), 5.5f, 36, 6, 40, .3f, .3f}, {TEXT("Search the bridge"), 5.f, 10, 20, 90, .5f, .15f}, {TEXT("Search the shop"), 3.4f, 9, 7, 60, .42f, .06f}, {TEXT("Open the containers"), 4.f, 28, 5, 0, .2f, .26f}, {TEXT("Search the loading dock"), 4.5f, 24, 9, 20, .26f, .24f}, {TEXT("Search the airliner"), 5.f, 22, 22, 90, .46f, .2f}, {TEXT("Search the hangar"), 5.5f, 44, 16, 0, .32f, .5f}, {TEXT("Search the departures"), 4.5f, 10, 12, 180, .5f, .08f}, {TEXT("Search the tower"), 5.f, 12, 26, 40, .44f, .16f}, {TEXT("Search the magazine"), 6.f, 52, 14, 0, .5f, .4f}, {TEXT("Strip the scout car"), 4.f, 40, 12, 0, .2f, .55f}, {TEXT("Search the turbine hall"), 6.f, 60, 24, 0, .3f, .5f}, {TEXT("Search the control room"), 5.f, 14, 34, 60, .5f, .2f}, {TEXT("Open the transformer"), 4.5f, 46, 18, 0, .1f, .3f}};
	int32 SortOf(const FString& N) { static const TPair<const TCHAR*, int32> Q[] = {{TEXT("_StoreClosed"), -1}, {TEXT("_StoreOpen"), -1}, {TEXT("Boxcar"), Rail}, {TEXT("Derailed"), Rail}, {TEXT("Locomotive"), Loco}, {TEXT("EngineShed"), Shed}, {TEXT("Warehouse"), Shed}, {TEXT("SignalTower"), Signal}, {TEXT("HarbourOffice"), Office}, {TEXT("FreighterStern"), Bridge}, {TEXT("FreighterBow"), Ship_}, {TEXT("C3_Shop"), Shop}, {TEXT("C2_Stack"), Stack}, {TEXT("DeliveryDock"), Dock}, {TEXT("C4_Airliner"), Plane}, {TEXT("PropPlane"), Plane}, {TEXT("Hangar"), Hangar}, {TEXT("C4_Terminal"), Lounge}, {TEXT("ControlTower"), Watch}, {TEXT("C5_Bunker"), Magazine}, {TEXT("ScoutWreck"), Scout}, {TEXT("IssuesOffice"), Office}, {TEXT("TurbineHall"), Turbines}, {TEXT("ControlRoom"), Controls}, {TEXT("C6_Transformer"), Volts}, {TEXT("FuelTruck"), Rail}, {TEXT("Hatchback"), Car}, {TEXT("Hotel"), Hotel}, {TEXT("Store"), Store}, {TEXT("Bank"), Bank}, {TEXT("Cinema"), Cinema}, {TEXT("Baths"), Bath}, {TEXT("Container"), Box}, {TEXT("CarWreck"), Car}, {TEXT("Bus"), Coach}, {TEXT("Shed"), Hut}, {TEXT("Ruin"), Home}}; for (auto& q : Q) if (N.Contains(q.Key)) return q.Value; return -1; }
	// How far outside its walls, cm. Negative is inside.
	double Out(const FCityBlock& B, const FVector2D& P) { const FVector2D q = CityTurn(P - B.C, -B.Yaw); const double x = FMath::Abs(q.X) - B.Half.X, y = FMath::Abs(q.Y) - B.Half.Y; return FMath::Max(x, y) < 0 ? -100000 / B.Half.Size() /* inside two of them, the smaller one is meant */ : FVector2D(FMath::Max(0., x), FMath::Max(0., y)).Size(); }
}
int32 AWCScene::Door(const FVector2D& P, float Far) const
{
	int32 Best = -1; double Bd = Far; const FIntPoint A = Sq(P - FVector2D(4000, 4000)), B = Sq(P + FVector2D(4000, 4000)); for (int32 y = A.Y; y <= B.Y; ++y) for (int32 x = A.X; x <= B.X; ++x) if (auto* L = Grid.Find(FIntPoint(x, y))) for (int32 i : *L) if (!Solid[i].bFlat && FVector2D::DistSquared(Solid[i].B.C, P) < 16e6) if (const double d = Out(Solid[i].B, P); d < Bd && Sort(i) >= 0) { Bd = d; Best = i; } return Best;
}
int32 AWCScene::Sort(int32 i) const { static TMap<int32, int32> Known; const int32 k = Solid[i].Set; if (const int32* Q = Known.Find(k)) return *Q; return Known.Add(k, SortOf(Kinds[k]->GetName())); }
void AWCScene::Nearby(const FVector2D& P, double Far, TArray<int32>& Outs) const { const FIntPoint A = Sq(P - FVector2D(Far, Far)), B = Sq(P + FVector2D(Far, Far)); for (int32 y = A.Y; y <= B.Y; ++y) for (int32 x = A.X; x <= B.X; ++x) if (auto* L = Grid.Find(FIntPoint(x, y))) for (int32 i : *L) if (!Solid[i].bFlat && Sort(i) >= 0 && FVector2D::DistSquared(Solid[i].B.C, P) < Far * Far) Outs.Add(i); }

// The first streets are laid out by hand and belong to the ground itself: their buildings count from here up.
constexpr int32 GStreet = 100000;
int32 AWCCityMode::RoomSort(int32 i) const
{
	if (i < GStreet) return Scene->Sort(i); i -= GStreet; if (!Land->Blocks.IsValidIndex(i) || !Land->BlockParts.IsValidIndex(i)) return -1; const auto* M = Cast<UStaticMeshComponent>(Land->BlockParts[i]); return M && M->GetStaticMesh() && M->GetRelativeScale3D().Z > .5 ? SortOf(M->GetStaticMesh()->GetName()) : -1;
}
const FCityBlock& AWCCityMode::RoomBlock(int32 i) const { return i < GStreet ? Scene->Solid[i].B : Land->Blocks[i - GStreet]; }
int32 AWCCityMode::RoomDoor(const FVector2D& P, float Far) const
{
	int32 Best = Scene->Door(P, Far); double Bd = Best < 0 ? Far : Out(Scene->Solid[Best].B, P); for (int32 i = 0; i < Land->Blocks.Num(); ++i) if (FVector2D::DistSquared(Land->Blocks[i].C, P) < 16e6) if (const double d = Out(Land->Blocks[i], P); d < Bd && RoomSort(GStreet + i) >= 0) { Bd = d; Best = GStreet + i; } return Best;
}
void AWCCityMode::RoomsNear(const FVector2D& P, double Far, TArray<int32>& Outs) const { Scene->Nearby(P, Far, Outs); for (int32 i = 0; i < Land->Blocks.Num(); ++i) if (FVector2D::DistSquared(Land->Blocks[i].C, P) < Far * Far && RoomSort(GStreet + i) >= 0) Outs.Add(GStreet + i); }

void AWCCityMode::Stow(bool bShip)
{
	// Out of the bag: into the truck when it is beside you, into the ship when you are aboard.
	auto* P = Player(); if (!P) return; FK& K = P->Wear; FT& Q = P->Truck;
	auto Board = [&](double& S, double& D, TArray<int32>& L) { City->Salv.Steel += S; City->Salv.Drives += D; if (S + D >= 1) Toast(FString::Printf(TEXT("Brought home: %.0f steel, %.0f drives"), S, D)); S = D = 0; for (int32 k : L) Learned(k); L.Reset(); };
	if (bShip) { if (!K.Empty()) { Board(K.Steel, K.Drives, K.Finds); Fx->PlayUI(TEXT("Rounds_Pour_1"), .3f); } return; }
	if (K.Empty() || Q.bWreck) return; double Free = Q.HoldMax() - Q.Weighs(); const double s = FMath::Clamp(Free, 0., K.Steel); K.Steel -= s; Q.Steel += s; Free -= s; const double d = FMath::Clamp(FMath::FloorToDouble(Free / 2), 0., K.Drives); K.Drives -= d; Q.Drives += d; Q.Finds.Append(K.Finds); K.Finds.Reset(); if (s + d > 0) Fx->Play(TEXT("Wall_Hit"), 3, P->CartP, .25f, .2f, 1500); if (!K.Empty() && ToastAge > 3) Toast(TEXT("The truck will not hold any more. Take it home."));
}
void AWCCityMode::Unload()
{
	auto* P = Player(); if (!P) return; FT& Q = P->Truck; if (Q.Weighs() >= .5) { City->Salv.Steel += Q.Steel; City->Salv.Drives += Q.Drives; if (Q.Steel + Q.Drives >= 1) Toast(FString::Printf(TEXT("Unloaded: %.0f steel, %.0f drives"), Q.Steel, Q.Drives)); Q.Steel = Q.Drives = 0; for (int32 k : Q.Finds) Learned(k); Q.Finds.Reset(); Fx->PlayUI(TEXT("Unlock_Chime"), .4f); }
}
void AWCCityMode::Drop(const FVector& P, double& S, double& D, TArray<int32>& L)
{
	if (S + D * 2 + L.Num() < .5) return; FCityStash Q; Q.P = FVector(P.X, P.Y, Field->HeightAt(P.X, P.Y)); Q.Steel = S; Q.Drives = D; Q.Finds = L; S = D = 0; L.Reset(); Q.Part = WCA::AddMesh(Land, Land->GetRootComponent(), TEXT("Parts_Crate"), FTransform(FRotator(5, 40, -4), Q.P - FVector(0, 0, 8))); Stashes.Add(Q);
}
void AWCCityMode::Found(int32 i)
{
	// What was in there depends on the building, how near the middle it is, and how long luck has been out.
	auto* P = Player(); FK& K = P->Wear; const FCityBlock& S = RoomBlock(i); const FRoom& R = GRooms[RoomSort(i)]; const int32 Ring = CityLand::Ring(S.C); Searched.Add(i); ++K.Searches; const float Rich = (1 + .35f * Ring) * Rng.FRandRange(.55f, 1.3f); FString Got; auto Say = [&](const FString& T) { Got += Got.IsEmpty() ? T : TEXT(", ") + T; };
	if (const double c = FMath::RoundToDouble(R.Cash * Rich / 5) * 5; c > 0) { City->Money += c; Say(FString::Printf(TEXT("$%.0f"), c)); }
	bool bGood = false; const float Luck = K.Dry * .03f;
	if (Rng.FRand() < R.Gear * (1 + .3f * Ring) + Luck)
	{
		TArray<TPair<int32, float>> L; float Sum = 0; for (int32 s = 0; s < FK::Slots; ++s) for (int32 k = 1; k < FK::Sets; ++k) if (!K.Has(s, k)) { const float w = k < 3 ? 1.f : Ring > 0 ? 1.5f : .25f; L.Add({s * 8 + k, w}); Sum += w; }
		float u = Rng.FRand() * Sum; for (auto& q : L) if ((u -= q.Value) <= 0) { const int32 s = q.Key / 8, k = q.Key % 8; const bool bOn = K.Give(s, k); Announce(FString(FK::Of(s, k).Name).ToUpper(), bOn ? FString(FK::Of(s, k).Does) : FString::Printf(TEXT("%s. Wardrobe  [K]"), FK::Of(s, k).Does)); Fx->PlayUI(TEXT("Unlock_Chime"), .5f); bGood = true; break; }
	}
	if (!bGood && Rng.FRand() < R.Part * (1 + .3f * Ring) + Luck * .7f)
	{
		TArray<int32> L; const FT& Q = P->Truck; for (int32 s = 0; s < FT::Shelves; ++s) for (int32 k = 0; k < FT::Kinds(s); ++k) L.Add(s * 8 + k); for (int32 x = 0; x < FT::Extras; ++x) L.Add(64 + x); L.RemoveAll([&](int32 k) { return Q.Knows(k) || Q.Finds.Contains(k) || K.Finds.Contains(k) || Stashes.ContainsByPredicate([k](const FCityStash& H) { return H.Finds.Contains(k); }); });
		// The ones nobody sells turn up twice as often once you are past the outskirts.
		if (Ring > 0) for (int32 j = L.Num() - 1; j >= 0; --j) if (const int32 k2 = L[j]; FT::Find(k2).bFound) L.Add(k2); if (L.Num()) { const int32 k = L[Rng.RandRange(0, L.Num() - 1)]; K.Finds.Add(k); Announce(FString(FT::Find(k).Name).ToUpper(), TEXT("A piece of truck. It is only yours once it is home")); Fx->PlayUI(TEXT("Unlock_Chime"), .5f); bGood = true; }
	}
	K.Dry = bGood ? 0 : K.Dry + 1; double s = FMath::Min(K.Room(), FMath::RoundToDouble(R.Steel * Rich)), d = FMath::Min(FMath::FloorToDouble((K.Room() - s) / 2), FMath::RoundToDouble(R.Drives * Rich)); s = FMath::FloorToDouble(FMath::Max(0., s)); d = FMath::Max(0., d); K.Steel += s; K.Drives += d; if (s > 0) Say(FString::Printf(TEXT("%.0f steel"), s)); if (d > 0) Say(FString::Printf(TEXT("%.0f drives"), d));
	const int32 n = FMath::Min(P->PocketMax() - P->Pocket, Rng.RandRange(0, P->Hand().magazine)); if (n > 4) { P->Pocket += n; Say(FString::Printf(TEXT("%d rounds"), n)); }
	Toast(K.Room() < 1 ? TEXT("Your bag is full. Put it in the truck.") : Got.IsEmpty() ? FString(TEXT("Nothing. Somebody has been here with better shoes.")) : Got); Fx->Play(TEXT("Wall_Hit"), 3, P->Feet(), .3f, .1f, 1500); City->Noise(1.5f);
	// Sometimes it was occupied.
	if (Rng.FRand() < (S.High > 400 ? .34f : .16f) + .07f * Ring) { const int32 m = Rng.RandRange(2, 4 + Ring * 2); int32 Up = 0; for (int32 k = 0; k < 24 && Up < m; ++k) { const FVector2D Q = FVector2D(P->Feet()) + CityTurn(FVector2D(Rng.FRandRange(900.f, 1700.f), 0), Rng.FRandRange(0.f, 360.f)); if (Out(S, Q) > 60 && Mobs->Open(Q)) Up += Mobs->Spawn(Q, true); } if (Up && !bGood) Toast(Got + TEXT(".  It was occupied.")); }
}
void AWCCityMode::Rummage(float Dt)
{
	auto* P = Player(); if (!P || Page != ECityPage::None) return; Spots.Reset(); FK& K = P->Wear; auto* PC = UGameplayStatics::GetPlayerController(this, 0); const bool bE = P->Ghost.Contains(EKeys::E) || (PC && PC->IsInputKeyDown(EKeys::E)); const FVector Me = P->Feet(); const FVector2D Me2(Me);
	if (P->Rides()) { if (!K.Empty() && P->Where == ECityWhere::Aboard) Stow(true); SearchT = 0; SearchAt = -1; return; } if (P->bDocked && P->Where == ECityWhere::Cart) { Stow(false); if (P->Dock <= 0) Unload(); return; }
	if (!P->bDocked && (P->Where == ECityWhere::Cart || FVector::Dist2D(Me, P->CartP) < 330)) Stow(false);
	for (int32 i = 0; i < Stashes.Num(); ++i) { FCityStash& Q = Stashes[i]; const double D = FVector::Dist2D(Q.P, Me); if (D < 20000) Spots.Add({TEXT("Your bag"), Q.P + FVector(0, 0, 120), FColor(124, 221, 183)}); if (D > 260) continue; K.Steel += Q.Steel; K.Drives += Q.Drives; K.Finds.Append(Q.Finds); if (Q.Part) Q.Part->DestroyComponent(); Stashes.RemoveAt(i--); Toast(TEXT("Everything is still in it")); Fx->PlayUI(TEXT("Unlock_Chime"), .4f); if (P->Where == ECityWhere::Cart) Stow(false); }
	if (P->Where == ECityWhere::Cart)
	{
		if (P->Truck.Got(FT::Lamps) && FMath::Abs(P->CartV) < 1400) { TArray<int32> L; RoomsNear(Me2, 11000, L); L.RemoveAll([&](int32 i) { return Searched.Contains(i) || RoomSort(i) == Car; }); L.Sort([&](int32 a, int32 b) { return FVector2D::DistSquared(RoomBlock(a).C, Me2) < FVector2D::DistSquared(RoomBlock(b).C, Me2); }); for (int32 j = 0; j < FMath::Min(5, L.Num()); ++j) { const FCityBlock& S = RoomBlock(L[j]); Spots.Add({TEXT("Not searched"), FVector(S.C, FMath::Min(S.High * .6f, 700.f)), FColor(238, 176, 66)}); } } SearchAt = -1; return;
	}
	// A wreck can be put right on the spot by anybody with enough steel on them.
	if (P->Truck.bWreck && FVector::Dist2D(Me, P->CartP) < 330) { const double Has = K.Steel + P->Truck.Steel; P->Prompt = Has < 12 ? FString::Printf(TEXT("Wrecked. Twelve steel would start it. You have %.0f     Hold [R] to go home without it"), Has) : PatchT > 0 ? FString::Printf(TEXT("Patching  %d%%"), int32(PatchT / 4 * 100)) : FString(TEXT("[Hold E] Patch it up with twelve steel")); PatchT = bE && Has >= 12 ? PatchT + Dt : 0; if (PatchT > 4) { double n = 12; const double a = FMath::Min(n, P->Truck.Steel); P->Truck.Steel -= a; K.Steel -= n - a; P->Truck.HP = 45; P->Truck.bWreck = false; PatchT = 0; Toast(TEXT("It starts. Neither of you is proud of it.")); Fx->PlayUI(TEXT("Unlock_Chime"), .4f); } return; }
	if (P->bShop || P->Busy() || P->bPlan || !P->Prompt.IsEmpty()) { SearchT = 0; return; } if (Posts.Use(Dt, bE, P->Pressed(EKeys::T))) { SearchT = 0; SearchAt = -1; return; } if (Locked(Dt, bE)) { SearchT = 0; return; } const int32 i = RoomDoor(Me2, 210); if (i != SearchAt) { SearchAt = i; SearchT = 0; } if (i < 0) return; const FRoom& R = GRooms[RoomSort(i)];
	if (Searched.Contains(i)) { P->Prompt = TEXT("You have been through this one"); P->PromptColor = FLinearColor(.4f, .42f, .4f); return; } const float Sec = R.Sec * (1 - K.Sum(FK::Search)); SearchT = bE ? SearchT + Dt : 0; P->Prompt = SearchT > 0 ? FString::Printf(TEXT("Searching  %d%%"), int32(FMath::Min(1.f, SearchT / Sec) * 100)) : FString::Printf(TEXT("[Hold E] %s"), R.Name); P->PromptColor = FLinearColor(.86f, .82f, .72f);
	if (SearchT > 0 && FMath::Fmod(SearchT, .7f) < Dt) { Fx->Play(TEXT("Wall_Hit"), 3, Me, .16f, .3f, 1200); P->Jolt(); } if (SearchT >= Sec) { SearchT = 0; Found(i); }
}

// ---------------------------------------------------------------- the two panels: what the truck is made of, and what you are wearing
void AWCCityPlayer::SetPanel(int32 k)
{
	GM->City->PanelAsk = 0; if (k == Panel) return; if (k == 1 && !(bDocked && (Where == ECityWhere::Cart || Where == ECityWhere::Aboard))) { GM->Toast(TEXT("The truck has to be in the garage first")); return; } if (Panel == 1) { for (int32 s = 0; s < FT::Shelves; ++s) Truck.On(s) = Try.On(s); Truck.Fit = Try.Fit; }
	if (k == 2)
	{
		// Turn to where somebody could stand back and look at you.
		SelfYaw = GetControlRotation().Yaw - (Rides() ? GM->City->Frame().Yaw : 0); const FVector2D Me(Rides() ? L : P); float Bd = -1, By = SelfYaw; for (float a : {0.f, 35.f, -35.f, 70.f, -70.f, 110.f, -110.f, 145.f, -145.f, 180.f})
		{
			const FVector2D To = Me + CityTurn(FVector2D(470, 0), SelfYaw + a); float Clear = 200; if (Rides()) { for (const auto& T : GM->City->Things) { const FCityBlock B = GM->City->Foot(T); for (float f : {.35f, .6f, .8f, 1.f}) Clear = FMath::Min(Clear, float(Out(B, FMath::Lerp(Me, To, f)))); } }
			else for (float f : {.5f, 1.f}) if (const int32 i = GM->RoomDoor(FMath::Lerp(Me, To, f), 200); i >= 0) Clear = FMath::Min(Clear, float(Out(GM->RoomBlock(i), FMath::Lerp(Me, To, f)))); if (Clear - FMath::Abs(a) * .1f > Bd) { Bd = Clear - FMath::Abs(a) * .1f; By = SelfYaw + a; }
		}
		SelfYaw = By;
	}
	 if (k) { SetOpen(0); SetPlan(false); SetBuild(false); SetPaint(false); SetMap(false); if (bShop) SetShop(false); if (bFly) SetFly(false); PanelRow = 0; PanelWhy.Reset(); GM->Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); } Panel = k; if (k == 1) { Try = Truck; Look(GM->City->Frame().Yaw + 24, -12); PanelFar = 1; } else if (k == 2) { Mirror = 24; MirrorFar = 1; } else if (!k && Where == ECityWhere::Cart) Look(CartYaw, -6);
}
void AWCCityPlayer::YardCost(double& S, double& M, bool& bCan) const
{
	S = M = 0; bCan = true; auto Add = [&](int32 k) { if (Truck.Knows(k)) return; const auto& Q = FT::Find(k); bCan &= !Q.bFound; S += Q.Steel; M += Q.Cash; }; for (int32 s = 0; s < FT::Shelves; ++s) Add(s * 8 + Truck.On(s)); for (int32 x = 0; x < FT::Extras; ++x) if (Truck.Fit >> x & 1) Add(64 + x); bCan &= GM->City->Salv.Steel >= S && GM->City->Money >= M;
}
// You, from outside: in the wardrobe, and wherever the camera has gone off without you.
void AWCCityPlayer::ShowSelf(float Dt)
{
	const bool bWear = Panel == 2, bAway = bFly || GM->bWatch; if (!FCityFigure::Ready() || !(bWear || bAway)) { Self.Hide(); return; } Self.Dress(this, Wear); const float Face = Rides() ? GM->City->Frame().Yaw : 0;
	if (Where == ECityWhere::Cart && !bWear) { const FRotator R(CartPitch, CartYaw, CartRoll); Self.Stand(FTransform(R, CartP + R.RotateVector(Truck.Seat() - FVector(6, 0, 122))), TEXT("Drive")); return; }
	if (!bWear) { Self.Stand(FTransform(FRotator(0, SelfYaw + Face, 0), Feet()), bFly ? TEXT("Drone") : TEXT("Idle")); return; }
	// Seen from in front. The figure turns, the camera stays where there is room for it.
	const float Yw = SelfYaw + Face; const FVector At = Feet(), Dir = FRotator(0, Yw, 0).Vector(); Self.Stand(FTransform(FRotator(0, Yw + Mirror, 0), At), TEXT("Idle"));
	const float Tight = FMath::GetMappedRangeValueClamped(FVector2f(.3f, .7f), FVector2f(1, 0), MirrorFar); const FVector Look = At + FVector(0, 0, FMath::Lerp(98.f, 162.f, Tight)), Eye = Look + Dir * 530 * MirrorFar + FVector(0, 0, 22); Camera->SetWorldLocationAndRotation(Eye, (Look - Eye).Rotation()); WantFov = 42;
}
void AWCCityPlayer::Panels(float Dt)
{
	auto Is = [&](const FKey& A, const FKey& B) { return Pressed(A) || Pressed(B); }; const int32 Step = int32(Is(EKeys::S, EKeys::Down)) - int32(Is(EKeys::W, EKeys::Up)), Side = int32(Is(EKeys::D, EKeys::Right)) - int32(Is(EKeys::A, EKeys::Left)), Rows = Panel == 1 ? FT::Shelves + FT::Extras : FK::Slots; if (Step) { PanelRow = (PanelRow + Step + Rows) % Rows; PanelWhy.Reset(); GM->Fx->PlayUI(TEXT("XP_Tick"), .15f); }
	if (Panel == 2)
	{
		float MX = 0, MY = 0; if (auto* PC = Cast<APlayerController>(GetController())) PC->GetInputMouseDelta(MX, MY); Mirror -= MX * 2.2f; if (Pressed(EKeys::MouseScrollUp)) MirrorFar = FMath::Max(.3f, MirrorFar * .88f); if (Pressed(EKeys::MouseScrollDown)) MirrorFar = FMath::Min(1.25f, MirrorFar / .88f);
		if (Side) { for (int32 j = 1; j <= FK::Sets; ++j) { const int32 k = (Wear.On[PanelRow] + Side * j + FK::Sets * 5) % FK::Sets; if (Wear.Has(PanelRow, k)) { Wear.On[PanelRow] = uint8(k); break; } } GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); Pocket = FMath::Min(Pocket, PocketMax()); }
		if (Pressed(EKeys::X)) for (int32 s = 0, w = Wear.On[PanelRow]; s < FK::Slots; ++s) if (Wear.Has(s, w)) Wear.On[s] = uint8(w); if (Pressed(EKeys::E) || Pressed(EKeys::RightMouseButton) || Pressed(EKeys::K)) SetPanel(0); return;
	}
	if (!bDocked) { SetPanel(0); return; }
	if (Side) { PanelWhy.Reset(); if (PanelRow < FT::Shelves) { const int32 n = FT::Kinds(PanelRow); Truck.On(PanelRow) = uint8((Truck.On(PanelRow) + Side + n) % n); } else { const int32 x = PanelRow - FT::Shelves; Truck.Fit ^= 1 << x; if ((Truck.Fit >> x & 1) && x == FT::Roof) Truck.Fit &= ~(1 << FT::Gun); if ((Truck.Fit >> x & 1) && x == FT::Gun) Truck.Fit &= ~(1 << FT::Roof); } GM->Fx->PlayUI(TEXT("XP_Tick"), .3f); }
	if (Pressed(EKeys::X)) { for (int32 s = 0; s < FT::Shelves; ++s) Truck.On(s) = Try.On(s); Truck.Fit = Try.Fit; PanelWhy.Reset(); }
	if (Pressed(EKeys::E))
	{
		double S, M; bool bCan; YardCost(S, M, bCan); bool bLost = false; auto Miss = [&](int32 k) { bLost |= !Truck.Knows(k) && FT::Find(k).bFound; }; for (int32 s = 0; s < FT::Shelves; ++s) Miss(s * 8 + Truck.On(s)); for (int32 x = 0; x < FT::Extras; ++x) if (Truck.Fit >> x & 1) Miss(64 + x);
		if (!bCan) { PanelWhy = bLost ? TEXT("Some of that is not for sale. It has to be found") : GM->City->Salv.Steel < S ? TEXT("Not enough steel") : TEXT("Not enough money"); GM->Fx->PlayUI(TEXT("Error_Buzz"), .3f); }
		else { GM->City->Salv.Steel -= S; GM->City->Money -= M; for (int32 s = 0; s < FT::Shelves; ++s) Truck.Learn(s * 8 + Truck.On(s)); for (int32 x = 0; x < FT::Extras; ++x) if (Truck.Fit >> x & 1) Truck.Learn(64 + x); double Over = Truck.In() - Truck.Most(); if (Over > 0) for (int32 r = 0; r < kRounds; ++r) { const double q = Truck.Load[r] * Over / (Truck.Most() + Over); Truck.Load[r] -= q; GM->City->Tray[r] += q; } Try = Truck; PanelWhy = TEXT("Bolted on"); GM->Fx->PlayUI(TEXT("Unlock_Chime"), .5f); }
	}
	if (Pressed(EKeys::MouseScrollUp)) PanelFar = FMath::Max(.7f, PanelFar * .9f); if (Pressed(EKeys::MouseScrollDown)) PanelFar = FMath::Min(2.2f, PanelFar / .9f); if (Pressed(EKeys::RightMouseButton) || Pressed(EKeys::T)) { SetPanel(0); return; }
	// Seen from behind the ship, looking in through the open door.
	const FCityFrame& F = GM->City->Frame(); FRotator R = GetControlRotation(); const float Yw = FMath::Clamp(float(FRotator::NormalizeAxis(R.Yaw - F.Yaw)), -58.f, 58.f), Pt = FMath::Clamp(float(FRotator::NormalizeAxis(R.Pitch)), -32.f, 2.f); R = FRotator(Pt, F.Yaw + Yw, 0); if (auto* PC = GetController()) PC->SetControlRotation(R); const FVector At = CartP + FVector(0, 0, 95); WantFov = 60;
	Camera->SetWorldLocationAndRotation(At - R.Vector() * 640 * PanelFar - FRotationMatrix(R).GetScaledAxis(EAxis::Y) * 25, R);
}

// ---------------------------------------------------------------- the check: search a street, wear it, load it, build a truck, wreck it, get it back, keep all of it
void AWCCityMode::Loot(float Real)
{
	static float At = 0, T0 = 0; static int32 K = 0, i0 = -1; static double S0 = 0, M0 = 0; At += Real; auto* P = Player(); if (!P) return; FK& B = P->Wear; FT& Q = P->Truck; static float W = 0; const float t = At - T0, w = W; W = t; auto On = [&](float a) { return w < a && t >= a; }; auto Next = [&] { ++K; T0 = At; W = 0; P->Ghost.Reset(); };
	auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { CityNote(FString::Printf(TEXT("LOOT %s %s | bag %.0f of %.0f, truck %.0f of %.0f hp %.0f, searched %d, gear %d, $%.0f, steel %.0f, '%s' %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, B.Weighs(), B.Most(), Q.Weighs(), Q.HoldMax(), Q.HP, Searched.Num(), B.Owned(), City->Money, City->Salv.Steel, *P->Prompt, *More)); }; auto Tap = [&](const FKey& X) { P->GhostTap.Add(X); };
	auto Beside = [&](int32 i, double Off) { const auto& S = Scene->Solid[i].B; const FVector2D q = S.C + CityTurn(FVector2D(0, S.Half.Y + Off), S.Yaw); return FVector(q, Field->DriveAt(q.X, q.Y)); };
	switch (K)
	{
	case 0: if (On(3))
		{
			{ const auto& B0 = Land->Blocks[Land->BlockParts.IndexOfByPredicate([](const USceneComponent* C) { const auto* M = Cast<UStaticMeshComponent>(C); return M && M->GetStaticMesh() && M->GetStaticMesh()->GetName().Contains(TEXT("Ruin")); })]; const int32 q = RoomDoor(B0.C + CityTurn(FVector2D(0, B0.Half.Y + 90), B0.Yaw), 210); Is(TEXT("the first street has doors too"), q >= GStreet && RoomSort(q) == Home); }
			const FLandPlace* V = nullptr; for (auto& X : CityLand::Places()) if (X.Kind == EPlace::Village && Scene->In(X) > 8 && (!V || FVector2D::Distance(X.P, City->Frame().P) < FVector2D::Distance(V->P, City->Frame().P))) V = &X; if (!V) { Is(TEXT("a village"), false); K = 99; return; } TArray<int32> L; Scene->Nearby(V->P, V->R, L); for (int32 i : L) if (Scene->Solid[i].B.High > 400) { i0 = i; break; }
			P->Where = ECityWhere::Ground; P->P = Beside(i0, 700); P->bDocked = false; const FVector C = Beside(i0, 1300); P->Stand(C, 0, 0, [&](const FVector& X) { return Field->DriveAt(X.X, X.Y); }); Field->Rest(P->P); Mobs->Clear();
		} if (On(5)) { P->P = Beside(i0, 90); P->Look(Scene->Solid[i0].B.Yaw - 90, 4); } if (On(6)) { Is(TEXT("a building offers itself"), P->Prompt.Contains(TEXT("Search"))); Snap(TEXT("k_door")); M0 = City->Money; P->Ghost.Add(EKeys::E); } if (On(8)) { Is(TEXT("it takes a while"), P->Prompt.Contains(TEXT("Searching"))); Snap(TEXT("k_search")); }
		if (On(12.5f)) { Is(TEXT("something was in it"), Searched.Contains(i0) && (B.Weighs() > 1 || City->Money > M0), ToastText); Snap(TEXT("k_found")); P->Ghost.Reset(); } if (On(13)) { Is(TEXT("once each"), P->Prompt.Contains(TEXT("been through"))); Next(); } break;
	case 1: if (On(.2f)) { TArray<int32> L; Scene->Nearby(FVector2D(P->P), 160000, L); int32 n = 0; for (int32 i : L) if (!Searched.Contains(i) && n < 60) { if (B.Room() < 4) { Q.Finds.Append(B.Finds); B.Clear(); } Found(i); ++n; } Is(TEXT("sixty of them"), n == 60 && B.Owned() - FK::Slots >= 6 && B.Owned() - FK::Slots <= 26, FString::Printf(TEXT("%d found, %d pieces of gear, %d truck parts"), n, B.Owned() - FK::Slots, Q.Finds.Num() + B.Finds.Num())); Mobs->Clear(); }
		if (On(.6f)) { Q.Steel = 0; Q.Drives = 0; Q.Finds.Reset(); B.Steel = 10; B.Drives = 0; P->P = P->CartP + FVector(0, 1500, 0); } if (On(1)) { S0 = Q.Steel; P->P = P->CartP + FVector(0, 240, 0); } if (On(1.6f)) { Is(TEXT("the truck takes the bag"), B.Empty() && Q.Steel > S0); Next(); } break;
	case 2: if (On(.2f)) { P->Where = ECityWhere::Cart; Q.Fit |= 1 << FT::Lamps; } if (On(1)) { P->Look(P->CartYaw, 4); if (i0 >= 0) Searched.Remove(i0); } if (On(2)) { Is(TEXT("the lamp bar shows the rest"), Spots.Num() > 0, FString::Printf(TEXT("%d marks"), Spots.Num())); Snap(TEXT("k_lamps")); } if (On(2.3f)) { Q.Fit = 0; Q.HP = .5f; P->Cargo.Reset(); Mobs->Clear(); P->Hurt(5, P->CartP); } if (On(2.6f)) { Is(TEXT("it can be wrecked"), Q.bWreck && P->Where == ECityWhere::Ground); Snap(TEXT("k_wreck")); Q.Steel = 0; B.Steel = 4; } if (On(3.2f)) { Is(TEXT("four steel is not enough"), P->Prompt.Contains(TEXT("Twelve steel"))); P->P = P->CartP + FVector(0, 200, 0); B.Steel = 14; P->Ghost.Add(EKeys::E); }
		if (On(8)) { Is(TEXT("patched on the spot"), !Q.bWreck && Q.HP > 40); P->Ghost.Reset(); Q.bWreck = true; Q.HP = 0; B.Steel = 9; P->P = P->CartP + FVector(0, 1800, 0); P->Home(true); } if (On(9.5f)) { Is(TEXT("carried home without it"), P->Where == ECityWhere::Aboard && !P->bDocked && Stashes.Num() == 1 && B.Empty()); M0 = City->Money; P->Ghost.Add(EKeys::R); } if (On(12.5f)) { P->Ghost.Reset(); Is(TEXT("dragged home for money"), P->bDocked && !Q.bWreck && (City->Money < M0 || M0 < 1), FString::Printf(TEXT("was $%.0f"), M0)); Next(); } break;
	case 3: if (On(.2f)) { P->P = Stashes.Num() ? Stashes[0].P + FVector(100, 0, 0) : FVector::ZeroVector; P->Where = ECityWhere::Ground; } if (On(1)) { Is(TEXT("the bag is where it fell"), Stashes.Num() == 1 && B.Steel == 9); S0 = City->Salv.Steel; P->Home(false); } if (On(2)) { Is(TEXT("and comes home"), City->Salv.Steel >= S0 + 9 && B.Empty()); City->Money = 5000; City->Salv.Steel = 400; for (int32 s = 0; s < FT::Shelves; ++s) Q.Own[s] = 1; Q.OwnX = 0; P->Board(); } if (On(3)) Tap(EKeys::T); if (On(4.2f)) { Is(TEXT("into the yard"), P->Panel == 1 && P->Busy()); Snap(TEXT("k_yard")); }
		if (On(4.6f)) Tap(EKeys::D); if (On(5)) Tap(EKeys::D); if (On(5.4f)) Tap(EKeys::S); if (On(5.8f)) Tap(EKeys::D); if (On(6.4f)) { Is(TEXT("tried, not bought"), Q.Frame == 2 && Q.Cab == 1 && City->Money >= 5000 && !Q.Has(0, 2), FString::Printf(TEXT("frame %d cab %d own %d"), Q.Frame, Q.Cab, Q.Own[0])); Snap(TEXT("k_yard2")); Tap(EKeys::E); } if (On(7)) { Is(TEXT("bolted on"), Q.Has(0, 2) && Q.Has(1, 1) && City->Money < 5000 && City->Salv.Steel < 400); M0 = City->Money; Tap(EKeys::D); } if (On(7.4f)) Tap(EKeys::E); if (On(7.8f)) { Is(TEXT("some things are not for sale"), !Q.Has(1, 2) && City->Money == M0 && !P->PanelWhy.IsEmpty(), P->PanelWhy); Tap(EKeys::RightMouseButton); } if (On(8.3f)) { Is(TEXT("put back when you leave"), !P->Panel && Q.Cab == 1); Next(); } break;
	case 4: if (On(.2f)) { for (uint8& o : Q.Own) o = 255; Q.OwnX = 0x1ff; Q.Frame = 2; Q.Cab = 2; Q.Motor = 2; Q.Bed = 2; Q.Wheel = 2; Q.Blade = 1; Q.Fit = 0x1ff & ~(1 << FT::Roof); Tap(EKeys::T); } if (On(1.6f)) { Is(TEXT("everything on it"), P->Panel == 1 && Q.Guard() < .4f, FString::Printf(TEXT("%.1f t, %.0f km/h, takes %.0f%%"), Q.Mass() / 1000, Q.Fast() * .036, Q.Guard() * 100)); Snap(TEXT("k_strong")); } if (On(2)) Tap(EKeys::RightMouseButton); if (On(2.5f)) P->Ghost.Add(EKeys::W); if (On(7)) { Is(TEXT("it fits through the door"), !P->bDocked && P->CartV > 100); P->Ghost.Reset(); bWatch = true; } if (t > 7 && t < 14) { const FVector C = P->CartP; CineAt = C + FRotator(0, P->CartYaw + 40, 0).Vector() * 780 + FVector(0, 0, 260); CineLook = (C + FVector(0, 0, 90) - CineAt).Rotation(); CineFov = 60; }
		if (On(8.5f)) Snap(TEXT("k_out")); if (On(9)) { Q.Load[int32(Round::R762)] = 200; for (int32 k = 0; k < 6; ++k) Mobs->Spawn(FVector2D(P->CartP) + CityTurn(FVector2D(1900, 0), k * 60.f), false); } if (On(11)) Snap(TEXT("k_gun")); if (On(11.6f)) { Q.Cab = 0; Q.Fit &= ~(1 << FT::Plates); } if (t > 11.6f && t < 14) { const FRotator Y(0, P->CartYaw, 0); const FVector S = P->CartP + Y.RotateVector(Q.Seat() - FVector(0, 0, 20)); CineAt = S + Y.RotateVector(FVector(230, -190, 70)); CineLook = (S - CineAt).Rotation(); CineFov = 45; } if (On(12.8f)) Snap(TEXT("k_seat")); if (On(14)) { bWatch = false; Is(TEXT("the roof gun looks after it"), Q.Shots > 5, FString::Printf(TEXT("%.0f shots, %d in it"), Q.Shots, Q.GunMag)); Next(); } break;
	case 5: if (On(.2f)) { P->Home(false); P->L += FVector(380, 330, 0); for (uint8& o : B.Own) o = 31; } if (On(1.4f)) Tap(EKeys::K); if (On(2)) { Is(TEXT("the wardrobe"), P->Panel == 2); for (uint8& o : B.On) o = FK::Loader; } if (On(2.6f)) { Is(TEXT("a whole set does more"), B.Whole(FK::Loader) && B.Sum(FK::Carry) > 1 && B.Sum(FK::Tough) > .3f, FString::Printf(TEXT("carry %.2f tough %.2f"), B.Sum(FK::Carry), B.Sum(FK::Tough))); P->Mirror = -30; Snap(TEXT("k_wear")); } if (On(2.8f)) Tap(EKeys::D); if (On(3.2f)) { Is(TEXT("something else on your head"), B.On[0] != FK::Loader); P->MirrorFar = .3f; } if (On(3.5f)) { Snap(TEXT("k_head")); } if (On(3.6f)) { for (int32 z = 0; z < 7; ++z) B.On[z] = FK::Welder; P->MirrorFar = 1; P->Mirror = 25; } if (On(4)) Snap(TEXT("k_weld")); if (On(4.1f)) for (int32 z = 0; z < 7; ++z) B.On[z] = uint8((z * 2 + 1) % 5); if (On(5)) { Snap(TEXT("k_mix")); } if (On(5.4f)) Tap(EKeys::E); if (On(6.2f)) { for (uint8& o : B.On) o = FK::Loader; Is(TEXT("dressed"), !P->Panel); const float H = P->HP; P->Fade = 0; P->Hurt(10, FVector::ZeroVector); Is(TEXT("a bite is less of one"), H - P->HP < 9 && H - P->HP > 1, FString::Printf(TEXT("%.1f of 10"), H - P->HP)); CityNote(TEXT("LOOT done")); K = 99; } break;
	default: break;
	}
}
