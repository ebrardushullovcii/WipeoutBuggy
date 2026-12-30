#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;

/** A car with somebody at the wheel, only to look at: it doesn't drive, touch or hurt anything. Move it like any actor. */
struct FShownCar
{
	static ABuggyPawn* Make(UWorld* World, FName Car, FName Driver, const FTransform& Stand);
};
