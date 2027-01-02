#pragma once

#include "CoreMinimal.h"

class UWorld;

/** Clouds over the races that have none of their own, from the models another race brings along. Three things to draw, no shadows, nothing to bump into. */
struct FRaceClouds
{
	/** How many there are around the whole track. 0 is none, and the sky is as it was. F1 > Battery and heat, or -RaceClouds=40. */
	static inline int32 Most = 0;
	/** Puts them up or takes them away, if that isn't how it is already. */
	static void Show(UWorld* World, bool bRace);
};
