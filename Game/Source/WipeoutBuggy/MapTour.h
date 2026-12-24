#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Goes through the whole game once, in the order in which things open: win a map, take the menus' own way into the race to the next one,
 * win that, and on to the next map. In each it looks whether everything is there and lets it run for a while.
 * Start it on the coast: -MapTour -ProfileDir=<empty folder>, or Tools/Test-Tour.ps1. Every line in the log starts with "MapTour:".
 */
struct FMapTour
{
	/** Does nothing without -MapTour. */
	static void Start(UWorld* World);
};
