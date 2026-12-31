// What stands in the country: towns along the roads, works, outposts, pylons, wrecks, rocks. The same for everybody, worked out from the seed.
// All of it is drawn as instances. Only what somebody is near gets walls.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "City/CityField.h"
#include "City/CityLand.h"
#include "CityScene.generated.h"
class AWCCity; class AWCMobs; class UInstancedStaticMeshComponent; class UStaticMeshComponent; class UMaterialInstanceDynamic; class UStaticMesh;

UCLASS()
class AWCScene : public AActor
{
	GENERATED_BODY()
public:
	AWCScene(); void Build(AWCField* InField); void Advance(const TArray<FVector2D>& Eyes, AWCCity* City, AWCMobs* Mobs); void Forget();      // Forget: the city has been given a new list of walls
	bool Crushed(int32 Wall);                             // true if it was one of ours
	int32 Buildings() const { return Solid.Num(); } int32 Walls() const { return Up.Num(); } int32 Bits() const { return Small; } int32 In(const FLandPlace& P) const;
	struct FSolid { FCityBlock B; int32 Set = 0, At = 0, Wall = -1; float Size = 1; bool bFlat = false; }; TArray<FSolid> Solid;
	void Glow(const FVector& Eye);                        // the light over the middle of the country. Everybody can see it, nobody can say what it is
	int32 Door(const FVector2D& P, float Far) const; int32 Sort(int32 i) const; void Nearby(const FVector2D& P, double Far, TArray<int32>& Outs) const;      // what can be searched, CityKit.cpp. Sort: -1 if there is nothing to go through
	void Show(int32 Piece, bool bOn);                      // a piece of a drawn town comes or goes
	void Keep(FArchive& A);                               // what has been driven flat
private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Light; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> LightMat;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Sets; TArray<UStaticMesh*> Kinds; TArray<TArray<FTransform>> Xf; TMap<FName, int32> Named; TMap<FIntPoint, TArray<int32>> Grid; TSet<int32> Up; TArray<int32> Spare; int32 Small = 0; bool bBlank = false; double Since = 0; TArray<int32> Drawn;
	static constexpr double G = 20000; int32 Kind(const TCHAR* N, float Far, bool bShadow); static FIntPoint Sq(const FVector2D& P) { return FIntPoint(FMath::FloorToInt32(P.X / G), FMath::FloorToInt32(P.Y / G)); } void Squash(FSolid& S);
	bool Stand(const TCHAR* N, const FVector2D& P, float Yaw, float Size = 1, float Clear = 150, bool bRoad = true); void Bit(const TCHAR* N, const FVector2D& P, const FRotator& R, float Size, float Sink); void Town(const FLandPlace& Q); void Roadside(const FLandRoad& W, FRandomStream& R);
};
