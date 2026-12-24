#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Brings what a race only asks for when it's first used, like the seagull, before the race starts. RaceArt.cpp says how.
 * It keeps its own load handles and needs nothing of the round's loading, which lets go of its things when a race opens.
 */
namespace RaceArt
{
	/** How many files this race has stopped and waited for since its start signal, as a line for the screen. */
	FString Waited(UWorld* World);
	/** Writes their names into the log. */
	void TellWaited(UWorld* World);
}
