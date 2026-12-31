// The towns somebody drew by hand: where every piece of them stands, what of it is solid, and what is locked.
// Read from Data/cities.txt (Tools/cities.py). Where each one goes is worked out from the seed. Shape is safe on any thread once Make has run, the rest belongs to the game.
#pragma once
#include "CoreMinimal.h"
#include "City/CityLand.h"

namespace CityPlaces
{
	struct FPiece { FString Mesh; FVector P; float Yaw = 0; int32 Plot = 0; bool bOff = false, bKnown = false; };       // bOff: not there at the moment. bKnown: its maker measured what is solid
	struct FRect { FVector2D C, H; float V = 0; };        // V: how deep, how high or how many
	struct FPlot { EPlace Kind = EPlace::RailYard; int32 Place = -1; FVector2D P, H; float Yaw = 0, Gate = 0, Road = 0; TArray<FRect> Clear, Heap, Sleep; struct FSoul { TCHAR Who; FVector2D P; float Yaw; FString Does; }; TArray<FSoul> Souls; bool bPut = false; FVector2D In(const FVector2D& W) const; FVector2D Out(const FVector2D& L) const; };
	struct FStore { int32 Plot = 0, Find = 0, Shut = -1, Open = -1, Crate = -1; FVector2D P; float Yaw = 0; FVector Door(double Off = 330) const; FVector Inside() const; };
	constexpr int32 Rares = 15; int32 Second(int32 Store);                            // what only these places have. A find numbered 128 and up. Second: three of the crates have one of the one-off guns under the other thing, 12 to 14, or -1

	void Make(); const TArray<FPlot>& Plots(); TArray<FPiece>& Pieces(); const TArray<FStore>& Stores(); const FPlot* At(const FVector2D& P, double Grow = 0);
	bool Taken(const FVector2D& P, double Grow);          // somewhere nobody else may build: the town itself, and the way in
	float Shape(double X, double Y, float Was);           // ammunition, cm: swept lanes, bare floors, hills
	void Solid(int32 Piece, const FBox& B);               // for pieces nobody measured. After this, everything below knows about it
	struct FNear { FVector2D C, H; float Yaw, Low, High; };
	// Step: how high something can be and still be stepped onto. Head: how tall you are. R: how wide.
	float Floor(const FVector& P, float Step, float R = 0);       // the highest thing under those feet, or a very low number
	bool Stops(const FVector& P, float Step, float Head, float R); bool Lid(const FVector& P, float From, float To, float R);
	void Walls(const FVector& P, double Reach, float Step, float Head, TArray<FNear>& Outs);
	float Ray(const FVector& From, const FVector& Dir, float Range);       // how far until something solid, or Range
	float Raise(const FVector2D& P, float Ground, bool& bShut);            // for a crowd, which only knows one floor per square
}
