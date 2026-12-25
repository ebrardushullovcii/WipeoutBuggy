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
}
