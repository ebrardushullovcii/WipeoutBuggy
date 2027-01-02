#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;

/**
 * Keeps models and textures on a phone as detailed while boosting as just before.
 * A boost opens the view from 107 to 132 degrees. Unreal counts that twice: everything gets smaller on the picture, and on top of that it switches to simpler models sooner in a wide view.
 * So a tree lost its leaves half as far away as before, and a third as far as in a view of 90 degrees, at the very moment the player looks ahead the most.
 * Here the distance at which a model gets simpler is the one of a view of 90 degrees, however wide it opens. Textures are fetched for that view too, all race long, so they are there when the boost begins.
 *
 * The smoothing over several pictures stays out of races too, see PhoneHeat.cpp.
 *
 * Only on an iPhone, or on a PC with -PhoneHeat. -PhoneKeep=0 leaves it out, to compare.
 */
struct FPhoneDetail
{
	static inline bool bKeep = true;
	/** The player is in a race right now. */
	static inline bool bRaces = false;
	/** How strong the streaks at the edges of the picture are, compared with the PC. They cover a small screen more. */
	static inline float Lines = 0.5f;
	/** A race draws less than a round. So neither the minutes driven before it nor a phone that is only warm make its picture poorer. A hot one still does. */
	static inline bool bRaceFresh = true;
	/** Called four times a second. */
	static void Update(const ABuggyPawn* Car);
	static void Start();
};
