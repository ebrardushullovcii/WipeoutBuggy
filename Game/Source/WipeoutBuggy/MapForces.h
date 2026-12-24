#pragma once

#include "CoreMinimal.h"

/**
 * What a map does to the car, on top of the car's own driving. Fresh from here it does nothing at all, so on every map without a trick the car drives exactly as always.
 * The map's trick fills it in once a frame, see MapTrick.h. The physics thread reads it in FBuggySim::Step.
 */
struct FMapForces
{
	/** A pull like a second gravity, in cm/s2, on the ground and in the air: the ship leans. */
	FVector Pull = FVector::ZeroVector;
	/** The ground under the wheels moves this fast itself, in cm/s: the airport's belts. */
	FVector Carry = FVector::ZeroVector;
	/** Shares of gravity while no wheel touches the ground, and while one does: the moon. */
	float AirGravity = 1.f, GroundGravity = 1.f;
	/** Share of the tires' grip: ice. */
	float Grip = 1.f;
	/** Flips never start for a flight shorter than this, in seconds. Below the car's own number it changes nothing. */
	float FlipMinAir = 0.f;
	/** No gravity: the car is held at a height and drifts, and gas pushes it along the nose. */
	bool bFloat = false;
	float FloatZ = 0.f;
};
