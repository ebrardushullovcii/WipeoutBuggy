#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Places no car can drive out of. Nobody drives into them either, but a car can be set down there, and then it drives up and down fast enough for the game
 * to call the place good and to put the car back into it.
 * - Between the tank and its invisible walls, under its belly, see TankGuards.h. The tank is the same on every map.
 * - Inside one of the town's houses on the coast. They are closed boxes without a door.
 * ABuggyPawn::WatchForTrouble keeps no good spot there, so the first put-back lands outside.
 */
namespace ShutIn
{
	/** For the F1 menu. Off is as it was: any place where the car drove on four wheels is good. */
	inline bool bOn = true;

	bool At(const UWorld* World, const FVector& Where);
}
