#pragma once

#include "CoreMinimal.h"
#include "SharedSettings.h"

/**
 * Who finds out what is hidden behind something else: the graphics card alone, or Unreal, which asks the card and waits for the answer.
 *
 * Three settings that only work together, so nothing sets one of them alone:
 *   r.AllowOcclusionQueries          whether Unreal asks
 *   r.InstanceCulling.OcclusionCull  whether the card skips hidden things by itself
 *   r.GTSyncType                     1 keeps the threads in step. Without the questions nothing else does, and single pictures took up to 119 ms.
 *
 * The game comes with the card alone (DefaultEngine.ini). -HiddenTest proves that nothing vanishes, see docs/move-boxes.md.
 * In F1 it's "Who skips hidden things" on "Engine & picture", and the speed switch AskHidden for comparisons.
 */
struct FHiddenChoice
{
	/**
	 * The numbers are the ones in the saved F1 values, so they stay. Up to version 10 the game came with Ask, which was therefore never saved, 1 was
	 * the card alone without the third setting, and 2 was all three. Both of those mean the card alone now: 2 is more than the line has and counts as 1.
	 */
	enum EWho : int32 { Ask = 0, CardAlone = 1 };

	/** The player's own choice, not what Fast mode or a speed switch holds right now, or that would be saved as if the player had chosen it. */
	static int32 Get() { return FSharedSettings::Own(TEXT("r.AllowOcclusionQueries"), TEXT("0")).ToBool() ? Ask : CardAlone; }

	static void Set(int32 Who)
	{
		const bool bAsk = Who == Ask;
		FSharedSettings::SetOwn(TEXT("r.AllowOcclusionQueries"), bAsk ? TEXT("1") : TEXT("0"));
		FSharedSettings::SetOwn(TEXT("r.InstanceCulling.OcclusionCull"), bAsk ? TEXT("0") : TEXT("1"));
		FSharedSettings::SetOwn(TEXT("r.GTSyncType"), bAsk ? TEXT("0") : TEXT("1"));
	}
};
