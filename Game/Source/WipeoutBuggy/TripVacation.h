#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripDare;

/**
 * Vacations: a journey of seven stops. Whoever drives one chooses the way on a map, takes the car with everything on it from stop to stop, and picks keepsakes that count until the end.
 * TripVacation.cpp, with data/trip_vacations.csv, trip_stops.csv, trip_keepsakes.csv and trip_meetings.csv. A stop that is driven is a trip with a goal of its own, which TripDares.cpp plays.
 */
namespace TripVacation
{
	constexpr int32 Rows = 7, Lanes = 3;

	/** One place on the map. To are the lanes of the next row that a road leads to. */
	struct FStop { FName Kind, Land; TArray<int32> To; bool IsThere() const { return !Kind.IsNone(); } };
	using FMap = TArray<FStop>; // Rows times Lanes
	const FMap& MapOf(FName Vacation, int32 Seed);

	/** What one is doing right now: choosing the way, a prize, or what to do at a stop without driving. Done and Over are the end. */
	enum class EPhase : uint8 { None, Way, Prize, Meet, Shop, Inn, Done, Over };
	EPhase Phase();
	bool IsOn();

	/** False when the name isn't a stop: "Stop@LongWeekend@0@1234@2@1" is the vacation, the stamp, the seed, the row and the lane. */
	bool Make(FName Name, FTripDare& Out);
	bool IsStop(FName Name);
	/** The running trip is a stop, and the king isn't waiting at the end of it. Then nobody wins the trip by the clock. */
	bool HoldsTheKing();
	/** The stop is over, won or not. */
	void Arrive(ARoadTrip& Trip, const FTripDare& D, bool bWon);
	/** A stop that waited to be continued never will be, which costs its day. */
	void LeaveWaiting(ARoadTrip& Trip);
	/** For the end of a stop: the big words, and what comes next. */
	void Words(bool bWon, FString& Head, FString& Line);

	int32 Stamps(FName Vacation);
	int32 AllStamps();

	// ---- what the page and the tests do
	void Begin(FName Vacation, int32 Seed = 0);
	void GoHome();
	/** How many things can be chosen right now. */
	int32 Choices();
	/** Takes one. Driving starts a trip. False when it can't be had. */
	bool Choose(ARoadTrip& Trip, int32 Which);
	/** What the last choice sounds like: a keepsake, somebody at the roadside, or a purchase like any other. */
	FName ChoiceSound();
	/** A line about where it stands, for tests and counts. */
	FString State();
}
