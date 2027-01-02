#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FSurfer;
struct FTripExtra;

/** Ten souvenirs with a price, ten without one, and eight rules that bosses leave behind. What each one does is in TripCurios2.cpp, its words are in data/trip_cards.csv. */
namespace TripCurios2
{
	// ---- F1, page "Road Trip souvenirs 2"
	/** How hard they hit, and how much the bad side of some of them costs. 1 is as they are. */
	inline float Power = 1.f, Price = 1.f;
	/** How often they come: 2 is twice as often. */
	inline float Pace = 1.f;
	/** The signs at the right edge. */
	inline bool bShow = true;
	inline int32 Picked = 0;

	/** All 28, the rules last. */
	const TArray<FName>& Names();
	bool IsRule(FName Name);
	/** How often each of them has done something in this trip, for F1 and the tests. Bad is how often it has cost something. */
	inline TMap<FName, int32> Went, Bad;
	/** One way street: how hard weapons hit this one. */
	float WeaponMore(const ARoadTrip& Trip, const FSurfer& S);
}

FTripExtra& TheTripCurios2();
