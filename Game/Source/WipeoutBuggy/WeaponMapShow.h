#pragma once

#include "Crowd.h"

/**
 * What the round effects of Meteor shower and Dance floor do to the whole map. The merges set it, and the crowd, the car, the towers and the sounds ask for it.
 * All times are on the crowd's clock.
 */
struct FMoonTime
{
	static inline double From = -1.0, Until = -1.0;
	static inline float CarGravity = 1.f;
	static bool On(double Now) { return Now >= From && Now < Until; }
	/** How much gravity counts for the car while it is in the air. */
	static float Gravity(double Now) { return On(Now) ? CarGravity : 1.f; }
	static void Clear() { From = Until = -1.0; }
};

/** The Drop: everything that can fire does it at once, for free. */
struct FTheDrop
{
	static inline double At = -100.0;
	static inline bool bNow = false;
	/** True once, for whoever lets everything fire. */
	static bool Take() { const bool b = bNow; bNow = false; return b; }
	/** So many guns at once are only noise, so just the drop itself is heard. */
	static bool Hushes(FName Sound, double Now) { return Now >= At && Now < At + 0.25 && Sound != "drop_drops" && Sound != "dance_drop"; }
	static void Clear() { At = -100.0; bNow = false; }
};

struct FCrowdHop
{
	/** How far off the ground a surfer is drawn, in cm. They still count as standing on it. */
	static float Lift(const FSurfer& S, double Now)
	{
		if (S.Info->bBoss || S.Info->bFlies || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Ride) return 0.f;
		float Up = 0.f;
		if (FMoonTime::On(Now))
		{
			// Long slow hops, everybody at another moment. The first and the last one are lower, so nobody jerks.
			const float T = float(FMath::Fmod(Now / 1.7 + S.Id * 0.377, 1.0)), Soft = float(FMath::Clamp(FMath::Min(Now - FMoonTime::From, FMoonTime::Until - Now) * 1.5, 0.0, 1.0));
			Up = 230.f * 4.f * T * (1.f - T) * Soft;
		}
		if (const float Ago = float(Now - FTheDrop::At); Ago >= 0.f && Ago < 1.5f) Up += 150.f * FMath::Abs(FMath::Sin(Ago * PI / 0.375f)) * (1.f - Ago / 1.5f);
		return Up;
	}
};
