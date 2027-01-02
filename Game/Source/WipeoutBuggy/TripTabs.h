#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripGoal;

/**
 * The garage starts small: before the first trip there are only Route and Car. Every trip brings one or two more pages, each together with the thing that fills it and never empty, as data/trip_tabs.csv says.
 * What is there never goes away again, and whoever has played before there was this has everything. FTripBook keeps it in the notes that begin with "Tab.".
 * A page is a number of FTripPages::EPage.
 */
namespace TripTabs
{
	/** Everything at once, for F1 and for tests. */
	inline bool bAll = false;
	/** A trip shorter than this brings nothing. */
	inline float Least = 60.f;

	bool IsHere(int32 Page);
	/** At least one is still missing in this part of the garage. */
	bool IsMore(int32 Part);
	/** At the end of a trip, after the book has added it up. Once for each trip, however often it ends. */
	void Grow(const ARoadTrip& Trip);
	/** Before a trip, so that Grow counts again. */
	void Begin();
	/** The next ones, as if a trip had just ended. */
	void GrowNow();
	/** Came with the last trips, and nobody has looked at it. */
	bool IsNew(int32 Page);
	void Seen(int32 Page);
	/** What came with this trip, for its end. The first one is the one to talk about. */
	const TArray<int32>& Came();
	/** What it is good for, in one line. */
	FString Line(int32 Page);
	/** What came with this trip, in a sentence or two: "New in the garage: the shop and drivers. Your gas money buys things that stay on every car." */
	FString News();
	FString Title(int32 Page);
	FString Icon(int32 Page);
	/** A challenge was met for a page that isn't there yet. It is told when the page comes. */
	bool IsHeldBack(const FTripGoal& Goal);
	/** Back to the first day, only for the pages. */
	void StartSmall();
}
