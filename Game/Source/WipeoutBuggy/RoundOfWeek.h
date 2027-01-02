#pragma once

#include "CoreMinimal.h"
#include "Profile.h"

class ARoundGame;

/**
 * Wipeout's round of the week: one map, one car, one driver and a few towers, the same for everybody from Monday to Sunday.
 * All of it is lent out, and nothing that was bought comes along, so it doesn't matter who has played for how long. It pays like any other round.
 */
namespace RoundOfWeek
{
	/** Weeks since 1970, from Monday to Sunday. The same as Survival's. */
	int32 Week();
	FMenuPick Pick(int32 Which = -1);
	/** The week this round belongs to: this one, or last week's when it was still going at midnight. -1 for any other round. */
	int32 WeekOf(const ARoundGame& Round);
	/** Whether it's one of those. Also after it has waited in a file. */
	bool Is(const ARoundGame& Round);
	bool Done();
	/** Most waves held this week, and how many of these rounds were won so far. */
	int32 BestWave();
	int32 Won();
	void Ended(const ARoundGame& Round, const FRoundResult& How);
	/** The next round that begins is this one, like FFirstHour::bTutorialNext. */
	inline bool bNext = false;
	/** F1: another week than this one. Then it counts for nothing. */
	inline int32 Later = 0;
}
