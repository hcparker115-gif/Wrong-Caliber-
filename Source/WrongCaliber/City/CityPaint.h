// The colors the owner has picked for the ship. Three coats, each as hue, strength and light, all 0 to 1. A coat nobody has touched stays as issued.
#pragma once
#include "CoreMinimal.h"

struct FCityPaint
{
	enum ECoat { Body, Trim, Panel, Coats }; static constexpr int32 Rows = 2 + Coats * 3, Finishes = 4;      // livery, three coats of three, finish
	float C[Coats][3]; bool bOwn[Coats] = {}; uint8 Finish = 1;
	FCityPaint(); bool Same(const FCityPaint& O) const; FColor Color(int32 Coat) const; void Set(int32 Coat, FColor K);
	static int32 Liveries(); static const TCHAR* LiveryName(int32 i); static const TCHAR* LiveryNote(int32 i); static FCityPaint Livery(int32 i); int32 Which() const;      // -1: nobody else has this one
	static const TCHAR* CoatName(int32 c); static const TCHAR* FinishName(int32 f); static FColor Mix(float H, float S, float V);
};
