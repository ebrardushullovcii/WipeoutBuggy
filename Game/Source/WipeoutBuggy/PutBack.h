#pragma once

#include "CoreMinimal.h"

class UWorld;
struct FCollisionQueryParams;

/**
 * Where a car lands that is put back on the road. Straight down from 2.5 m above the wanted spot there can be more than one floor:
 * a road, and a shortcut or a bridge over it. The car belongs on the floor nearest to the height it was sent to, if it fits there.
 */
namespace PutBack
{
	/** Room in cm between a car's roof and the floor above it, before the car counts as fitting under it. A line on the F1 page about driving. */
	inline float Room = 30.f;

	/**
	 * Looks down from 2.5 m above Where to Deep cm below it. False when nothing is there. Otherwise Point and Up are the floor to stand on:
	 * the highest one, or a lower one that is nearer to Where's height and has room above it for a car CarHigh cm tall.
	 */
	bool Floor(const UWorld& World, const FVector& Where, float Deep, float CarHigh, const FCollisionQueryParams& Q, FVector& Point, FVector& Up);

	/**
	 * Metres of open ground a car needs before it where it is put back after being stuck or lying around. The last good spot is often 2 to 6 m before the rail
	 * or the rocks that caught the car, and the car faces them, so it drove straight back in. Zero takes the last good spot whatever stands before it.
	 * A line on the F1 page about driving.
	 */
	inline float Ahead = 7.f;
	/** How far back along the way the car came the game looks for such a spot, in metres. */
	inline constexpr float Back = 24.f;

	/** The part of a car that bumps into things, in cm: half of its box, and how high the box's middle floats over the ground. */
	struct FBody
	{
		FVector Half = FVector::ZeroVector;
		float High = 0.f;
	};

	/**
	 * Whether a car that stands at Where and faces Heading has Metres of open ground before it: the floor doesn't rise like a wall, and nothing stands there
	 * that the car's body would bump into, such as a rail, a rock or a house. A drop counts as open, since cars drive off ledges all the time.
	 * Where is the car's own place, so its body's middle. Invisible walls for cars aren't seen: they are smooth and catch nobody.
	 */
	bool Open(const UWorld& World, const FVector& Where, const FVector& Heading, float Metres, const FBody& Car, const FCollisionQueryParams& Q);

	/**
	 * Goes back from Where against Heading, the way the car came, in steps of 2 m and at most Far metres, and stops at the first place where a car can stand
	 * with Metres of open ground before it. Spot is the car's place there. False when the way back ends at a wall or a ledge first, or no place has that much room.
	 * Good says whether a place may be used at all, for what only the car knows, like water and the map's edge.
	 */
	bool Behind(const UWorld& World, const FVector& Where, const FVector& Heading, float Metres, float Far, const FBody& Car, const FCollisionQueryParams& Q,
		TFunctionRef<bool(const FVector&)> Good, FVector& Spot);

	/** Metres. A car that is put back for being stuck or lying around this near to a place where that happened before is at the same place again. A line on the F1 page about driving. */
	inline float SamePlace = 10.f;
	/** Metres further away for each time it happened there before, three times at most. Zero puts the car back as if it were the first time. A line on the F1 page about driving. */
	inline float Further = 25.f;

	/**
	 * The places one car was put back from because it was stuck or lay around. The good spot from a moment ago is only a few metres from such a place
	 * and often leads straight back into it, so the next time there the car has to land farther away.
	 */
	struct FTroubles
	{
		/** Notes that the car is put back from Here, at Now seconds. Returns how far from Here it has to land, in cm: zero the first time at this place. */
		float Away(const FVector& Here, float Now);

	private:
		struct FOne { FVector Where = FVector::ZeroVector; float Time = 0.f; int32 Times = 0; };
		/** The newest eight. A place counts for ten minutes after the last time there. */
		FOne Places[8];
		int32 Num = 0;
	};
}
