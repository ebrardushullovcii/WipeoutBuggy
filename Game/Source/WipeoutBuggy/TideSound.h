#pragma once

#include "CoreMinimal.h"

class USoundBoard;

/** What Tower Defense sounds like. All choices of sounds for the mode belong in TideSound.cpp, so the board only says what happened. */
struct FTideSound
{
	/** The island level's own sound board: how many of a sound at once, how close together and how different each time come from sounds.csv, as in a round. Null in the browser and on the page for the modes. */
	static inline USoundBoard* Ears = nullptr;
	/** Every sound this mode plays, by its name in sounds.csv, to have them here before the first wave. */
	static const TSet<FName>& Used();
	/** F1: how loud what the island does is. */
	static inline float Islands = 1.f;
};
