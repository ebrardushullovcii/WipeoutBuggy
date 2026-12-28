#pragma once

#include "CoreMinimal.h"

/**
 * How weak a car without upgrades is. The numbers themselves are in data/cars.csv and data/garage_stats.csv.
 * This is what the F1 page "Brand new cars" changes on top of them, for all cars at once, while driving.
 * From about level 7 on every car is as it was, whatever is set here.
 */
struct FCarStart
{
	enum EWhat { Fast, Pull, BoostFast, BoostLong, Grip, Steer, Brakes, InAir, Tough, HowMany };

	/** 1 is what the tables say. 0 makes a new car as good as one with level 7 to 8 everywhere, 2 makes it twice as weak. */
	static float Strength;
	/** Each number of a car without upgrades, as a share of what cars.csv says. */
	static float Share[HowMany];
	/** For trying out how an upgrade feels: every part at this level. Below 0 it's the player's own garage. */
	static int32 Try;

	/** For comparing in F1: every new car's boost as it was until 28 December 2026. Its speed, push and seconds, up to the engine levels 5 and 6. */
	static bool bOldBoost;
	/** What the old boost was of today's, for this number at this engine level. 1 when it's the same. */
	static float OldBoost(FName Stat, int32 Level);
	static bool IsUsual();
	/** From this level of a part on, nothing here changes it any more. */
	static int32 SameFrom(FName Part) { return Part == "Engine" ? 7 : 8; }
	/** Moves the numbers of a car that has them all: New is the car without upgrades, Later the one at the levels above. */
	static void Change(TMap<FName, float>& Stats, const TMap<FName, float>& New, const TMap<FName, float>& Later);
	static TMap<FName, int32> Levels(const TMap<FName, int32>& Own);
};
