#pragma once

#include "CoreMinimal.h"

/** What a boss does to the car, on top of the car's own driving. Fresh from here it does nothing. FFreshBosses hands it over once a step, and the physics thread reads it in FBuggySim::Step. */
struct FBossForces
{
	/** Share of the tires' grip: melted butter. */
	float Grip = 1.f;
	/** Share of top speed and push on the ground: socks. Above 1 for a swing around Planet Gouda. */
	float Pace = 1.f;
	/** A push in cm/s2, on the ground and in the air: a hen that flaps, a mouse that breathes in. */
	FVector Push = FVector::ZeroVector;

	bool IsIdle() const { return Grip == 1.f && Pace == 1.f && Push.IsZero(); }
};
