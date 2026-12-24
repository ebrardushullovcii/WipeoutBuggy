#pragma once

#include "CoreMinimal.h"

class ARoundGame;

/**
 * What the towers of a round cost the graphics card, counted: how many of their parts are shown right now, and how many different ones.
 * Parts that are alike can be drawn together, different ones can't. So the more kinds of towers a player brings, the more draw orders a full map takes.
 * Most parts stand in the groups that all towers share (FTowerArt). There, "different" is the number of groups with something in them.
 * The F1 page Round shows it, and -MenuTest=spots writes it into the log for four and for eight kinds.
 */
struct FTowerCount
{
	int32 Towers = 0, Kinds = 0, Shown = 0, Different = 0;
	static FTowerCount Of(const ARoundGame& Round);
	FString Text() const { return FString::Printf(TEXT("%d towers of %d kinds show %d parts, %d of them different"), Towers, Kinds, Shown, Different); }
};
