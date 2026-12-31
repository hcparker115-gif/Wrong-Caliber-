// Saving. A save is a list of named boxes, so an older one still opens after the game has grown: a box nobody knows is skipped, a box that is missing leaves things as they were.
// Loading earns everything again in the same order, then puts every number, belt, gun and heap of ammunition back where it was.
#include "City/CityMode.h"
#include "City/CityPlaces.h"
#include "City/CityLand.h"
#include "City/CityScene.h"
#include "City/CityMobs.h"
#include "City/CityPlayer.h"
#include "City/CityRigs.h"
#include "Game/WCAssets.h"
#include "Game/WCFx.h"
#include "WrongCaliber.h"
#include "Async/Async.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "GameFramework/Controller.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
using namespace wc;

namespace
{
	constexpr uint32 Magic = 0x53434357; constexpr int32 Format = 1;
	TFuture<bool> Writing;
	// Wait for the last one and let go of it. Held on to until the program ends, it takes the whole thing down on the way out.
	bool Written() { if (!Writing.IsValid()) return true; const bool b = Writing.Get(); Writing.Reset(); return b; }

	// Reads or writes, whichever the archive is for. Reading stops quietly where an older save ends.
	struct FKeep
	{
		FArchive& A; TArray<int32> Kinds, Orders, Rounds;      // where each kept number is now
		bool In() const { return A.IsLoading(); }
		template<class T> void operator()(T& V) { if (In() && A.AtEnd()) return; A << V; }
		void operator()(bool& V) { uint8 b = V; (*this)(b); V = b != 0; }
		template<class T> void Enum(T& V) { uint8 b = uint8(V); (*this)(b); V = T(b); }
		void At(const TArray<int32>& Map, uint8& b) { if (In() && b != 255) b = Map.IsValidIndex(b) && Map[b] >= 0 ? uint8(Map[b]) : 255; }
		void Kind(ECityThing& V) { uint8 b = V == ECityThing::Count ? 255 : uint8(V); (*this)(b); At(Kinds, b); V = b == 255 ? ECityThing::Count : ECityThing(b); }
		void Round(wc::Round& V) { uint8 b = V == wc::Round::Count ? 255 : uint8(V); (*this)(b); At(Rounds, b); V = b == 255 ? wc::Round::Count : wc::Round(b); }
		// A row of numbers, one for each of something that has a name.
		template<class T> void Row(T* V, int32 N, const TArray<int32>* Map = nullptr) { int32 n = N; (*this)(n); for (int32 i = 0; i < n; ++i) { const int32 j = !In() ? i : Map ? (Map->IsValidIndex(i) ? (*Map)[i] : -1) : i < N ? i : -1; T Q = j >= 0 ? V[j] : T(); (*this)(Q); if (j >= 0) V[j] = Q; } }
		void Names(TArray<int32>& Map, int32 N, TFunctionRef<FString(int32)> Name) { TArray<FString> S; if (!In()) for (int32 i = 0; i < N; ++i) S.Add(Name(i)); (*this)(S); Map.Reset(); if (In()) for (auto& s : S) { int32 k = -1; for (int32 i = 0; i < N && k < 0; ++i) if (Name(i) == s) k = i; Map.Add(k); } }
	};
	FString Folder() { return FPaths::ProjectSavedDir() / TEXT("Cities"); }
	// Unattended runs and the skip-ahead starts each keep to a file of their own. Nobody's real city is ever touched by either.
	FString Path()
	{
		const TCHAR* Cmd = FCommandLine::Get(); FString N = TEXT("city"), S; if (int32 F = 0; FParse::Value(Cmd, TEXT("wcfrom="), F)) N += FString::Printf(TEXT("_from%d"), F); if (FString(Cmd).Contains(TEXT("wcquit="))) { FParse::Value(Cmd, TEXT("wcset="), S); N = TEXT("test_") + S; } return Folder() / N + TEXT(".city");
	}
	struct FHead { FString Label; TArray<uint8> Data; };
	bool Read(const FString& File, FHead& Out, bool bAll)
	{
		TArray<uint8> B; if (!FFileHelper::LoadFileToArray(B, *File, FILEREAD_Silent) || B.Num() < 24) return false; FMemoryReader A(B); uint32 M = 0, Crc = 0; int32 V = 0, Raw = 0; TArray<uint8> Z;
		A << M; A << V; if (M != Magic || V != Format) return false; A << Out.Label; A << Raw; A << Crc; A << Z; if (A.IsError() || Raw <= 0 || Raw > 64 << 20 || FCrc::MemCrc32(Z.GetData(), Z.Num()) != Crc) return false; if (!bAll) return true;
		Out.Data.SetNumUninitialized(Raw); return FCompression::UncompressMemory(NAME_Zlib, Out.Data.GetData(), Raw, Z.GetData(), Z.Num());
	}
	bool Write(const FString& File, const FString& Label, const TArray<uint8>& Data)
	{
		int32 n = FCompression::CompressMemoryBound(NAME_Zlib, Data.Num()), Raw = Data.Num(), V = Format; uint32 M = Magic; TArray<uint8> Z, B; Z.SetNumUninitialized(n); if (!FCompression::CompressMemory(NAME_Zlib, Z.GetData(), n, Data.GetData(), Raw)) return false; Z.SetNum(n);
		uint32 Crc = FCrc::MemCrc32(Z.GetData(), n); FString L = Label; FMemoryWriter A(B); A << M; A << V; A << L; A << Raw; A << Crc; A << Z;
		// Written next to the old one first, so that a power cut costs a minute and not a city.
		auto& F = IFileManager::Get(); const FString New = File + TEXT(".new"); if (!FFileHelper::SaveArrayToFile(B, *New)) return false; if (F.FileExists(*File)) F.Move(*(File + TEXT(".bak")), *File, true, true); return F.Move(*File, *New, true, true);
	}
}

// ---------------------------------------------------------------- the private parts
void AWCField::Keep(FArchive& A)
{
	// A thirty-second of a centimetre is a thirty-second of a round. Only tiles somebody has dug are written down.
	TArray<uint16> Q; if (!A.IsLoading()) Q.Add(2); A << Q; if (A.IsLoading()) { const double n = Net; Stop(); Forget(); Net = n; } /* holes made behind the title are not part of the saved city */ auto In = [](uint16 v) { return v / 32.f; }; auto Out = [](float v) { return uint16(FMath::Clamp(FMath::RoundToInt32(v * 32), 0, 65535)); }; constexpr int32 N = Chunk * Chunk;
	if (A.IsLoading() && Q.Num() == 80000)
	{
		// From when the world was one street, 400 by 200.
		TArray<uint16> T; A << T; if (T.Num() == Q.Num()) for (int32 i = 0; i < Q.Num(); ++i) { const int32 x = SI + i % 400, y = SJ + i / 400, k = y % Chunk * Chunk + x % Chunk; FTile& M = Mine(x, y); M.H[k] = In(Q[i]); M.Top[k] = In(T[i]); }
	}
	else
	{
		int32 n = Dug; A << n; if (!A.IsLoading()) for (int32 t : Live) { if (!Tiles[t]->bDug) continue; TArray<uint16> D; D.Reserve(N * 2); for (float v : Tiles[t]->H) D.Add(Out(v)); for (float v : Tiles[t]->Top) D.Add(Out(v)); A << t; A << D; }
		else for (int32 i = 0; i < n && !A.IsError(); ++i) { int32 t = 0; TArray<uint16> D; A << t; A << D; if (t < 0 || t >= CX * CY || D.Num() != N * 2) continue; FTile& M = Mine(t % CX * Chunk, t / CX * Chunk); for (int32 k = 0; k < N; ++k) { M.H[k] = In(D[k]); M.Top[k] = In(D[N + k]); } }
	}
	A << Taken; if (A.IsLoading()) { for (auto& S : Slots) S.Dirty = 100; FarAt = FIntPoint(-1, -1); }
}
void AWCMobs::Sleepers(TArray<FVector2D>& Out) const { for (int32 i = 0; i < Max; ++i) if (Live(i) && M[i].bSleep) Out.Add(FVector2D(M[i].P)); }
void FCityTrain::Owed(TArray<int32>& Kinds, int32& Scrap) const { for (auto& Q : Cargo) if (Q.bScrap) ++Scrap; else Kinds.Add(Q.Kind); }
void AWCCity::Settle(const FVector2D& P, float Yaw)
{
	Drive.F.P = P; Drive.F.Yaw = Yaw; Drive.V = 0; Drive.Leg = 0; Drive.bFacing = false; bTread = bGo = bBack = bInBank = bBiteOk = false; Thick = Swing = 0; Hold = ECityHold::NoOrder; WayFrom = WayGoal = FVector2D(1e9, 0); WayLast.Reset(); Flights.Reset(); FeedKey = -1; HeapIn = 0; SetActorLocationAndRotation(FVector(P, GetActorLocation().Z), FRotator(0, Yaw, 0)); ++Version; ++Line.Version; Orders.Touch(); Forget();
}
void FCityCrane::Restore(int32 i, FCityFind::EState S, const FVector& P, float Yaw, bool bFlat)
{
	FCityFind& F = Finds[i]; if (S == FCityFind::Street) { F.S = S; Stand(i, P, Yaw); Wall(i); return; }
	if (S == FCityFind::Gone && bFlat) { Stand(i, P, Yaw); Flatten(i); return; } F.S = S; F.P = P; F.Yaw = Yaw; Wall(i); for (auto* C : {F.Part, F.Lens}) if (C) C->SetVisibility(false, true);
}
void AWCRigs::Restore(int32 i)
{
	FCityRig& Q = R[i]; Q.V = 0; Q.bDrawn = false; Shells.Reset(); if (Q.Mood == ERigMood::Wreck) { Sink(Q, -1); Q.Root->SetVisibility(false, true); if (Q.Hulk) { Q.Hulk->SetWorldLocationAndRotation(FVector(Q.P, FMath::Max(0.f, Q.Z - 12)), FRotator(0, Q.Yaw, 0)); Q.Hulk->SetVisibility(true); if (Q.HP < 0) Q.Hulk->SetWorldScale3D(FVector(1.05f, 1.1f, .16f)); } if (Q.HP >= 0) Wallop(Q); else City->SetWall(Q.Wall, {FVector2D(-1e6, -1e6), FVector2D(1, 1), 0, 0}); return; }
	Sink(Q, -1); Wallop(Q); Draw(Q);
}

// ---------------------------------------------------------------- everything, in order
bool AWCCityMode::CanSave() const
{
	if (!City || !Rigs || Page == ECityPage::Title || Page == ECityPage::Pick || bLoading || (Page == ECityPage::Settings && From == ECityPage::Title)) return false;
	return City->Crane.Load < 0 && !City->Crane.Finds.ContainsByPredicate([](const FCityFind& F) { return F.S == FCityFind::Falling || F.S == FCityFind::Hooked; });      // not with half a shop in the air
}
void AWCCityMode::Pack(FArchive& Ar)
{
	const bool bIn = Ar.IsLoading(); AWCCity* C = City; auto* Pl = Player(); auto& O = C->Orders; TMap<FName, TArray<uint8>> Boxes; if (bIn) Ar << Boxes; TArray<int32> Mk, Mo, Mr; TArray<int32> Owed; int32 Scrap = 0;
	auto Box = [&](const TCHAR* N, TFunctionRef<void(FKeep&)> Do) { if (bIn) { auto* B = Boxes.Find(N); if (!B) return; FMemoryReader R(*B); FKeep K{R, Mk, Mo, Mr}; Do(K); Mk = K.Kinds; Mo = K.Orders; Mr = K.Rounds; } else { TArray<uint8> B; FMemoryWriter W(B); FKeep K{W}; Do(K); Boxes.Add(N, MoveTemp(B)); } };
	Box(TEXT("Names"), [&](FKeep& K) { K.Names(K.Kinds, int32(ECityThing::Count), [](int32 i) { return FString(kCityThings[i].Name); }); K.Names(K.Orders, int32(ECityOrder::Count), [&](int32 i) { return FString(O.Def(i).Name); }); K.Names(K.Rounds, kRounds, [](int32 i) { return FString(WCA::RoundId(Round(i))); }); });
	int32 Town = AWCField::Town; TArray<uint8> FindK; for (auto& F : C->Crane.Finds) FindK.Add(uint8(F.Kind));
	Box(TEXT("Start"), [&](FKeep& K) { K(Town); K(C->Caliber); K.Row(C->Level, UE_ARRAY_COUNT(C->Level)); K.Row(O.Done, int32(ECityOrder::Count), &K.Orders); K(FindK); if (bIn) for (uint8& k : FindK) K.At(K.Kinds, k); });
	if (bIn)
	{
		// The ship first: every part it has ever been sent, straight from the box, with nobody watching.
		bool Done[int32(ECityOrder::Count)]; for (int32 i = 0; i < int32(ECityOrder::Count); ++i) { Done[i] = O.Done[i]; O.Done[i] = false; }
		for (int32 i = 0; i < int32(ECityOrder::Count); ++i)
		{
			const ECityOrder k = ECityOrder(i); if (!Done[i]) continue; O.Done[i] = true; if (k == ECityOrder::ShipB || k == ECityOrder::WideB) C->Splice(); else C->Reward(k); if (k == ECityOrder::View) C->Tower.Advance(200); if (k == ECityOrder::Upstairs) C->Attic.Finish();
		}
		for (auto& T : C->Things) AWCCity::DropParts(T); C->Things.Reset(); for (auto& T : C->Upper) AWCCity::DropParts(T); C->Upper.Reset(); C->Manned = -1; Mobs->Clear();
	}
	// Before there was a map, the second street was drawn over the first. A ship saved in it starts at the checkpoint, with everything that was on board.
	int32 Sheet = 0; Box(TEXT("Map"), [&](FKeep& K) { Sheet = 1; K(Sheet); K(Pumps); K(Woken); K(bEntered); }); const bool bOldTown = bIn && !Sheet && Town; if (bIn) { AWCField::Town = Town ? 1 : 0; if (bOldTown) bEntered = true; if (bEntered) Rigs->Arrive(false); }
	if (!bOldTown) Box(TEXT("Ground"), [&](FKeep& K) { Field->Keep(K.A); int32 n = C->Holes.Num(); K(n); for (int32 i = 0; i < n; ++i) { FVector h = bIn ? FVector::ZeroVector : C->Holes[i]; K(h); if (bIn) C->Hole(h); } });
	Box(TEXT("Stock"), [&](FKeep& K)
	{
		for (auto* L : {&C->Tray, &C->Bins, &C->Seen}) K.Row(L->GetData(), kRounds, &K.Rounds); K.Row(C->Known, kRounds, &K.Rounds); K.Row(C->Keep, kRounds, &K.Rounds); K.Row(C->SpareGun, kRounds, &K.Rounds); K.Row(C->Spare, int32(ECityThing::Count), &K.Kinds); K.Row(C->Triggers, int32(ECityTrigger::Count)); K.Row(C->Oddities, int32(ECityOddity::Count));
		double Cash = C->Money + (C->Skiff == ECitySkiff::Loading ? C->SkiffPay : 0), Sold = C->Sold + (C->Skiff == ECitySkiff::Loading ? C->SkiffN : 0); K(Cash); K(Sold); C->Money = bIn ? Cash : C->Money; C->Sold = bIn ? Sold : C->Sold;      // what is in the courier's bins has been paid for
		K(C->Xp); K(C->Kills); K(C->Sorted); K(C->Overboard); K(C->Pressed); K(C->Reserve); K(C->Fuel); K(C->FuelMax); if (bIn && C->FuelMax < 2 * AWCCity::FuelLeg) { C->FuelMax *= 5; C->Fuel *= 5; } /* tanks were smaller when the world was */ if (bIn) C->FuelMax = FMath::Max(C->FuelMax, AWCCity::TankAt(C->Level[5])); K(C->HouseHP); K(C->Heat); K(C->Found); K(C->ShotsFired); K(C->bStanding); K(C->bHandSort); K(C->bShoesUp); K(C->Marks); K(C->NextMark); K(C->bCrossed); K(C->Attic.Rent); K(C->Attic.Lifted); K(C->Train.Trips); K(C->Train.Fetched); K(C->Train.Winched);
		int32 n = C->Bearings.Num(); K(n); if (bIn) C->Bearings.SetNum(n); for (auto& B : C->Bearings) { K(B.From); K(B.Yaw); } n = C->Rack.Num(); K(n); if (bIn) C->Rack.SetNum(n); for (auto& B : C->Rack) { K.Round(B.R); K(B.Barrel); K.Enum(B.Trigger); K.Enum(B.Oddity); }
	});
	Box(TEXT("Orders"), [&](FKeep& K)
	{
		int32 n = int32(ECityOrder::Count); K(n); for (int32 i = 0; i < n; ++i) for (int32 w = 0; w < 3; ++w) { double v = bIn ? 0 : O.Load[i][w]; K(v); if (bIn && K.Orders.IsValidIndex(i) && K.Orders[i] >= 0) O.Load[K.Orders[i]][w] = v; } uint8 At = uint8(O.At), Sent = O.Busy() ? uint8(O.Sent) : 255; K(At); K.At(K.Orders, At); K(Sent); K.At(K.Orders, Sent); K(O.Parts); K(O.Shipped); K(O.bSeen); if (!bIn) return;
		// Something in the post is still in the post, and nearly here.
		O.At = At == 255 ? 0 : At; O.Flight = FCityOrders::Idle; if (Sent != 255) { O.Sent = ECityOrder(Sent); O.Flight = FCityOrders::Away; O.Eta = 6; } for (int32 k = 0; k < n && !O.Open(O.At); ++k) O.At = (O.At + 1) % int32(ECityOrder::Count);
	});
	// One frame and what is bolted to it. A part this version has never heard of becomes the plainest of its kind.
	auto Made = [](FKeep& K, FCityMake& M) { K(M.Id); K.Row(M.K, FCityMake::Socks); K.Row(M.Tune, FCityMake::Tunes); K(M.Heat); K(M.Sunk); K(M.bHot); K(M.Hits); if (K.In()) { for (int32 s = 0; s < FCityMake::Socks; ++s) if (M.K[s] >= FCityMake::Kinds(s)) M.K[s] = 0; for (int8& t : M.Tune) t = int8(FMath::Clamp<int32>(t, -FCityMake::Notch, FCityMake::Notch)); } };
	auto Things = [&](FKeep& K, TArray<FCityThing>& L, bool bUp)
	{
		int32 n = L.Num(); K(n); for (int32 i = 0; i < n; ++i)
		{
			// The size goes first, so that a thing can learn new habits without breaking old saves.
			TArray<uint8> B; if (bIn) K(B); FMemoryReader R(B); FMemoryWriter W(B); FKeep Q{bIn ? static_cast<FArchive&>(R) : static_cast<FArchive&>(W), K.Kinds, K.Orders, K.Rounds}; FCityThing New; FCityThing& T = bIn ? New : L[i];
			Q.Kind(T.Kind); Q(T.P); Q(T.Yaw); Q.Round(T.R); Q(T.N); Q(T.HP); Q.Enum(T.Trigger); Q.Enum(T.Oddity); Q(T.Barrel); Q(T.Mag); Q(T.Kills); Q(T.Shot); Q(T.Find); Q(T.Spot); Q(T.bSell); Q(T.bOpen); Q(T.Ore); Q(T.Out); Q(T.Rest); Q.Round(T.OutR); Q(T.Work); Q(T.Seed); Q(T.Aim); Q(T.Pitch); Q(T.Pref); Q(T.bOnly); Q(T.Fine); Q(T.Owed); Q(T.V); Q(T.Die); Q(T.Cold); Made(Q, T.Make); if (!bIn) { K(B); continue; }
			if (T.Kind == ECityThing::Count || ((T.Is(ECityThing::Gun) || CityBig(T.Kind)) && T.R == Round::Count)) continue; const int32 j = bUp ? C->PutUp(T.R, T.Spot) : C->Put(T.Kind, T.P, T.Yaw, T.R); FCityThing& X = L[j]; if (X.Is(ECityThing::Gun) && (T.Barrel || T.Make.On())) C->Dress(X, {T.R, T.Barrel, T.Trigger, T.Oddity, T.Make});
			X.R = T.R; X.N = T.N; X.HP = T.HP; X.Trigger = T.Trigger; X.Oddity = T.Oddity; X.Barrel = T.Barrel; X.Mag = T.Mag; X.Kills = T.Kills; X.Shot = T.Shot; X.Find = T.Find; X.bSell = T.bSell; X.bOpen = T.bOpen; X.Ore = T.Ore; X.Out = T.Out; X.Rest = T.Rest; X.OutR = T.OutR; X.Work = T.Work; X.Seed = T.Seed; X.Aim = T.Aim; X.Pitch = T.Pitch; X.Pref = T.Pref; X.bOnly = T.bOnly; X.Fine = T.Fine; X.Owed = T.Owed; X.V = T.V; X.Die = T.Die; X.Cold = T.Cold; X.Make = T.Make;
		}
	};
	Box(TEXT("Deck"), [&](FKeep& K) { Things(K, C->Things, false); }); Box(TEXT("Upstairs"), [&](FKeep& K) { Things(K, C->Upper, true); });
	Box(TEXT("Belts"), [&](FKeep& K)
	{
		auto& L = C->Line; int32 X = FCityLine::NX, Y = FCityLine::NY; K(X); K(Y); if (X != FCityLine::NX || Y != FCityLine::NY) return; K(L.EdgeKind); K(L.bOwn); K(L.bTwin); K.Row(L.LaneOf, kRounds, &K.Rounds); K(L.Moved);
		for (auto& Q : L.C) { if (bIn) Q = FLineCell(); K.Enum(Q.K); if (Q.K == FLineCell::None) continue; K(Q.In); K(Q.Out); K(Q.bPicker); if (Q.bPicker) { K.Round(Q.Pick); K(Q.Side); K(Q.Picked); } for (int32 k = 0; k < 2; ++k) { auto& Lots = Q.Lane(k); int32 n = Lots.Num(); K(n); if (bIn) Lots.SetNum(n); for (auto& l : Lots) { K(l.S); K.Round(l.R); K(l.N); K(l.Seed); } if (bIn) Lots.RemoveAll([](const FLineLot& l) { return l.R == Round::Count; }); } }
	});
	Box(TEXT("Salvage"), [&](FKeep& K)
	{
		auto& S = C->Salv; K(S.Steel); K(S.Drives); K(S.Made); K(S.Shot); for (int32 v = 1; v < FCitySalvage::Marks; ++v) { double Row[kRounds]; for (int32 r = 0; r < kRounds; ++r) Row[r] = S.Fine[r][v]; K.Row(Row, kRounds, &K.Rounds); for (int32 r = 0; r < kRounds; ++r) S.Fine[r][v] = Row[r]; }
		for (auto& Q : C->Line.C) for (int32 k = 0; k < 2; ++k) for (auto& l : Q.Lane(k)) K(l.V);      // what is flagged on the belts, in the order the belts were written
		{ auto& Q = C->Crane; K(Q.bGrab); K(Q.bGiven); K(Q.Bites); K(Q.Scooped); K.Row(Q.Held.GetData(), kRounds, &K.Rounds); K.Row(Q.Bunk.GetData(), kRounds, &K.Rounds); }
	});
	Box(TEXT("Forge"), [&](FKeep& K) { K(C->Frames); for (auto& Row : C->Loose) K.Row(Row, 6); int32 n = C->Rack.Num(); K(n); for (int32 i = 0; i < n; ++i) { FCityMake M; if (!bIn) M = C->Rack[i].Make; Made(K, M); if (bIn && C->Rack.IsValidIndex(i)) C->Rack[i].Make = M; } });
	Box(TEXT("Country"), [&](FKeep& K) { Scene->Keep(K.A); });
	Box(TEXT("Drone"), [&](FKeep& K) { auto& Q = C->Drone; bool b = Q.S != FCityDrone::None; uint8 h = uint8(Q.Head); K(b); K(h); K(Q.Rounds); K.Round(Q.Kind); K(Q.Charge); if (bIn) { Q.S = b ? FCityDrone::Packed : FCityDrone::None; Q.Head = EDroneHead(FMath::Min<uint8>(h, 2)); } });
	if (Pl) Box(TEXT("Truck"), [&](FKeep& K) { auto& Q = Pl->Truck; for (uint8* b : {&Q.Frame, &Q.Cab, &Q.Motor, &Q.Bed, &Q.Wheel, &Q.Blade}) K(*b); K.Row(Q.Load.GetData(), kRounds, &K.Rounds); if (bIn) { Q.Frame = FMath::Min<uint8>(Q.Frame, 2); Q.Cab = FMath::Min<uint8>(Q.Cab, 2); Q.Motor = FMath::Min<uint8>(Q.Motor, 2); Q.Bed = FMath::Min<uint8>(Q.Bed, 3); Q.Wheel = FMath::Min<uint8>(Q.Wheel, 4); Q.Blade = FMath::Min<uint8>(Q.Blade, 1); } });
	if (Pl) Box(TEXT("Yard"), [&](FKeep& K) { auto& Q = Pl->Truck; K.Row(Q.Own, FCityTruck::Shelves); K(Q.OwnX); K(Q.Fit); K(Q.HP); K(Q.GunMag); double S = Q.Steel, D = Q.Drives; TArray<int32> L = Q.Finds; K(S); K(D); K(L); if (bIn) { Q.Steel = S; Q.Drives = D; Q.Finds = L; Q.HP = FMath::Max(Q.HP, 35.f); Q.Fit &= Q.OwnX; } });
	if (Pl) Box(TEXT("Wear"), [&](FKeep& K) { auto& Q = Pl->Wear; K.Row(Q.On, FCityKit::Slots); K.Row(Q.Own, FCityKit::Slots); K(Q.Steel); K(Q.Drives); K(Q.Finds); K(Q.Dry); K(Q.Searches); if (bIn) for (int32 s = 0; s < FCityKit::Slots; ++s) if (!Q.Has(s, Q.On[s])) Q.On[s] = 0; });
	Box(TEXT("Searched"), [&](FKeep& K) { int32 Of = CityLand::Seed(), n = Stashes.Num(); K(Of); K(Searched); if (bIn && Of != CityLand::Seed()) Searched.Reset(); K(n); for (int32 i = 0; i < n; ++i) { FCityStash Q; if (!bIn) Q = Stashes[i]; K(Q.P); K(Q.Steel); K(Q.Drives); K(Q.Finds); if (bIn) Drop(Q.P, Q.Steel, Q.Drives, Q.Finds); } });
	Box(TEXT("Middle"), [&](FKeep& K) { K(C->Deepest); });
	Box(TEXT("Towns"), [&](FKeep& K) { uint32 Rr = C->Rares; if (!bIn && Stores.Num() != CityPlaces::Stores().Num()) Stores.SetNumZeroed(CityPlaces::Stores().Num()); K(Rr); K(Stores); K(Slept); if (bIn) { C->Rares = Rr; Shelves(); } });
	Box(TEXT("Posts"), [&](FKeep& K) { Posts.Keep(K.A); });
	Box(TEXT("Survey"), [&](FKeep& K) { Map.Keep(K.A); });
	Box(TEXT("Paint"), [&](FKeep& K) { auto& Q = C->Paint; for (int32 k = 0; k < FCityPaint::Coats; ++k) { for (float& v : Q.C[k]) K(v); K(Q.bOwn[k]); } K(Q.Finish); if (bIn) C->Repaint(); });
	Box(TEXT("Finds"), [&](FKeep& K)
	{
		int32 n = C->Crane.Finds.Num(); K(n); TArray<int32> New; for (int32 i = 0; i < n; ++i)
		{
			if (bOldTown) { FCityFind F; bool bFlat = false; K.Kind(F.Kind); K.Enum(F.S); K(F.P); K(F.Yaw); K(bFlat); const int32 j = F.S == FCityFind::Aboard ? C->Crane.Finds.IndexOfByPredicate([&](const FCityFind& f) { return f.Kind == F.Kind && f.S == FCityFind::Street; }) : -1; New.Add(j); if (j >= 0) C->Crane.Restore(j, F.S, F.P, F.Yaw, false); continue; }
			const bool b = C->Crane.Finds.IsValidIndex(i); FCityFind F; if (b) F = C->Crane.Finds[i]; bool bFlat = b && !bIn && F.S == FCityFind::Gone && F.Part && F.Part->IsVisible(); K.Kind(F.Kind); K.Enum(F.S); K(F.P); K(F.Yaw); K(bFlat); if (bIn && b && F.Kind == C->Crane.Finds[i].Kind) C->Crane.Restore(i, F.S, F.P, F.Yaw, bFlat);
		}
		if (bOldTown) { for (auto& T : C->Things) if (T.Find >= 0) T.Find = New.IsValidIndex(T.Find) ? New[T.Find] : -1; return; } const int32 First = 10;
		n = Land->Loot.Num(); K(n); for (int32 i = 0; i < n; ++i) { FCityLoot Q; if (!bIn) { Q.P = Land->Loot[i].P; Q.Kind = Land->Loot[i].Kind; Q.bGone = Land->Loot[i].bGone; } K(Q.P); K(Q.Kind); K(Q.bGone); if (!bIn) continue; const bool bNew = !Land->Loot.IsValidIndex(i) || (!Sheet && i >= First); if (bNew) Land->Litter(Field, float(Q.P.X), float(Q.P.Y), Q.Kind); auto& X = bNew ? Land->Loot.Last() : Land->Loot[i]; if (X.Kind != Q.Kind) continue; X.bGone = Q.bGone; for (auto& c : X.Parts) if (c) { if (!X.P.Equals(Q.P, 1)) c->SetWorldLocation(Q.P - FVector(0, 0, 9)); c->SetVisibility(!Q.bGone, true); } X.P = Q.P; }
	});
	Box(TEXT("Road"), [&](FKeep& K)
	{
		FVector2D P = C->Frame().P; float Yaw = C->Frame().Yaw; K(P); K(Yaw); K(C->Drive.Gone); if (bOldTown) { P = FVector2D(CityLand::Bx - 2900, 0); Yaw = 0; } if (bIn) { C->Settle(P, Yaw); Field->Rest(FVector(P, 0)); } TArray<FCityStake> S; if (!bIn) for (int32 i = C->Drive.Leg; i < C->Route.Num(); ++i) S.Add(C->Route[i]); int32 n = S.Num(); K(n); if (bIn) S.SetNum(n); for (auto& s : S) { K(s.P); K(s.Yaw); K(s.bAuto); } if (bIn && !bOldTown) C->Route = S;
		K(Played); K(Kills); K(Mobs->Crushed); K(bWon); K(PumpT); if (bIn && !Sheet && bWon) Pumps |= 1 << AWCField::Town; K(Warned); K(Cries); K(CryIn); K(SightIn); K(DeepIn); K(bCried);
	});
	if (!bOldTown) Box(TEXT("Neighbours"), [&](FKeep& K)
	{
		bool b = Rigs->R[0].Here(); K(b); if (!b || (bIn && !Rigs->R[0].Here())) return; K(Rigs->bPaper); K(Rigs->bMet); K(Rigs->Offer); K(Rigs->Deals); K.Row(Rigs->Left, AWCRigs::Offers); K.Row(Rigs->Paid, AWCRigs::Offers); for (int32 i = 0; i < 2; ++i) { auto& Q = Rigs->R[i]; K.Enum(Q.Mood); K(Q.P); K(Q.Goal); K(Q.Home); K(Q.Yaw); K(Q.HP); K(Q.T); K(Q.GoalIn); if (bIn) Rigs->Restore(i); }
	});
	if (bIn) { Mobs->Setup(C, Field); Mobs->Forget(); }
	if (!bOldTown) Box(TEXT("Asleep"), [&](FKeep& K) { TArray<FVector2D> S; if (!bIn) Mobs->Sleepers(S); K(S); if (bIn) for (auto& P : S) Mobs->Spawn(P, false, true); });
	if (bIn && Pl) Pl->Start();
	Box(TEXT("You"), [&](FKeep& K)
	{
		if (!Pl) return; if (!bIn) { C->Train.Owed(Owed, Scrap); Owed.Append(Pl->Cargo); if (C->Drone.Carry >= 0) Owed.Add(C->Drone.Carry); } K(Owed); K(Scrap); bool bAboard = Pl->Where == ECityWhere::Aboard && Pl->Rung < 0 && !Pl->bAir; FVector L = Pl->L; float Yaw = Pl->Yaw() - C->Frame().Yaw, Pitch = Pl->GetController() ? float(FRotator::NormalizeAxis(Pl->GetController()->GetControlRotation().Pitch)) : 0; int32 Mag = Pl->Mag, Pocket = Pl->Pocket, BoxN = Pl->BoxN; Round Bx = Pl->Box; K(bAboard); K(L); K(Yaw); K(Pitch); K(Mag); K(Pocket); K.Round(Bx); K(BoxN); K(Pl->BoxV); if (!bIn) return;
		if (bAboard) { Pl->L = L; Pl->Look(C->Frame().Yaw + Yaw, Pitch); } else Pl->Look(C->Frame().Yaw + 160, -4); Pl->Mag = Mag; Pl->Pocket = Pocket; Pl->Box = Bx; Pl->BoxN = Bx == Round::Count ? 0 : BoxN; Pl->Arrive();
	});
	if (bIn) { O.Parts += Scrap; if (Owed.Num()) Bring(Owed); for (auto& Q : Owed) Q = 0; } else Ar << Boxes;
}

// ---------------------------------------------------------------- when
FString AWCCityMode::SaveLabel() const
{
	const double M = Played / 60; const FVector2D P = City->Frame().P; double Far = 0; const FLandPlace* Q = CityLand::Near(P, &Far); const FString Where = Q && Far < Q->R * 1.1 ? Q->Name : FString(TEXT("Open country")); return FString::Printf(TEXT("%s     %02d:%02d     %s sorted"), *Where, int32(M / 60), int32(M) % 60, *FText::AsNumber(int64(City->Sorted)).ToString());
}
bool AWCCityMode::Save(bool bWait)
{
	static const bool bTest = FString(FCommandLine::Get()).Contains(TEXT("wcquit=")) && !FParse::Param(FCommandLine::Get(), TEXT("wcsave")); if (bTest || !CanSave() || Played < 20) return false; if (Writing.IsValid() && !Writing.IsReady()) { if (!bWait) return false; } Written();
	TArray<uint8> D; FMemoryWriter W(D); Pack(W); SavedAt = Played; SaveIn = 60; const FString File = Path(), L = SaveLabel();
	// A new city does not write over the last one. It goes in the drawer.
	if (bFresh) { bFresh = false; auto& F = IFileManager::Get(); if (F.FileExists(*File)) F.Move(*(File.LeftChop(5) + TEXT("_before.city")), *File, true, true); }
	Writing = Async(EAsyncExecution::ThreadPool, [File, L, D = MoveTemp(D)] { return Write(File, L, D); }); return bWait ? Written() : true;
}
void AWCCityMode::EndSave() { Written(); }
bool AWCCityMode::HasSave(FString* Label)
{
	Written(); FHead H; const bool b = Read(Path(), H, false) || Read(Path() + TEXT(".bak"), H, false); if (b && Label) *Label = H.Label; return b;
}
bool AWCCityMode::Continue()
{
	Written(); FHead H; if (!Read(Path(), H, true) && !Read(Path() + TEXT(".bak"), H, true)) return false; const float Vol = AWCFx::MasterVolume; AWCFx::MasterVolume = 0; bLoading = true; { FMemoryReader R(H.Data); Pack(R); } bLoading = bFresh = false; AWCFx::MasterVolume = Vol; SavedAt = Played; SaveIn = 60;
	static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("wcsave")); if (bTest) LastDiff = SaveDiff(); ToastAge = BannerAge = 99; Announce(TEXT("WHERE WERE WE"), TEXT("Everything is where you left it. The visitors were asked to wait outside.")); Resume(); Fx->PlayUI(TEXT("Purchase_Clunk"), .4f); return true;
}
// The same city, packed twice: once before, once after a trip through the file. Anything that differs was not kept.
FString AWCCityMode::SaveDiff()
{
	FHead H; if (!Read(Path(), H, true)) return TEXT("no file"); TMap<FName, TArray<uint8>> A, B; { FMemoryReader R(H.Data); R << A; } TArray<uint8> D; { FMemoryWriter W(D); Pack(W); } { FMemoryReader R(D); R << B; } FString Out;
	for (auto& K : A) { const auto* Q = B.Find(K.Key); if (!Q) { Out += K.Key.ToString() + TEXT(" missing; "); continue; } if (*Q == K.Value) continue; int32 i = 0, n = 0; while (i < Q->Num() && i < K.Value.Num() && (*Q)[i] == K.Value[i]) ++i; for (int32 k = i; k < Q->Num() && k < K.Value.Num(); ++k) n += (*Q)[k] != K.Value[k]; Out += FString::Printf(TEXT("%s differs from byte %d of %d (now %d), %d bytes; "), *K.Key.ToString(), i, K.Value.Num(), Q->Num(), n); }
	return Out;
}

// Opens a copy of somebody's older save, then plays on for a while: is everything still there, standing up, and working?
void AWCCityMode::Elder(float Real)
{
	static float At = 0; const float W = At; At += Real; auto* P = Player(); if (!P) return; auto On = [&](float a) { return W < a && At >= a; }; static double Sorted = 0; static int32 Things = 0; static FVector2D From0;
	auto Is = [&](const TCHAR* N, bool bOk, const FString& More = FString()) { const FVector2D S = City->Frame().P; CityNote(FString::Printf(TEXT("OLD %s %s | things %d belts %d money %.0f sorted %.0f shipped %d fuel %.0f of %.0f town %d ship %.0f %.0f feet %.0f drone %d %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), N, City->Things.Num(), City->Line.Belts(), City->Money, City->Sorted, City->Orders.Shipped, City->Fuel, City->FuelMax, AWCField::Town, S.X, S.Y, P->L.Z, int32(City->Drone.S), *More)); };
	if (On(3)) { FString Old; FParse::Value(FCommandLine::Get(), TEXT("wcold="), Old); const bool bCopy = IFileManager::Get().Copy(*Path(), *Old, true) == COPY_OK; Is(TEXT("opens"), bCopy && Continue(), Old); Sorted = City->Sorted; Things = City->Things.Num(); From0 = City->Frame().P; }
	if (On(6)) { Is(TEXT("everything is aboard"), City->Things.Num() == Things && Things > 5 && City->Line.Belts() > 0 && City->FuelMax >= AWCCity::TankAt(City->Level[5])); Is(TEXT("standing on the deck"), P->Where == ECityWhere::Aboard && P->L.Z > 50); Snap(TEXT("old_1")); }
	if (On(8)) P->Look(City->Frame().Yaw, -12); if (On(9)) Snap(TEXT("old_2")); if (On(10) && City->Orders.Shipped < 2) City->Orders.Shipped = 2;
	if (On(16)) Is(TEXT("the drone has come"), City->Drone.S != FCityDrone::None); if (On(17)) { City->bGo = true; }
	if (On(45)) { Is(TEXT("still working"), City->HouseHP > 0 && City->Things.Num() >= Things - 2 && City->Sorted >= Sorted, FString::Printf(TEXT("sorted %+.0f, moved %.0f cm"), City->Sorted - Sorted, (City->Frame().P - From0).Size())); Snap(TEXT("old_3")); CityNote(TEXT("OLD done")); }
}
