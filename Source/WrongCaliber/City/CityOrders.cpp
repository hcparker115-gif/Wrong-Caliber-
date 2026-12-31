#include "City/CityOrders.h"
#include "City/CityCrawler.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Game/WCFx.h"
using namespace wc;
static const FTransform ONo(FQuat::Identity, FVector(0, 0, -9000), FVector(.001f));
static FString Num(double N) { return FText::AsNumber(int64(N)).ToString(); }

void FCityOrders::Setup(AWCCity* InCity, Round Own)
{
	City = InCity; const Round B = Own == Round::R556 ? Round::R9mm : Own == Round::R9mm ? Round::Slug : Round::R556;
	Defs = {
		{TEXT("THE FIRST LINE"), TEXT("Edge lane, starboard"), TEXT("Guns beside it feed themselves. Lead a picker into it."), {{Own, 400}}},
		{TEXT("FULL CIRCLE"), TEXT("Edge lane, all the way round"), TEXT("Any gun, anywhere on the rail"), {{Own, 1000}, {B, 1000}}, ECityOrder::FirstLine},
		{TEXT("BACK IN BUSINESS"), TEXT("Wide ramp, stern gate, ploughs"), TEXT("Backs up twice as fast. The gate slows down visitors."), {{Round::Slug, 800}, {Round::Count, 2, true}}},
		{TEXT("SECOND OPINION"), TEXT("Autopilot that steers round buildings"), TEXT("Drop a beacon behind a block and it finds the way"), {{Round::R9mm, 600}, {Round::R556, 600}}},
		{TEXT("TASTE"), TEXT("Autopilot that minds the tray"), TEXT("Slows for good ground, hurries over bare road"), {{Round::R556, 900}, {Round::Slug, 900}}, ECityOrder::Opinion},
		{TEXT("CORNER OFFICE"), TEXT("Corner tubs, a second old gun, four guns under the rim"), TEXT("The guns under the rim fire straight down and eat 7.62 from the bins"), {{Round::R762, 600}, {Round::Count, 1, true}}},
		{TEXT("MORE SHIP, 1 OF 2"), TEXT("Belt, a picker, and a promise"), TEXT("The works has seen the bearings. The other half of the bill comes next."), {{Round::R556, 4000}, {Round::R9mm, 4000}, {Round::R762, 1500}}, ECityOrder::Corner},
		{TEXT("MORE SHIP, 2 OF 2"), TEXT("Hull 02. Twelve metres longer, four wider."), TEXT("Park with room on every side. They cut it in half where it stands."), {{Round::Slug, 4000}, {Round::Count, 1, true}}, ECityOrder::ShipA},
		{TEXT("BIGGER MOUTH"), TEXT("Third scoop, side ploughs, a deeper tray"), TEXT("Clears the whole width of the bow. Chews faster. Swallows more."), {{Round::R556, 2000}, {Round::R9mm, 2000}, {Round::R762, 1500}}, ECityOrder::ShipB},
		{TEXT("SECOND LANE"), TEXT("Two lanes on every edge belt, and bucket lifts"), TEXT("Each caliber keeps to its own side. The old guns upstairs get room service."), {{Round::R556, 3000}, {Round::Slug, 2500}, {Round::R762, 2000}}, ECityOrder::Mouth},
		{TEXT("SAVINGS ACCOUNT"), TEXT("Two silos and a bigger landing pad"), TEXT("What is in a silo stays yours. The courier now pays bulk rates."), {{Round::R9mm, 4000}, {Round::Slug, 3000}, {Round::R762, 2500}}, ECityOrder::Lanes},
		{TEXT("FINDERS, KEEPERS"), TEXT("Travelling salvage crane"), TEXT("It lifts wrecks, and small shops. Where you put them is your problem."), {{Round::R556, 4000}, {Round::R9mm, 3000}, {Round::R762, 3000}}, ECityOrder::Savings},
		{TEXT("OUTRIGGERS, 1 OF 2"), TEXT("Two shops' worth of belt, and planning permission"), TEXT("Somebody at the works owns a harbour. Owned."), {{Round::R556, 6000}, {Round::R9mm, 6000}, {Round::R762, 4000}}, ECityOrder::Finders},
		{TEXT("OUTRIGGERS, 2 OF 2"), TEXT("Twelve metres longer, twelve wider, with plots"), TEXT("Park with room on every side and put the crane away. Shops on a plot work half as hard again."), {{Round::Slug, 6000}, {Round::Count, 2, true}}, ECityOrder::WideA},
		{TEXT("FOUR OF A KIND"), TEXT("Four-barrel .50 station, for a plot"), TEXT("Reaches a hundred metres. Feed it by belt, and never stop."), {{Round::R762, 5000}, {Round::R50, 1500}, {Round::Count, 1, true}}, ECityOrder::WideB},
		{TEXT("LARGE CHANGE"), TEXT("Twin 40 mm station, for a plot"), TEXT("For crowds, and for things with wheels. It needs a picker of its own."), {{Round::R50, 3000}, {Round::R40mm, 800}, {Round::Count, 2, true}}, ECityOrder::Quad},
		{TEXT("A ROOM WITH A VIEW"), TEXT("Bridge tower, survey mast, eight beacons"), TEXT("Twice the road, planned from three floors up. The lookout tells you what is coming."), {{Round::R762, 6000}, {Round::R50, 3000}, {Round::Count, 2, true}}, ECityOrder::Twin},
		{TEXT("SOME ASSEMBLY REQUIRED"), TEXT("Press hall and assembly shop, for plots"), TEXT("One presses what you lack out of what you have. The other builds guns to taste."), {{Round::R762, 8000}, {Round::R50, 4000}, {Round::Count, 3, true}}, ECityOrder::View},
		{TEXT("UPSTAIRS"), TEXT("A second row of guns, bucket lifts, and a train"), TEXT("Thirty-two seats above the walk. The train hangs on the stern and fetches scrap by itself."), {{Round::R50, 5000}, {Round::R40mm, 1500}, {Round::Count, 3, true}}, ECityOrder::Works},
		{TEXT("SOMETHING FROM THE MIDDLE"), TEXT("A core, and a cradle to keep it in"), TEXT("Two plots. No more fuel. The courier wore gloves and would not stop for tea."), {{Round::R50, 6000}, {Round::R40mm, 3000}, {Round::Count, 4, true}}, ECityOrder::Upstairs},
	};
	// Local +Y of the dock faces the deck, so the lever is where the hands are.
	Root = NewObject<USceneComponent>(City); Root->SetMobility(EComponentMobility::Movable); Root->SetupAttachment(City->GetRootComponent()); Root->SetRelativeLocationAndRotation(FVector(DockX, DockY, City->Body().DeckZ), FRotator(0, -90, 0)); Root->RegisterComponent();
	auto Mesh = [&](const TCHAR* N, const FVector& P) { return WCA::AddMesh(City, Root, N, FTransform(P)); };
	Mesh(TEXT("BW_Dock"), FVector::ZeroVector); Lever = Mesh(TEXT("BW_Dock_Lever"), FVector(0, 55, 96));
	for (int32 k = 0; k < 3; ++k)
	{
		const float X = -100 + 100 * k; Crate[k] = Mesh(TEXT("BW_Crate"), FVector(X, 0, 8)); Lid[k] = Mesh(TEXT("BW_Crate_Lid"), FVector(X, -43, 78)); Cargo[k] = Mesh(TEXT("Parts_Crate"), FVector(X, 0, 22));
		auto* T = NewObject<UTextRenderComponent>(City); T->SetupAttachment(Root); T->SetRelativeLocationAndRotation(FVector(X, 47, 44), FRotator(0, 90, 0)); T->SetWorldSize(11); T->SetHorizontalAlignment(EHTA_Center); T->SetVerticalAlignment(EVRTA_TextCenter); T->SetTextRenderColor(FColor(26, 25, 22)); T->RegisterComponent(); City->AddInstanceComponent(T); Tag[k] = T;
	}
	auto* Board = WCA::AddMesh(City, City->GetRootComponent(), TEXT("BW_Board"), FTransform(FVector(BoardX, DockY, City->Body().DeckZ)));
	static const float Z[] = {193, 175, 158, 143, 128, 108}, S[] = {17, 10.5f, 13.5f, 13.5f, 13.5f, 10};
	for (int32 k = 0; k < 6; ++k) { auto* T = NewObject<UTextRenderComponent>(City); T->SetupAttachment(Board); T->SetRelativeLocation(FVector(12.5, 0, Z[k])); T->SetWorldSize(S[k]); T->SetHorizontalAlignment(EHTA_Center); T->SetVerticalAlignment(EVRTA_TextCenter); T->SetTextRenderColor(k == 0 ? FColor(96, 14, 2) : FColor(3, 3, 3)); T->RegisterComponent(); City->AddInstanceComponent(T); Text[k] = T; }
	Box = WCA::AddMesh(City, City->GetRootComponent(), TEXT("BW_PartBox"), FTransform(FRotator(0, 90, 0), FVector(Ship::PadX + 40, 0, City->Body().DeckZ + 8))); Box->SetVisibility(false, true);
	City->Fixed.Add({FVector2D(BoardX, DockY), FVector2D(9, 92), 0, 210}); bDirty = true;
}
bool FCityOrders::Open(int32 o) const { return !Done[o] && !(Busy() && Sent == ECityOrder(o)) && (Defs[o].After == ECityOrder::Count || Done[int(Defs[o].After)]) && (o != int32(ECityOrder::Middle) || City->Deepest >= 2) && (o != int32(ECityOrder::ShipA) || (City->bCrossed && Done[int(ECityOrder::FullCircle)] && Done[int(ECityOrder::Business)])); }
void FCityOrders::PlaceBox() { if (Box) Box->SetRelativeLocation(FVector(Ship::PadX + 40, 0, City->Body().DeckZ + 8)); }
void FCityOrders::Next() { for (int32 k = 1; k <= Defs.Num(); ++k) { const int32 o = (At + k) % Defs.Num(); if (Open(o)) { At = o; break; } } bDirty = bSeen = true; }
double FCityOrders::Need(Round R) const { if (!Open(At)) return 0; double n = 0; for (int32 k = 0; k < Now().Wants.Num(); ++k) if (!Now().Wants[k].bParts && Now().Wants[k].R == R) n += Now().Wants[k].N - Load[At][k]; return n; }
double FCityOrders::Give(Round R, double N)
{
	if (!Open(At)) return 0; for (int32 k = 0; k < Now().Wants.Num(); ++k) if (const auto& W = Now().Wants[k]; !W.bParts && W.R == R) { const double n = FMath::Min(N, W.N - Load[At][k]); if (n <= 0) return 0; Load[At][k] += n; bDirty = true; if (Load[At][k] >= W.N) City->Sound(TEXT("Unlock_Chime")); return n; }
	return 0;
}
bool FCityOrders::WantsParts() const { if (Open(At)) for (int32 k = 0; k < Now().Wants.Num(); ++k) if (Now().Wants[k].bParts && Load[At][k] < Now().Wants[k].N) return true; return false; }
bool FCityOrders::GiveParts() { if (Parts < 1 || !Open(At)) return false; for (int32 k = 0; k < Now().Wants.Num(); ++k) if (Now().Wants[k].bParts && Load[At][k] < Now().Wants[k].N) { --Parts; Load[At][k] += 1; bDirty = true; return true; } return false; }
bool FCityOrders::Full() const { if (!Open(At)) return false; for (int32 k = 0; k < Now().Wants.Num(); ++k) if (Load[At][k] < Now().Wants[k].N - .01) return false; return true; }
bool FCityOrders::Pull(FString* Why)
{
	auto No = [&](const TCHAR* S) { if (Why) *Why = S; return false; }; if (Busy()) return No(TEXT("One shipment at a time")); if (!Full()) return No(TEXT("The crates are not full yet")); if (!City->SendSkiff()) return No(TEXT("The courier is busy. Try again when it has left."));
	Sent = ECityOrder(At); Flight = Out; LeverA = 1; ++Shipped; bDirty = true; City->Noise(18); return true;
}
void FCityOrders::Landing()
{
	// Out: the goods go aboard. Back: the new part is on the pad, waiting to be opened.
	if (Flight == Out) { bDirty = true; Eta = 9; } else if (Flight == Back) { Flight = Landed; Box->SetVisibility(true, true); if (City->Toast) City->Toast(TEXT("Delivery on the courier pad. Go and open it.")); }
}
void FCityOrders::Gone() { if (Flight == Out) { Flight = Away; for (int32 o = 0; o < Defs.Num() && !Open(At); ++o) At = (At + 1) % Defs.Num(); bDirty = true; } }
bool FCityOrders::OpenBox()
{
	if (Flight != Landed) return false; if (Sent == ECityOrder::WideB && (City->Crane.Load >= 0 || City->Crane.Out())) { if (City->Toast) City->Toast(TEXT("Put away the crane first. The fitters will not work under it.")); return false; } if ((Sent == ECityOrder::ShipB || Sent == ECityOrder::WideB) && !City->RoomToGrow()) { if (City->Toast) City->Toast(TEXT("It says THIS SIDE UP and NOT HERE. Park with more room on both sides, then open it.")); return false; } if (FString Why; Sent == ECityOrder::View) { City->Tower.Setup(City); if (!City->Tower.Room(&Why)) { if (City->Toast) City->Toast(Why); return false; } } if (FString Why; Sent == ECityOrder::Upstairs && !City->Attic.Room(&Why)) { if (City->Toast) City->Toast(Why); return false; } Flight = Idle; const int32 o = int32(Sent); Sent = ECityOrder::Count; Done[o] = true; Box->SetVisibility(false, true); if (!Open(At)) for (int32 k = 0; k < Defs.Num() && !Open(At); ++k) At = (At + 1) % Defs.Num();
	bDirty = true; City->Reward(ECityOrder(o)); if (City->Announce) City->Announce(Defs[o].Gets, Defs[o].Sub); return true;
}
FString FCityOrders::Line(int32 k) const
{
	if (k >= Now().Wants.Num()) return FString(); const auto& W = Now().Wants[k]; return W.bParts ? FString::Printf(TEXT("%.0f of %.0f crates of parts"), Load[At][k], W.N) : FString::Printf(TEXT("%s of %s  %s"), *Num(Load[At][k]), *Num(W.N), *WCA::RoundName(W.R).ToString());
}
void FCityOrders::Show()
{
	bDirty = false; const bool b = Open(At); auto Set = [&](int32 k, const FString& S) { Text[k]->SetText(FText::FromString(S)); };
	if (!b) { Set(0, Busy() ? TEXT("IN THE POST") : TEXT("NOTHING ON ORDER")); Set(1, Busy() ? TEXT("The courier has your goods") : AllDone() ? TEXT("You own everything in the catalogue") : Done[int(ECityOrder::Upstairs)] ? TEXT("The rest comes from further in. Four km from the glow") : City->bCrossed ? TEXT("The big one wants everything else first") : TEXT("Two bearings first. Read the warm rounds.")); for (int32 k = 2; k < 6; ++k) Set(k, FString()); }
	else { Set(0, Now().Name); Set(1, Now().Gets); for (int32 k = 0; k < 3; ++k) Set(2 + k, Line(k)); int32 n = 0; for (int32 o = 0; o < Defs.Num(); ++o) n += Open(o); Set(5, Full() ? FString(TEXT("COMPLETE. PULL THE LEVER.")) : n > 1 ? FString::Printf(TEXT("%d orders open"), n) : FString(TEXT("Goods stay loaded. Take your time."))); }
	Crates();
}
void FCityOrders::Crates()
{
	const bool b = Open(At) || (Flight == Out && int32(Sent) == At && City->Skiff != ECitySkiff::Leaving);
	for (int32 k = 0; k < 3; ++k)
	{
		const bool bUse = b && k < Now().Wants.Num(); const FCityWant W = bUse ? Now().Wants[k] : FCityWant(); Crate[k]->SetVisibility(bUse); Lid[k]->SetVisibility(bUse && Load[At][k] >= W.N); Cargo[k]->SetVisibility(bUse && W.bParts && Load[At][k] > 0);
		Tag[k]->SetText(!bUse ? FText::GetEmpty() : W.bParts ? FText::FromString(TEXT("PARTS")) : FText::FromString(WCA::RoundName(W.R).ToString().ToUpper())); Tag[k]->SetWorldSize(W.R == Round::Slug ? 8 : 11);
		const Round R = bUse && !W.bParts ? W.R : Round::Count; if (R != HeapR[k]) { if (Heap[k]) Heap[k]->DestroyComponent(); Heap[k] = nullptr; HeapR[k] = R; HeapN[k] = 0; if (R != Round::Count) { Heap[k] = WCA::AddInstanced(City, Root, WCA::Mesh(FString(TEXT("Rounds_")) + WCA::RoundId(R)), false, false); Heap[k]->SetHasPerInstancePrevTransforms(false); TArray<FTransform> H; H.Init(ONo, 150); Heap[k]->AddInstances(H, false, false, false); } }
		if (!Heap[k]) continue; const double Fill = Load[At][k] / FMath::Max(1., W.N); const int32 Want = Load[At][k] < 1 || Fill >= 1 ? 0 : FMath::Clamp(int32(150 * Fill), 6, 150); if (Want == HeapN[k]) continue; FRandomStream S(17 + k);
		for (int32 i = 0; i < 150; ++i) { const float X = S.FRandRange(-34.f, 34.f), Y = S.FRandRange(-34.f, 34.f), P = S.FRandRange(-20.f, 20.f), Ya = S.FRandRange(0.f, 360.f); if ((i < Want) != (i < HeapN[k])) Heap[k]->UpdateInstanceTransform(i, i < Want ? FTransform(FRotator(P, Ya, 0), FVector(-100 + 100 * k + X, Y, 18 + i / 150.f * 52), FVector(2.f)) : ONo, false, false, true); }
		HeapN[k] = Want; Heap[k]->MarkRenderStateDirty();
	}
}
void FCityOrders::Advance(float Dt)
{
	if (Flight == Away && (Eta -= Dt) <= 0 && City->SendSkiff()) { Flight = Back; bDirty = true; }
	LeverA = FMath::FInterpTo(LeverA, Flight == Idle || Flight == Landed ? 0.f : 1.f, Dt, 5); if (Lever) Lever->SetRelativeRotation(FRotator(-55 * LeverA, 0, 0));
	if (bDirty) Show();
}
