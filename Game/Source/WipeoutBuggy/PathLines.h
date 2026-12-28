#pragma once

#include "CoreMinimal.h"

/**
 * One honest line for each of a tower's two upgrade paths, shown beside the path's name on the upgrade screen before you buy anything.
 * The lines are the rows of data/path_lines.csv. Each says what the path is for, never which one is better, and a line that names
 * an amount or a tier has the value behind it in its row: harness/path_lines_check.py fails when data/tower_stats.csv no longer fits.
 * Nothing here changes what a tower does.
 */
struct FPathLines
{
	/** The line for this path of this kind of tower. Empty without a row, and then the few words from TowerLooks.inl stand there. */
	static FString Of(FName Tower, FName Path);
	/** Turn BeachPatrol into Beach patrol in every build panel. */
	static FString DisplayName(FName Path);

	// ---- the F1 page "Path lines"
	static inline bool bOn = true;
	/** How large the lines are, in the screen's pixels at 1080. One that needs more than two rows at this size gets smaller by itself. */
	static inline float Size = 28.f;
};
