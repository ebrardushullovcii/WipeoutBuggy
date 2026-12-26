#pragma once

#include "CoreMinimal.h"
#include "ShaderPrep.h"

/**
 * The first pictures of a level take long, because everything that was loaded goes to the graphics card at once.
 * This says how long the loading screen stays up in front of them. The menus own one: see SMenuScreens::Watch.
 */
struct FSettle
{
	/** The pictures run smoothly first, then the loading screen goes. Off: it goes right away, as before. */
	static inline bool bOn = true;
	/** So long in a row no picture may take longer than SlowMs, and after Most seconds it goes anyway. */
	static inline float SmoothFor = 0.5f, Most = 2.f, SlowMs = 33.f;
	/** The last time: how long it stayed, how many slow pictures it hid and the longest of them. */
	static inline float LastSeconds = 0.f, LastLongest = 0.f;
	static inline int32 LastSlow = 0;

	/** Tests start exactly when they always did, and without pictures there is nothing to hide. -Settle on the command line says that somebody plays. */
	static bool HasPlayer();
	/** From the picture that is being made now on. Does nothing without a player. In front of the world it waits for the shaders first, in front of a menu they come while somebody reads it. */
	void Begin(bool bWorld);
	/** Once per picture. True in the picture in which the wait is over. */
	bool Step(const FString& Where);
	bool IsUp() const { return bUp; }

private:
	bool bUp = false;
	FShaderPrep Shaders;
	double Began = 0.0, Last = 0.0, SmoothSince = 0.0;
	int32 Slow = 0, Seen = 0;
	double Longest = 0.0;
};
