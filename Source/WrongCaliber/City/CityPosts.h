// The outposts: a fence, a stove and somebody who can count. They trade, and they sort what you leave there and send it on while you are somewhere else.
#pragma once
#include "CoreMinimal.h"
#include "UObject/StrongObjectPtr.h"
#include "City/CityField.h"
class AWCCityMode; class USceneComponent; class USkeletalMeshComponent; class USkeletalMesh; class UStaticMeshComponent;

struct FCityPosts
{
	struct FPost
	{
		int32 Plot = -1, Place = -1; FCityLot Pile{InPlace, 0.}, Done{InPlace, 0.}, Sent{InPlace, 0.}; int32 Hands = 1, Turn = 0, Bought = 0, Trips = 0; float Eta = -1, NewIn = 900; bool bMet = false, bRest = false;
		FVector2D Stall, Table, Stove; float StallYaw = 0; FVector Nest = FVector::ZeroVector; USceneComponent *Vanes = nullptr, *Turret = nullptr, *Gun = nullptr; int32 Prey = -1; float Cool = 0, Aim = 0; int32 Shots = 0;
	};
	enum EDeal : uint8 { Fuel, Part, Gear, Steel, Sell, Ask }; struct FDeal { EDeal Kind = Fuel; int32 K = 0; double Price = 0; FString Text; };
	static constexpr int32 MaxHands = 4; static constexpr double PerHand = 1.6, Fee = .2, Crate = 500;
	TArray<FPost> P; int32 Near = -1, Offer = 0; bool bSoup = false;       // Near: the one you are standing in
	void Begin(AWCCityMode* InGM); void Advance(float Dt); bool Use(float Dt, bool bE, bool bNext); void Keep(FArchive& A); FString Note(int32 Place) const; FString Todo() const; int32 Closest(const FVector2D& At, double* Far = nullptr) const;
	void Deals(const FPost& Q, TArray<FDeal>& Out) const; bool Buy(FPost& Q, const FDeal& D); double Hire(const FPost& Q) const { static constexpr double C[] = {0, 150, 350, 800}; return Q.Hands < MaxHands ? C[Q.Hands] : 0; } double Leave(FPost& Q); void Work(FPost& Q, double Sec); int32 People() const { return Shown; }
	static double Sum(const FCityLot& L) { double n = 0; for (double v : L) n += v; return n; }
private:
	void Crowd(int32 i); void Guard(FPost& Q, float Dt); void Arrive(FPost& Q); AWCCityMode* GM = nullptr; TArray<TStrongObjectPtr<USkeletalMesh>> Who; int32 Asked = 0, Shown = 0, Here = -1; float Hold = 0, Said = 0; int32 Line = 0; TArray<USkeletalMeshComponent*> Body; class UPointLightComponent* Lamp[2] = {}; class UInstancedStaticMeshComponent* Goods[3] = {}; TArray<FVector> Stand;
};
