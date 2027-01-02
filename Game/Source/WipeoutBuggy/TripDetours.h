#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripDare;
struct FTripTile;

/** Ten steps on every route after a win on hard, each with one more rule on top of the last. TripDetours.cpp and data/trip_detours.csv. */
namespace TripDetours
{
	int32 Steps();
	int32 Done(FName Route);
	bool IsOpen(FName Route);
	FName NameOf(FName Route, int32 Step);
	/** False when the name isn't one of these. */
	bool Make(FName Name, FTripDare& Out);
	/** What "once more" means: the same one, or the next after a win. */
	FName After(FName Name);
	void Won(ARoadTrip& Trip, const FTripDare& D);
	/** Its list on the page of dares. */
	TArray<FTripTile> Tiles();
	/** The next trip is this route's next step. False when it isn't open. */
	FName Next(FName Route);
	FString Line();
}
