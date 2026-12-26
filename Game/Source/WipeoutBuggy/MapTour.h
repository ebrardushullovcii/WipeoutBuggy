#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Goes through the whole game once, in the order in which things open: win a map, take the menus' own way into the race to the next one,
 * win that, and on to the next map. In each it looks whether everything is there and lets it run for a while.
 * Start it on the coast: -MapTour -ProfileDir=<empty folder>, or Tools/Test-Tour.ps1. Every line in the log starts with "MapTour:".
 * -TourResult=<file.json> also writes which maps and races ran, what failed and whether it got to the end ("finished"). That works in Shipping, which has no log.
 * The file is there from the first moment and grows on the way, so after a crash "finished" is false and "last" says where it was.
 */
struct FMapTour
{
	/** Does nothing without -MapTour. */
	static void Start(UWorld* World);
};
