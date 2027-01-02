#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripRule;

/** What the end of a trip, the book and the pages have to know about dares. The dares themselves are in TripDares.cpp and data/trip_dares.csv. */
namespace TripDares
{
	struct FOver
	{
		FName Name; FString Title, Line; bool bMet = false, bLate = false;
		/** One of TripDaily.h, and which of its three medals it has brought so far. */
		bool bDay = false; int32 Medal = 0;
		/** A stop of a vacation. */
		bool bStop = false;
	};
	/** The dare this trip is, or false on an ordinary one. */
	bool Is(FOver& Out);
	/** The next trip is this one. None is an ordinary trip again. */
	void Want(FName Dare);
	/** "Once more" means the same dare. After a won detour it's the next step. */
	void SameAgain();
	/** The one on the road goes on after a look into the garage. */
	void Restore();
	/** Its name, or None on an ordinary trip. */
	FName Running();
	/** What was won and bought counts on the next trip, or on this one while it starts. Not on dares and trips of the day. */
	bool IsOrdinary();
	bool HasRule(FName What);
	/** The same with its numbers, for the trip on the road: from a dare, from the luggage or from a bad habit. Null when it has none. */
	const FTripRule* RuleNow(FName What);
	/** The bad habits and the version of the car this trip began with, as in TripHabits::On. */
	const FString& Habits();
	/** F1: these on top of what the trip has, in place of what was tried before. */
	void TryNow(ARoadTrip& Trip, const TArray<FTripRule>& Rules, const TArray<FTripRule>& Stats);
	/** False when this trip isn't a step of a detour. Next is empty when there is none. */
	bool Detour(FString& Title, FString& Next);
	/** Somebody leaves the running stop of a vacation for another one: it counts as lost. False when there was nothing to give up. */
	bool GiveUpStop(ARoadTrip& Trip);
	/** What is packed on top: so much more pay, 0.85 for 85%. */
	float ExtraPay();
	/** The same for the trip on the road, which keeps what it was packed with. */
	float Packed();
	/** What the trophy of a dare is called and what it's good for. */
	FString Icon(FName Dare);
	bool Trophy(FName Dare, FString& Title, FString& What);
}
