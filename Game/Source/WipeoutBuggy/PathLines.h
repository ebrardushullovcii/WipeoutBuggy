#pragma once

#include "CoreMinimal.h"

/**
 * One honest line for each of a tower's two upgrade paths, shown under the path's name on the upgrade screen before you buy anything.
 * The lines are the rows of data/path_lines.csv. Each says what the path is for, never which one is better, and a line that names
 * an amount or a tier has the value behind it in its row: harness/path_lines_check.py fails when data/tower_stats.csv no longer fits.
 * Nothing here changes what a tower does.
 */
struct FPathLines
{
	/** The line for this path of this kind of tower. Empty without a row, and then the screen looks as it did before. */
	static FString Of(FName Tower, FName Path);
	/** How much lower the tiers of a path start when its line is shown, in the screen's pixels at 1080. */
	static float Room() { return bOn ? 28.f : 0.f; }

	// ---- the F1 page "Path lines"
	static inline bool bOn = true;
};
