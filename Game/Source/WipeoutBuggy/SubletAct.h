#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Sublet, and what test drives want to know. */
struct FSublet
{
	/** In percent of what his tier gives: how far he goes from home, how fast he walks, and how long he follows you. */
	static inline float Lease = 100.f, Pace = 100.f, Keys = 100.f;
	/** A line along his way, and a circle as far as he goes. */
	static inline bool bWay = false;
	/** Metres walked, how often he followed you, and guests in his hotel. */
	static inline float Walked = 0.f;
	static inline int32 Follows = 0, Guests = 0;
};
