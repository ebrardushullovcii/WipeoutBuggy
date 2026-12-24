#pragma once

#include "CoreMinimal.h"

class ARaceDirector;
class ARaceTrack;

/**
 * A helping hand on the run-up to the big jumps of a race. A car that holds the gas but would fall short gets pushed until it's
 * just fast enough at the edge, so the slowest car without upgrades makes every jump. Faster cars and cars that brake get nothing.
 */
struct FRaceRunUp
{
	/** 1 is just enough for every jump, 0 switches it off. The F1 page "Brand new cars" sets it. */
	static float Help;
	/** The speed in m/s that it takes to fly over a jump and land a bit behind it. */
	static float Needed(const ARaceTrack& Track, int32 Jump, float Gravity);
	/** Once per frame while the race is on. */
	static void Push(const ARaceDirector& Race, float Dt);
};
