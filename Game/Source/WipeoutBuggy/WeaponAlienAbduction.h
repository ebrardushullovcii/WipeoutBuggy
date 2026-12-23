#pragma once

#include "CoreMinimal.h"

/** Bosses that Mum has taken a hat from. Everything hurts them more for a while. The Alien abduction sets it, and the crowd has to ask for it in ACrowd::Hurt. */
struct FStripped
{
	/** Until when, by the surfer's Id. */
	static inline TMap<int32, double> Until;
	static inline float Taken = 1.f;
	static bool Is(int32 Id, double Now) { const double* U = Until.Find(Id); return U && Now < *U; }
	static float Times(int32 Id, double Now) { return Is(Id, Now) ? Taken : 1.f; }
};
