#pragma once

#include "CoreMinimal.h"

/** Names every picture over 60 ms in the log, with what the game was doing in it. LongPictures.cpp says how. */
namespace LongPictures
{
	/** How many long pictures this level has had and the longest one's reason, as a line for the screen. */
	FString Told();
	/** On or off, from the F1 menu. It starts on in a speed test or with -LongPictures. */
	void Turn();
	/** Makes long pictures on purpose, to feel what the game does with them: 0 none, 1 one every five seconds, 2 one every second. It starts at none every time. */
	int32 Practice();
	void SetPractice(int32 Way);
}
