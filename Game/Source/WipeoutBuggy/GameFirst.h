#pragma once

#include "CoreMinimal.h"

/**
 * Windows lets the game go first when other programs want the processor too ("above normal" in the Task Manager, never more).
 * Only while the game is the window in front. In the background it is as usual again, so other programs don't suffer.
 *
 * With another program working on the owner's PC, the longest picture took 9 ms instead of 12 to 17.
 */
class FGameFirst
{
public:
	/** Once at the start of the game: switches it on, except in speed tests and with -benchmark, so that those stay comparable. */
	static void Begin();
	static void End();

	/** On the game thread. */
	static void Set(bool bOn);
	static bool IsOn();
	/** How the game comes: on, but not in speed tests and not with -benchmark. */
	static bool ComesOn();
	/** For F1: what Windows is told right now. */
	static FString Summary();

	/** Keep shader precompile and background pools at lowest priority while Windows runs the game above normal (never touches loading/IO). Off at first. */
	static void SetCalmPools(bool bOn);
	static bool IsCalmPoolsOn();
	/** For F1: how many background pool threads are currently held at lowest priority. */
	static FString PoolsSummary();
};
