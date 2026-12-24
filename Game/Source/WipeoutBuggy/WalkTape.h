#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Writes down where every surfer walks, for Tools/walk_report.py: who gets stuck, goes through walls, floats, sinks or never arrives.
 * -RoundTest=... -WalkTape=<file>   every surfer, twice a second
 * -WalkArrive                       with -RoundTest=idle: nobody stops them. The tank and the car hold forever, and whoever has reached the tank is taken off the map a moment later
 * -WalkHold                         the tank and the car hold forever, and nothing else changes. For rounds with a robot that should reach the last wave
 * -WalkShare=75                     so many percent leave the roads, whatever the F1 menu says
 */
struct FWalkTape
{
	/** Does nothing without -WalkTape. */
	static void Start(UWorld* World);
};
