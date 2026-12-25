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

/**
 * The Big One picks everybody up: the foot of the wave lifts whoever it reaches, and carries them up to the crest in about half a second.
 * Only what you see. Where they count as standing is the Tsunami's business, and stays as it was: on the ground until the middle of the wave is there, then on the crest.
 */
struct FBigWaveShow
{
	static inline bool bOn = false;
	/** A place on the wave's middle line, the way it rolls, and how far along that way its middle is, in cm. */
	static inline FVector2f From = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
	static inline float Front = 0.f;
	/** The wave's size in cm: its foot is 1.05 of these ahead of its middle, and its crest 1.02 up. */
	static inline float Unit = 330.f;
	/** The wave's own clock, and when it took each of its riders. */
	static inline float Clock = 0.f;
	static inline TMap<int32, float> Taken;
	/** After the middle of the wave has them, they need this long to the top. */
	static constexpr float Rise = 0.35f;
	static void Clear() { bOn = false; Taken.Reset(); }

	/** How much higher somebody is drawn than where they count as being, in cm. Below zero for whoever is on the way up to the crest. */
	static float Lift(const FSurfer& S)
	{
		if (S.Mood == ESurferMood::Held)
		{
			const float* Since = Taken.Find(S.Id);
			if (!Since) return 0.f;
			const float T = FMath::Clamp((Clock - *Since) / Rise, 0.f, 1.f), Up = T * T * (3.f - 2.f * T);
			return -(1.f - Up) * 0.72f * Unit;
		}
		if (S.Info->bBoss || S.Info->bFlies || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride) return 0.f;
		// The water under the curl, from its foot up to where it turns into the wall.
		const float Ahead = (FVector2f::DotProduct(S.Flat() - From, Way) - Front) / Unit;
		if (Ahead <= 0.f || Ahead >= 1.05f) return 0.f;
		const float High = Ahead > 0.62f ? FMath::Lerp(0.05f, 0.f, (Ahead - 0.62f) / 0.43f) : Ahead > 0.36f ? FMath::Lerp(0.14f, 0.05f, (Ahead - 0.36f) / 0.26f) : Ahead > 0.23f ? FMath::Lerp(0.30f, 0.14f, (Ahead - 0.23f) / 0.13f) : 0.30f;
		return High * Unit;
	}
};

struct FCrowdHop
{
	/** How far off the ground a surfer is drawn, in cm. They still count as standing on it. */
	static float Lift(const FSurfer& S, double Now)
	{
		if (FBigWaveShow::bOn) { if (const float Wave = FBigWaveShow::Lift(S); Wave != 0.f) return Wave; }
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
