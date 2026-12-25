#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * -LevelChangeTest: goes from a round into every race and checks that nothing of the round comes along.
 *
 * First it visits every race without having played, and notes the values of every car there. Then it plays a piece of a round with
 * every merged weapon before each race, sets everything the weapons can tell the rest of the game, and compares.
 * The log says "LevelChange: ok" or "LevelChange: WRONG" for each check, and ends with a line that counts them. See docs/how-to-run.md.
 */
struct FLevelChangeTest
{
	static void Start(UWorld* World);
};
