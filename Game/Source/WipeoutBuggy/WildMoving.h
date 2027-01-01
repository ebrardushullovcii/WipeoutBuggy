#pragma once

#include "CoreMinimal.h"

/** Weapons and towers say here where they are drawn, so the pictures in between can move them along. Costs nothing while those are off. See WildMoving.cpp. */
struct FWildMoving
{
	static inline bool bOn = false;
	/** The box of the model itself, and where the model was and is. */
	static void Add(const FBox& Box, const FTransform& Was, const FTransform& Is);
};
