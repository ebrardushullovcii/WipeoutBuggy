#pragma once

#include "CoreMinimal.h"

/**
 * What the weapons tell the rest of the game: the moon's gravity, the second place to fire from, the towers that are plugged together and so on.
 * These values belong to no level, so they have to be taken back when one ends. Every level does that when it starts, race or round,
 * and so does every new round. A new one of this kind gets its line in both functions here.
 */
struct FWeaponTells
{
	static void Clear();
	/** What is still set, in words, for the tests. Empty if nothing is. */
	static FString Left();
};
