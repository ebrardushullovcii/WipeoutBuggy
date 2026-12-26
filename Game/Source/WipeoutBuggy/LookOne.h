#pragma once

#include "CoreMinimal.h"

/**
 * Look 1: nearly the same picture for less of the graphics card's time, in one go. Measured on the owner's PC in the three heaviest scenes:
 * 144 instead of 120 FPS, and 108 instead of 94 in the slowest 1 %. What it changes to see: softer, smoother edges of shadows.
 *
 *   - sun shadows that keep what stands still, with hidden simple models that cast for the scenery, and finer ones far away (KeptDetail 1)
 *   - Nanite shares shading between similar pixels, and reads back less
 *   - the graphics card's own depth picture says what's hidden
 *   - dark corners in one step in place of two
 *
 * The owner chose it on 25 December as a part of Ultra. Since the 26th it's in every quality, because High without it was slower than Ultra with it.
 * Below Ultra its shadows reach less far, in fewer and smaller maps (FSunShadows::ProfileFor). Fast mode has its own.
 * What the player set to something else in F1 stays that way, and the lines for each of these keep showing the player's own choice, not this one's.
 *
 *   F1 > Light & shadows, first line. -SpeedOn=LookOne=1 is off. =2 is on too, also when the game comes without it.
 *   LookOne=False under [WipeoutBuggy.Picture] in DefaultGame.ini lets the game come without it.
 */
class FLookOne
{
public:
	enum class EWay : uint8 { AsItComes, Off, Always };
	static void Set(EWay New);
	static EWay Way();
	/** What each way is called in F1. */
	static TArray<FString> Names();
	/** Looks at the picture quality, Fast mode and what the player set by hand, and says what it wants. Happens by itself in every picture. */
	static void Refresh();
	/** For F1: what of it counts right now. */
	static FString Summary();
};
