#pragma once

#include "CoreMinimal.h"

/**
 * Writes what a player would hear into a WAV: music, effects, engine and voices, mixed by the game itself at its normal volume.
 * -SoundFile=<file.wav>, next to any test or a normal start, also in the packed game and without a window.
 * -SoundFrom=<seconds> of play before it begins (default 5), -SoundSeconds=<seconds> it lasts (default 15), -SoundQuit closes the game when the file is there.
 * Nothing comes out of the speakers, and it needs none: Unreal renders the sound for the file only, one frame's worth per frame. So the computer may be slower or faster than real time.
 * Beside the WAV, <file>.json says how long and how loud it is and which sounds began in it.
 */
struct FSoundFile
{
	/** Before the engine opens its sound, which it does once and for good. */
	static void Begin();
	/** Includes the lead-in before SoundFrom. */
	static bool IsCapturing();
	/** What gaps between sounds are measured with. While a file is made, that's the game's time, because a test runs faster or slower than the clock on the wall. */
	static double Clock();
};
