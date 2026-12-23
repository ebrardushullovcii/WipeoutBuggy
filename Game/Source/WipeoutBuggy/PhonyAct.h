#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Big Phony. */
struct FPhony
{
	/** From how far he pulls surfers in, how many fit around him, and how long they stay. In percent. */
	static inline float Reach = 100.f, Holds = 100.f, Stay = 100.f;
	/** Set by the menu: topple, or take off, as soon as possible. */
	static inline bool bTopple = false, bLaunch = false;
};
