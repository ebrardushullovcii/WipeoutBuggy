#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;

/** A normal-round offer, recomputed on confirmation. Either both parts of a merged tower go or neither does. */
struct FTowerSale
{
	ATowerActor* First = nullptr;
	ATowerActor* Second = nullptr;
	ATowerActor* Whole = nullptr;
	int32 Paid = 0;
	int32 Refund = 0;
	int32 Vault = 0;
	bool bGoal = false;
	bool bFree = false;

	static FTowerSale Quote(ARoundGame& Round, ATowerActor& Tower);
};
