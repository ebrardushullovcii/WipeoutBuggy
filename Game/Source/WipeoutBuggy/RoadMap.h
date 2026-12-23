#pragma once

#include "CoreMinimal.h"

/** Map notes use metres with north as +Y. Unreal mirrors that axis. */
inline FVector2f ToGame(float X, float Y) { return FVector2f(X * 100.f, -Y * 100.f); }

struct FRoad
{
	int32 Id = 1;
	FString DisplayName;
	/** One point per metre, from the ship to the tank. */
	TArray<FVector2f> Points;
	TArray<FVector2f> Side;
	/** About how high it starts, in metres. Measuring looks down from a little above that. From the StartZ column of map_roads.csv, if there is one. */
	float StartZ = 15.f;

	float Length() const { return (float)(Points.Num() - 1); }
	FVector2f At(float Metres, float SideCm = 0.f) const;
	FVector2f Forward(float Metres) const;
	/** Closest point of the road, in metres along it. Looks only near a guess when one is given. */
	float Closest(const FVector2f& To, float Guess = -1.f, float Window = 25.f) const;
};

struct FTowerSite
{
	int32 Id = 0, Group = 0;
	FVector Where = FVector::ZeroVector;
	float Yaw = 0.f;
	/** On a slope: how far a block under the tower has to reach down, in cm. Where is the top of it. 0 on level ground. */
	float Base = 0.f;
	/** Per road: distance in metres, and where along the road that is. */
	TArray<FVector2f> Near;
};

/** The roads and tower squares of a map, from data/map_*.csv. */
class FRoadMap
{
public:
	bool Load(FName Map);
	TArray<FRoad> Roads;
	TArray<FTowerSite> Sites;
	FVector2f Tank = FVector2f::ZeroVector;
};
