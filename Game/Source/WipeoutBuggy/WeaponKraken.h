#pragma once

#include "CoreMinimal.h"

class ARoundGame;

/**
 * Kraken's round effect: the Bouncer closes one landing place for a wave, and whoever wanted to land there goes to the next one.
 * The round asks once at the start of every wave, see docs/merge-effects.md.
 */
struct FBouncer
{
	/** Which landing place closes, and where its surfers go instead. False if nothing closes in this wave. */
	static bool Pick(const ARoundGame& Round, int32 PlacesOpen, int32& Closed, int32& Instead, bool bRecord = true);
	/** So many seconds later than planned. */
	static float Late();

	/** The closed one while its wave runs, for the arms that stand there. */
	static inline int32 Shut = INDEX_NONE;
	static inline int32 Wave = 0, Serial = 0;
};
