#pragma once

#include "CoreMinimal.h"

/** Weapons and towers say here where they are drawn, so the pictures in between can move them along. Costs nothing while those are off. See WildMoving.cpp. */
struct FWildMoving
{
	static inline bool bOn = false;
	/** For whoever lets the game rest in some frames: false in a frame in which the surfers were not moved. They then go on as in their last step. */
	static inline bool bStepped = true;
	/** And how long this frame is, compared with that last step. */
	static inline float Share = 1.f;
	/** The box of the model itself, and where the model was and is. */
	static void Add(const FBox& Box, const FTransform& Was, const FTransform& Is);
	/** Turn off mover tracking and release held memory when in-between pictures are off (60 fps and below). */
	static void Reset();
};
