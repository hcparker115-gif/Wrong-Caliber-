// What happens out there without being asked: it rains ammunition, whole towns move house, and now and then somebody else is on the road.
#pragma once
#include "CoreMinimal.h"
class AWCCityMode; class UDirectionalLightComponent; class USkyLightComponent;

struct FCityEvents
{
	enum EStorm : uint8 { Clear, Warned, Falling }; EStorm Storm = Clear; float StormIn = 700, HerdIn = 420, RigIn = 1100, T = 0, Dark = 0, Acc = 0; int32 Storms = 0, Herds = 0, Rigs = 0, Drops = 0, Hits = 0; double Fell = 0; bool bCover = false, bGuildNext = true;
	static constexpr float Warning = 15, Lasts = 42;
	void Begin(AWCCityMode* InGM) { GM = InGM; } void Advance(float Dt); void Rain(); bool Migrate(); FString Todo() const;
private:
	bool Covered() const; void Light(float Dt); AWCCityMode* GM = nullptr; TWeakObjectPtr<UDirectionalLightComponent> Sun; TWeakObjectPtr<USkyLightComponent> Sky; float Sun0 = 0, Sky0 = 0; FRandomStream R; bool bLit = false; float Knock = 0;
};
