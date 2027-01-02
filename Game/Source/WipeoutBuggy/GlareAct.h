#pragma once

#include "CoreMinimal.h"

class ARoundGame;

/** What the F1 menu can change about Glare, what test drives want to know, and her help for the car's weapons. */
struct FGlare
{
	/** How fast she turns her head after something, in percent. How many burning shorts are drawn at most. */
	static inline float Turn = 100.f, Shorts = 16.f;
	/** Only on a stage: how big the spots on the ground are. From behind the wheel in tower defense a whole one hides the car. */
	static inline float StageSpot = 1.f;
	/** Honks and opens her eye all the way, once, as soon as somebody is there. */
	static inline bool bNow = false;
	/** How many she has set on fire herself, how often it was noon, and how many honks. */
	static inline int32 Lit = 0, Noons = 0, Honks = 0;

	/** High beams: how much more ground the car's weapons cover right now, as a share. Arsenal adds it to its own. */
	static float CarArea(double Now) { return Now < AreaUntil ? Area : 0.f; }
	static inline float Area = 0.f;
	static inline double AreaUntil = 0;
	/** Flushes shared instanced burning-shorts flames across all Lighthouses once per frame. */
	static void FlushSharedShorts(ARoundGame& Round);
};
