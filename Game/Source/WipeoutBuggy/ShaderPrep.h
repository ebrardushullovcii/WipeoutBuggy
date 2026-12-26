#pragma once

#include "CoreMinimal.h"

namespace Sign { class FPainter; }
class UObject;
class UWorld;

/**
 * A computer that never ran the game has to build its shaders first, and so does every computer after a new graphics driver.
 * Unreal starts that when a thing is put into the level, and leaves the thing out of the picture until its shaders are done. So on a new
 * PC towers, items and people would show up late. This asks for the shaders of everything a round has loaded, and keeps
 * the loading screen up until the graphics card has them all, but never longer than MostSeconds.
 * Later the driver has them all, and it takes moments. In the editor's game Unreal prepares nothing, so there it never waits.
 */
class FShaderPrep
{
public:
	/** From the F1 menu. */
	static inline bool bOn = true, bCrowd = false;
	static inline float MostSeconds = 45.f;
	/** The last wait: how long it took, the most shaders that were waiting at once, and how many were still on their way when it ended. */
	static inline float LastSeconds = 0.f;
	static inline int32 LastMost = 0, LastLeft = 0;

	/** These were loaded and can show up later. Their models' shaders are asked for a few per picture, each model once per level. */
	static void Want(const TArray<UObject*>& Loaded);
	/** Models still to ask for, and shaders that are being built. */
	static int32 Left();
	/** Shaders that held up a picture by over 20 ms since the last wait ended. */
	static int32 Late();

	/** A loading screen is in front of the world from now on, so all of the computer may work on it. */
	void Begin();
	/** Once per picture. True while the loading screen has to stay. */
	bool Step(const FString& Where);
	bool IsUp() const { return bUp; }

	/** The same for a race, which has no loading screen of its own: true while its flight over the grid and its countdown have to wait. Counts pictures, so ask once in each. */
	static bool StepRace(const UWorld* World);
	/** A loading screen is waiting for them right now. */
	static bool Waits();
	/** What the last StepRace said. */
	static bool HoldsRace();
	/** Another level: whoever waited before is gone. */
	static void Drop();
	/** What the loading screen says about it, once it has waited a moment. */
	static void Paint(const Sign::FPainter& P, FVector2f Middle);

private:
	bool bUp = false;
	double Began = 0.0;
	int32 Quiet = 0;
};
