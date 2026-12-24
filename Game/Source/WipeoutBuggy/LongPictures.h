#pragma once

#include "CoreMinimal.h"

/** Names every picture over 60 ms in the log, with what the game was doing in it. LongPictures.cpp says how. */
namespace LongPictures
{
	/** How many long pictures this level has had and the longest one's reason, as a line for the screen. */
	FString Told();
	/** On or off, from the F1 menu. It starts on in a speed test or with -LongPictures. */
	void Turn();
}
