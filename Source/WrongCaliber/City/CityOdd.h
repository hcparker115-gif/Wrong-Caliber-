// Eighteen guns with a job each. Every one is a thing of its own on deck; what they share is here. CityOdd.cpp
#pragma once
#include "CoreMinimal.h"
#include "Rules/WCRules.h"

// What one of them remembers from frame to frame. None of it is worth saving.
struct FCityOdd { int32 Mode = 0, Tgt2 = -1, Leg = 0; float T = 0, A = 0, B = 0, Aim2 = 0, Pitch2 = 0, Cool2 = 0, Tick = 0; FVector At = FVector::ZeroVector; FVector2D Dir = FVector2D(1, 0); TArray<int32> Who; TArray<FVector> Was; bool bAsk = false; };
struct FCityOddPart { const TCHAR* Name; int8 On; FVector At; };      // On: which earlier part it hangs from, -1 the deck
struct FCityOddDef { const TCHAR* Mesh; wc::Round R; int32 Cap; float Range, Trav; double Cost; int32 Xp; bool bPlot; const TCHAR* Note; };
constexpr int32 kOdds = 18; extern const FCityOddDef kCityOdds[kOdds];
// Something in the air, or rolling. Kind: 0 a forty, 1 a forty that bounces once, 2 a bale
struct FCityShell { FVector A, B; float T = 0, Dur = 1, Arc = 500, Dmg = 0, R = 330; int32 Kind = 0; FVector2D From; class UStaticMeshComponent* Part = nullptr; int32 Leg = 0; float Tick = 0; };
