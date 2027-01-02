#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
class FJsonObject;

/**
 * A trip that was left and can go on later: the route, the time, the car with everything on it and what the trip has counted. Not the crowd, which comes anew.
 * It is kept in a file of its own, RoadTripGoing, whenever somebody stops, reaches another land, leaves or closes the game. One trip at a time.
 * A trip that waits is paid out once another one begins, so its money and challenges are never lost.
 */
struct FTripSave
{
	// ---- F1, page "Road Trip route"
	static inline bool bOn = true;
	/** A trip of fewer seconds is not worth keeping. */
	static constexpr float Shortest = 20.f;

	/** One is waiting that this version can play. */
	static bool Has();
	/** Writes down where this trip is. False when it has hardly begun or is over. */
	static bool Keep(const ARoadTrip& Trip);
	/** Something was written into the book for good, and what this trip has counted for it has to follow: kept as soon as this step is over. */
	static void Soon() { bSoon = true; }
	static void KeepIfSoon(const ARoadTrip& Trip);
	/** The next trip to open is the one that waits. */
	static void GoOnNext() { bGoesOn = true; }
	/** The next trip to open goes on from this. What waited before is paid out. */
	static void GoOnFrom(const TSharedRef<FJsonObject>& From);
	/** For ARoadTrip::BeginPlay: what waits, if the player wants it. Once. */
	static TSharedPtr<FJsonObject> Take();
	/** Before the land is made: whose car, which route, which land. */
	static void Before(ARoadTrip& Trip, const FJsonObject& From, int32& Zone);
	/** When everything of the new trip is there. */
	static void Put(ARoadTrip& Trip, const FJsonObject& From);
	/** It's over, or it has been paid. */
	static void Forget();
	/** The stop, day trip or dare the waiting one is on. */
	static FName WaitingDare();
	/** Another trip has begun: the waiting one ends where it was. */
	static void PayOut();

	static TSharedRef<FJsonObject> Picture(const ARoadTrip& Trip);

	/** For the screen. */
	struct FWaits { FName Route, Level, Car, Driver, Land; float Seconds = 0.f; int32 Rank = 1, Bosses = 0; bool bWon = false; TArray<FName> Weapons; };
	static FWaits Waits();

private:
	static inline bool bGoesOn = false, bSoon = false;
};
