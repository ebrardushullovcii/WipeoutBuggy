#pragma once

#include "CoreMinimal.h"

class UProfile;

/**
 * Nobody pays twice: what somebody has in one mode comes along to the others.
 * - A car or driver from Wipeout's garage is there in Survival too, without its upgrades.
 * - A car or driver at the top step in Survival becomes the player's in Wipeout and Races.
 * - Gnorman is found everywhere once he's found anywhere.
 * Strength never crosses. docs/four-modes.md says why.
 */
namespace Crossing
{
	/** From the profile, every time it's loaded or saved: what's owned there. */
	void Hear(const UProfile& Me);
	/** In the garage of the main game. Kind is Car, Driver or Tower. */
	bool Owns(FName Kind, FName Name);
	/** Looks at the other modes and gives what has come from there. Says so with a sign. True when something did. */
	bool Settle(UProfile& Me);
}
