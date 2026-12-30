// Salvage: two things worth picking up besides ammunition, and three things the hand press does to a round with them.
// Everything here is a number with a name, so a second pair of hands can be told about it later.
#pragma once
#include "CoreMinimal.h"
#include "Rules/WCRules.h"

struct FCityTreat { const TCHAR* Name; const TCHAR* Does; };
struct FCitySalvage
{
	enum { Plain, Queue, Punch, Signal, Marks };                  // what has been done to a round
	enum { Angle = 1, Spool = 2 };                                // what a piece of junk turned out to be
	double Steel = 0, Drives = 0, Fine[wc::kRounds][Marks] = {}, Made = 0, Shot = 0;

	static const FCityTreat& Of(wc::Round R, int32 V); static const TCHAR* Mark(int32 V); static FLinearColor Tint(int32 V);
	static bool Heavy(wc::Round R) { return R == wc::Round::R50 || R == wc::Round::R40mm; }
	static int32 Lot(wc::Round R) { return Heavy(R) ? 20 : 40; } static int32 Yield(wc::Round R, bool bDie) { return Heavy(R) ? (bDie ? 18 : 16) : (bDie ? 36 : 32); }
	static double NeedS(int32 V) { return V == Queue ? 4 : V == Punch ? 6 : 2; } static double NeedD(int32 V) { return V == Signal ? 1 : 0; }
	static double Plenty(wc::Round R) { return Heavy(R) ? 120 : 400; }      // where a stamped die stops by itself
	static constexpr double PieceS = 2, PieceD = 1, CrateS = 8, CrateD = 2, PanelS = 5, Piece = .6, Angles = .85;      // of the junk lots, how many are something, and how many of those are steel
};
