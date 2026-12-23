#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;

/** Clamantha looks after the round's XP, so a few places in the round ask here. */
struct FClam
{
	/** What the F1 menu can change: interest, and how much fits into a vault, in percent of what her tier gives. */
	static inline float Interest = 100.f, Room = 100.f;
	/** Whether you may go below zero at all. */
	static inline bool bCredit = true;
	/** The move that the F1 menu plays, in the order of ClamAct.cpp, and how full she looks there: -1 as full as she is, 0 empty, up to 4. */
	static inline int32 Move = 0, Pile = -1;
	/** Names of her moves, for the F1 menu. */
	static TArray<FString> Moves();
	/** In this round: XP that would have vanished, interest on it, and what coupons saved. */
	static float Saved(const ARoundGame& Round);
	static float Earned(const ARoundGame& Round);

	/** She takes what is on the ground so many seconds before it vanishes. */
	static constexpr float Before = 6.f;
	/** For ARoundGame::MoveDrops: true when all of it is in a vault now. What doesn't fit stays in Xp. */
	static bool Takes(ARoundGame& Round, const FVector& At, float& Xp);
	/** What you can spend: your XP, and her credit on top as long as you aren't below zero already. */
	static int32 Purse(const ARoundGame& Round);
	/** What an upgrade of this tower costs with a coupon. For ATowerActor::Price. */
	static int32 Price(const ATowerActor& Tower, int32 Usual);
};
