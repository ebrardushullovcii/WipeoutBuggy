#pragma once

#include "CoreMinimal.h"

class FTunePage;

/** The groups at the top of the F1 menu, in the order they stand there. More holds whatever fits nowhere, so no page can get lost. */
enum class ETuneGroup : uint8 { ByItself, Driving, Cars, Weapons, Towers, Surfers, Rounds, Maps, Modes, Picture, Tests, More };

/**
 * Finds the group for a page of the F1 menu, so a new page needs nothing. In this order:
 * 1. what the page says itself, with P.Group = ETuneGroup::Towers;
 * 2. a few old pages whose names say too little
 * 3. the game's tables: a page called like a tower, car, boss, weapon, map or race belongs to them
 * 4. words in the page's name, and then in the names of its lines
 */
class FTuneGroups
{
public:
	static const TCHAR* NameOf(ETuneGroup Group);
	static ETuneGroup Of(const FTunePage& Page);
	/** Small letters and single spaces only, so "drivers view" finds "Driver's view" and "drive in" finds "Drive-in". */
	static FString Plain(const FString& Text);
};
