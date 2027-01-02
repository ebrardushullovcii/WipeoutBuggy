#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;

/** A car with somebody at the wheel, only to look at: it doesn't drive, touch or hurt anything. Move it like any actor. */
struct FShownCar
{
	/** Lets it look as if it drove: the wheels turn, the front ones steer, the body leans and dips, and the engine sounds. Speed in m/s, Steer and Lean in degrees. */
	static void Roll(ABuggyPawn& Car, float Speed, float Steer, float Lean, float Dip, float Loud, float Dt);
	static ABuggyPawn* Make(UWorld* World, FName Car, FName Driver, const FTransform& Stand);
};
