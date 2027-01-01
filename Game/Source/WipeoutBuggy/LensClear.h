#pragma once

#include "CoreMinimal.h"

/**
 * In races the camera is low and close, and flags, signs of cloth and plants have nothing to bump into. Flying right through one filled the whole picture with its color.
 * Whatever the lens is about to touch isn't drawn until it's past. Only in races, see ABuggyPawn::PlaceCamera.
 */
struct FLensClear
{
	/** F1. */
	static inline bool bOn = true;
	/** So close to the lens is too close, in cm. On a small screen a plant hides the road from further away. */
	static inline float Near = 45.f;
	/** Once a frame: where the lens is and how fast it moves, in cm a second. */
	static void Look(UWorld* World, const FVector& Lens, const FVector& Moves);
	/** Everything is drawn again, for when nobody looks any more. */
	static void GiveBack();
};
