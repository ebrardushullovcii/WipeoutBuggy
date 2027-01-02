#pragma once

#include "CoreMinimal.h"
#include "TripRules.h"
#include "TripTrims.h"

class ARoadTrip;

/** Something to deliver, picked before a trip: it hangs on a string behind the car, makes one thing better and has something it can't stand. What there is stands in data/trip_freight.csv. */
namespace TripFreight
{
	/** What a piece can't stand, so much of the whole for each: Hurt, by the share of the car's health. Land, a landing. Ram, somebody the car drives into. Drift, Boost and Always, a second of it. Slow 30 and Fast 42, a second below and above so many km/h.
	 * Near 12, a second with so many people close by. Quiet .5, a second with fewer beaten ones than half of what is usual. Less than nothing mends it. Ring 20 rings every so many seconds, Blast goes off at the end, and Surprise borrows the rules of another one. */
	struct FPiece
	{
		FName Name, Customer;
		FString Title, What, Good, Bad, Ouch, Icon;
		/** How many bosses have to fall until it's there, and what all of it is worth on medium. */
		int32 Stops = 3, Pay = 500;
		TArray<FTripRule> Rules, Stats;
		/** The model on the string. */
		TripTrims::FTrim Trim;
	};
	/** Whoever sends things. After four of them the car may wear their sign, and after ten it is a golden one. */
	struct FCustomer { FName Name; FString Title, Sign, Good, Bad, What, Icon; TArray<FTripRule> Better, Worse; };

	constexpr int32 Offers = 3, SignAt = 4, GoldAt = 10;
	const TArray<FPiece>& All();
	const TArray<FCustomer>& Customers();
	const FPiece* Find(FName Name);
	const FCustomer* Customer(FName Name);
	/** How many were delivered for this customer, and how much of this piece arrived at best, 0 to 1. */
	int32 For(FName Customer);
	float Best(FName Piece);
	/** A customer starts with one thing and sends the others after one and three deliveries. */
	bool IsKnown(const FPiece& P);
	bool IsOpen();

	/** The three on the board, and the one that comes along on the next trip, or None. */
	TArray<FName> Board();
	FName Picked();
	bool Pick(FName Piece);
	void NewBoard();
	/** The sign on the door, or None. */
	FName Sign();
	bool WearSign(FName Customer);

	/** The trip on the road: what it carries, how much of it is left, and how many bosses are still in the way. None after it was delivered or lost. */
	struct FNow { FName Piece; float Whole = 1.f; int32 ToGo = 0; bool bDelivered = false, bLost = false; int32 Paid = 0; };
	const FNow& Now();
	void Reload();

	// ---- F1
	inline bool bFreight = true;
	/** How quickly things break, and how well they pay. */
	inline float Fragile = 1.f, PayMore = 1.f;
	/** For tests and F1: the next trip carries this one, whatever the board says. */
	inline FName Try;
	/** For counts: how much of every piece would have arrived on this trip, below nothing for more than all of it. */
	inline bool bMeter = false;
	inline TMap<FName, float> Meter;
}
