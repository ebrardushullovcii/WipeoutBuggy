#pragma once

#include "CoreMinimal.h"

/** Shadows are drawn afresh, once, when what they kept can't be right any more. See FreshShadows.cpp. */
struct FFreshShadows
{
	/** Once a second into every level, after its start-up swaps and behind the loading screen. F1 > Loading & memory. */
	static inline bool bAtStart = true;
};
