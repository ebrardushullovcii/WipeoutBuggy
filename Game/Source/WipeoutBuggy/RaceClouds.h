#pragma once

#include "CoreMinimal.h"

class UWorld;

/** Clouds over the races that have none of their own, from the models another race brings along. Three things to draw, no shadows, nothing to bump into. */
struct FRaceClouds
{
	/** How many there are around the whole track. 0 is none. F1 > Race feel, or -RaceClouds=40. An iPhone has none until their watts are measured. */
	static inline int32 Most = 40;
	/** Puts them up in a race, or as many as there should be now. */
	static void Show(UWorld* World);
};
