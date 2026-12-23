#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Kicker, and what test drives want to know. */
struct FKicker
{
	/** Extra speed upwards from the springy ramp, how long the car hangs in the air, and how much she helps you to hit the middle. In percent. */
	static inline float Spring = 15.f, Hang = 100.f, Aim = 100.f;
	/** How far her boots shoot out, in percent of the way to whoever she kicks. */
	static inline float Reach = 100.f;
	/** The last jump off a ramp. */
	static inline int32 Jumps = 0, Score = -1, Flips = 0;
};
