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
	/** In a race: this much more of the picture's size, in percent, and models keep their details this many times as far. */
	static inline float RaceDots = 0.f, RaceFar = 1.f;
	/**
	 * In a race: up to which slant the ground stays sharp, 8 is 8:1. 0 leaves it to the player's sharpness, which has 4 on Best picture.
	 * The camera is less than half as high as in a round: the road 20 m ahead lies at 9:1 and at 50 m at 18:1, in place of 4:1 and 8:1.
	 */
	static inline int32 RaceFlat = 0;
	/** In a race: how small on the picture a thing may be and still throw a shadow, in percent. 0 leaves it at the phone's 3. */
	static inline float RaceTiny = 0.f;
	/** In a race: the cleverer enlarging, 1 SGSR or 2 FSR, see SharpUpscalePage.h. 0 leaves it as it is set there. */
	static inline int32 RaceSharp = 0;
	/** In a race: how much the road streaks past, 1 is as long as the PC's motion blur about. Only what lies lower than the wheels, see SharpUpscale.cpp. Never in calm mode. */
	static inline float RaceRoad = 0.f;
	/** Asks for the sharpness of slanted ground that counts right now. */
	static void Flat();
	/** Called four times a second. */
	static void Update(const ABuggyPawn* Car);
	static void Start();
};
