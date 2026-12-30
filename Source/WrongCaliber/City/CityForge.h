// A gun somebody put together: one frame with a number on it, and what is bolted to it. Plain data with a number,
// so that two people looking at the same frame are looking at the same thing.
#pragma once
#include "CoreMinimal.h"

struct FCityPartDef { const TCHAR* Name; const TCHAR* Does; float S, D; };
struct FCityMake
{
	enum ESock { Cell, Mount, Trip, Sight, Feed, Cool, Length, End, Socks }; static constexpr int32 Tunes = 3, Rows = Socks + Tunes, Notch = 2;
	int32 Id = 0; uint8 K[Socks] = {}; int8 Tune[Tunes] = {}; float Heat = 0, Sunk = 0; bool bHot = false; int32 Hits = 0;      // Hits: what this frame has put down, wherever it stood
	bool On() const { return Id > 0; } bool Same(const FCityMake& O) const { return FMemory::Memcmp(K, O.K, sizeof(K)) == 0 && FMemory::Memcmp(Tune, O.Tune, sizeof(Tune)) == 0; }
	static int32 Kinds(int32 Sock) { return Sock == Cell ? 6 : 3; } static const FCityPartDef& Part(int32 Sock, int32 k); static const TCHAR* RowName(int32 Row); static const TCHAR* TuneName(int32 t, int32 v);
	FString Name() const; bool MarkII() const { return (K[Cell] & 1) != 0; } int32 Branch() const { return K[Cell] / 2; } int32 Ports() const { return K[Cell] == 4 ? 2 : K[Cell] == 5 ? 5 : 1; }
	int32 Notches() const { return FMath::Min(6, 1 + Hits / 100); } int32 Turned() const { int32 n = 0; for (int8 t : Tune) n += FMath::Abs(t); return n; }
	float Proof() const { return 1 + .04f * FMath::Sqrt(Hits / 50.f); }      // it never stops learning, only slows down
	float Tube() const { static const float L[] = {48, 48, 40, 40, 36, 38}; return L[K[Cell]] + (Ports() > 1 ? 0 : 8.f * (int32(K[Length]) - 1)); }
};
// What all of that comes to. Range and rate are against an ordinary turret of the same caliber.
struct FCityWork
{
	float Range = 1, Rate = 1, Hit = 1, Turn = 260, Settle = .05f, Heat = 1.5f, Cool = 9, Sink = 0, Swap = 0, Noise = 1, First = 1, Wind = 0, Held = 1; int32 Mag = 200, Pierce = 0, Burst = 1; bool bLive = false, bGov = false, bNear = false, bTags = false, bSweep = false;
	FCityWork() {} explicit FCityWork(const FCityMake& M); double Keeps(double PerSec) const;      // shots a second it can keep up for an hour
};
