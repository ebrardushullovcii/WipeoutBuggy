#pragma once

#include "CoreMinimal.h"

/**
 * What every picture costs the processor, for any mode of the game: Saved/SpeedTests/pace-<name>.json.
 * The speed test has scenes of its own for rounds and races. Tower Defense and Road Trip set up their own moments and call this one.
 * It counts pictures and not seconds, so a slow computer with a fixed step measures the same moment as a fast one.
 */
struct FPaceTest
{
	/** Skips a few pictures first, because whatever the count before it did still hangs over them. */
	static void Start(UWorld* World, const FString& Name, int32 Pictures = 300);
	static bool IsRunning();
	/** -PaceBlind: the world is worked out but not drawn while it counts. Without a graphics card a picture takes a second. */
	static inline bool bBlind = false;
	/** For a test on its way to the moment it counts, so that a slow computer gets there. */
	static void Hide(UWorld* World, bool bHide);
	/** Counts what the world would draw right now, and writes one line about it. */
	static void Look(UWorld* World, const FString& Name);
	/** A mode's own clocks: a name, and the milliseconds so far. Each picture gets what came on top. */
	static inline TArray<TPair<const TCHAR*, const double*>> Clocks;
};
