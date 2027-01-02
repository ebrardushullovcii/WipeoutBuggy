#pragma once

#include "CoreMinimal.h"
#include "TripRules.h"

class ARoadTrip;
struct FTripGoal;

/**
 * For whoever has been everywhere: bad habits, wrong turns and bucket lists.
 * A bad habit changes how a trip is driven and can be switched on before it. Every route has a wrong turn, an odd version of itself, and brings a habit when it's won. The others are bought.
 * A bucket list is five deeds for one car. With all five done, the car can also be driven in another version.
 * TripDares.cpp carries the rules of all three, and TripHabits.cpp plays those that only exist here.
 */
namespace TripHabits
{
	struct FHabit
	{
		FName Name, Route;
		int32 Price = 0;
		FString Title, What, Icon, Turn, TurnWhat;
		TArray<FTripRule> Rules, Stats, TurnRules, TurnStats;
	};
	struct FVersion { FName Car; FString Title, What; TArray<FTripRule> Rules, Stats; };
	struct FDeed { FName Count; float Amount = 1.f; FString What; };
	constexpr int32 Deeds = 5;
	/** Two bad habits that are asking for it. Whoever wins with both on has them for one place from then on. */
	struct FIdea { FName Name, One, Two; FString Title, What, Icon; };
	const TArray<FIdea>& Ideas();
	bool IsHad(const FIdea& I);
	/** Detour step five of its route is done, and it takes no place any more. */
	bool IsNature(const FHabit& H);
	constexpr int32 NatureStep = 5;

	const TArray<FHabit>& All();
	const FHabit* Find(FName Name);
	const FVersion* Version(FName Car);
	TArray<FDeed> DeedsOf(FName Car);

	/** F1. */
	inline float Strong = 1.f;
	inline bool bShow = true;
	inline int32 MorePlaces = 0;
	/** More gas money for each that is on. */
	constexpr float Pays = .1f;

	/** Something of it is there, so the garage has a page. */
	bool IsHere();
	bool Has(const FHabit& H);
	bool IsOn(const FHabit& H);
	/** How many may be on at once: more with the wrong turns that were won. */
	int32 Places();
	int32 HowManyOn();
	/** What those that are on take, and what they would with one more. */
	int32 Taken(FName AndThis = FName());
	/** False when there is no place left, or it isn't there. */
	bool Turn(const FHabit& H, bool bOn);
	bool Buy(const FHabit& H);
	bool IsTurnOpen(const FHabit& H);
	bool IsTurnWon(const FHabit& H);
	int32 TurnsWon();
	bool IsDone(FName Car, int32 Deed);
	int32 DoneOf(FName Car);
	bool IsVersionOn(FName Car);
	void SetVersion(FName Car, bool bOn);

	/** What is on for this car, as one word for the saved trip, and what it means. */
	FString On(FName Car);
	void Pack(const FString& Which, TArray<FTripRule>& Rules, TArray<FTripRule>& Stats);
	/** "Wrong@Cruise@Hard". False when the name isn't one of these. */
	bool Make(FName Name, FTripDare& Out);
	/** The name of a route's wrong turn on the level that is picked, but never on easy. */
	FName NameOf(const FHabit& H);
	void Won(ARoadTrip& Trip, const FTripDare& D);

	/** What changes from moment to moment, as shares on top: how hard things hit and how fast weapons fire. */
	float Harder();
	float Faster();
	/** The long goal that is nearest, for the garage. False when there is none. */
	bool Nearest(FTripGoal& Out);
	FString Line();
	void Reload();
}
