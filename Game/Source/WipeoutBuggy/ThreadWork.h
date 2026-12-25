#pragma once

#include "CoreMinimal.h"

/**
 * How long the game, drawing and RHI threads really worked in each picture, by the processor's own clock per thread. Waiting doesn't count, whatever for.
 * Unreal's own "draw" time can't tell that: it's the whole picture minus the waits that Unreal knows of, so any other wait looks like work.
 * Starts with -ThreadWork next to -SpeedTest=..., and writes Saved/SpeedTests/<tag>-<scene>-threads.csv with every picture.
 */
struct FThreadWork
{
	static bool Wanted();
	/** Once per measured picture. */
	static void Sample(float FrameMs);
	static void End(const FString& Tag, const FString& Scene);
};
