#pragma once

#include "CoreMinimal.h"

/**
 * What the player decides about the picture on a phone: each name has a few steps, from the lightest to the richest, and a new step counts right away.
 * It is the most a phone draws. When it gets warm PhoneHeat.h may still go below it.
 *
 *   pic_sharp     Low, Medium, High, Full       how many dots the world is drawn with, and how sharp the ground stays far away
 *   pic_far       Near, Medium, Far, Very far   how far away models, surfers and towers keep their details
 *   pic_plants    Few, Some, Many               how far away plants show, and how detailed they are
 *   pic_shadows   Off, Near, Far                how far the sun throws real shadows
 *   pic_effects   Few, Normal, Many             foam, dust and sparks
 *   pic_crowd     Fewer, Normal, More           surfers at the same time
 *   pic_blur      Off, A little, Full           the streaks at the edges while boosting. A phone has no real blur
 *   pic_road      Off, A little, Full           the road close to the car streaks past in a race. Off in every preset until its watts are measured
 *   pic_boost     Off, On                       models and textures keep their details while boosting
 */
struct FPhonePicture
{
	static void Set(FName Key, int32 Step);
	static int32 Get(FName Key);
	/** How many steps a name has. 0 for a name there is none of. */
	static int32 Steps(FName Key);
	/** 0 saves battery, 1 is balanced, 2 is the best picture. Every name and its step. */
	static TMap<FName, int32> Preset(int32 Which);

	/** What the steps mean for PhoneHeat.h: the size of the picture in percent, the reach of real shadows in metres, and the most specks and surfers. */
	static float Dots();
	static float Shadows();
	static int32 Specks();
	static int32 Surfers();
	/** High and Full may smooth over several pictures, if FPhoneHeat::bSmoothClouds is on. */
	static bool Smooth();

	/** -PhonePic=pic_far:0,pic_sharp:3 for tests. With that or -PhoneWant the saved settings don't count, or every test would show whatever this computer had picked last. */
	static void FromCommandLine();
	/** A warm phone keeps less detail in the distance and fewer plants than the player picked, until it has cooled down. */
	static void Warm(bool bIs);
	/** Writes everything once more, for a level that has just opened. */
	static void Apply();
};
