#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Brings what a race only asks for when it's first used, like the seagull, before the race starts. RaceArt.cpp says how.
 * It keeps its own load handles and needs nothing of the round's loading, which lets go of its things when a race opens.
 */
namespace RaceArt
{
	/** Whether a set of props brings this piece to a level without a round. False for what only the tower game's finale shows, on a race's level. */
	bool Brings(const UWorld* World, const TCHAR* File, FName Piece);
	/** How long the last start signal waited for files that were still arriving, as a line for the screen. */
	FString WaitedAtStart(UWorld* World);
	/** How many files this race has stopped and waited for since its start signal, as a line for the screen. */
	FString Waited(UWorld* World);
	/** Writes their names into the log. */
	void TellWaited(UWorld* World);
}
