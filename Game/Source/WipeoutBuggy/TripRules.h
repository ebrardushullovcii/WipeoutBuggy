#pragma once

#include "CoreMinimal.h"

/** One rule of an odd trip: "Fast 45", "Only SharkPack Pinball". TripDares.cpp says at its top what there is, and plays all of them. */
struct FTripRule
{
	FName What;
	TArray<FString> Args;
	float Num(int32 I, float Else = 0.f) const { return Args.IsValidIndex(I) ? FCString::Atof(*Args[I]) : Else; }
};

/** A trip with rules of its own. Those of data/trip_dares.csv are there from the start. A name with an @ is made when somebody asks for it: a trip of the day (TripDaily.cpp) or a step of a detour (TripDetours.cpp). */
struct FTripDare
{
	FName Name, Route, Level, Car, Driver, Count, Prize, Land;
	FString Title, What, Trophy, PrizeWhat, Icon;
	int32 Needs = 0;
	float Amount = 1.f, Limit = 0.f, Value = 0.f;
	TArray<FTripRule> Rules, Stats;

	/** Bronze, silver and gold, in what Count counts. The last one ends the trip. */
	TArray<float> Medals;
	FName Gun;
	int32 Seed = 0;
	/** The same for everybody: nothing from the shop, no ranks, no trophies, and every card may come. */
	bool bFair = false;
	/** An ordinary trip from the start to the king with what was picked in the garage, only harder. */
	bool bWhole = false;
	/** One stop of a vacation, see TripVacation.h. What Count counts begins at nothing on each. */
	bool bStop = false;

	FName Key() const { return FName(*(TEXT("Dare@") + Name.ToString())); }
};

namespace TripRules
{
	/** "Fast 45|Card LowGravity" */
	TArray<FTripRule> In(const FString& Text);
}
