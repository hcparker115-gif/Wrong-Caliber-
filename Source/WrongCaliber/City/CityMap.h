// The survey sheet: what is known about the country, where everybody is on it, and the pin.
#pragma once
#include "CoreMinimal.h"
#include "Async/Future.h"
#include "Styling/SlateBrush.h"
#include "City/CityLand.h"
class UTexture2D;

struct FCityMap
{
	static constexpr int32 N = 2048;                                     // the paper, dots across. Eight metres to a dot
	FVector2D At = FVector2D::ZeroVector, Pin = FVector2D::ZeroVector; double Zoom = 1100; bool bPin = false; float Fold = 0;      // middle of the view, cm of country per unit of screen
	TBitArray<> Known; bool bAll = false; UTexture2D* Paper = nullptr; mutable FSlateBrush Brush; TFuture<TArray<FColor>> Job; bool bAsked = false; double PaperMs = 0;
	void Begin(); bool Ready();                                          // Begin: draw the paper on another thread. Ready: true once it is on the card
	int32 See(const FVector2D& P, double Far);                           // learns every place within Far. The last new one, or -1
	bool Knows(int32 i) const; void Move(const FVector2D& By); void Scale(float Steps); int32 Under(double Far) const;      // the place nearest the middle of the view
	void Keep(FArchive& A); static const TCHAR* Kind(EPlace K); static const TCHAR* RingName(int32 r); static const TCHAR* RingNote(int32 r);
};
