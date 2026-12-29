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
	TArray<FVector2f> ForwardDir;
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
	/** What it gives a tower, see TowerSquares.h. INDEX_NONE is quiet ground. */
	int32 Kind = INDEX_NONE;
	/** Only a few cm above level ground, where the old stones lay. Its base is only there to be seen. */
	bool bLip = false;
	/** Built away from the marked squares. */
	bool bAdded = false;
};

/** The roads and tower squares of a map, from data/map_*.csv. */
class FRoadMap
{
public:
	bool Load(FName Map);
	FName Name;
	TArray<FRoad> Roads;
	/** The marked squares, and after them every free place that has a tower. Towers point into this list, so it never moves in memory. */
	TArray<FTowerSite> Sites;
	/** How many of them are marked squares. */
	int32 OwnSites = 0;
	/** The distances from a place to all roads. */
	void Measure(FTowerSite& Site) const;
	/** Room for one more free place. INDEX_NONE when the list is full. */
	int32 AddSite(const FVector& Where, float Yaw, float Base);
	/** Another free place where one has lost its tower, for example because somebody sold it. Nothing else moves. */
	void ReuseSite(int32 Site, const FVector& Where, float Yaw, float Base);
	void ForgetAdded() { Sites.SetNum(OwnSites, EAllowShrinking::No); }
	FVector2f Tank = FVector2f::ZeroVector;
};
