#pragma once

#include "CoreMinimal.h"

/**
 * One place owns the engine settings that several features change.
 *
 * Fast mode, the speed switches, sun shadows and soft spots set some of the same console settings. Each used to remember what it
 * found when it was switched on and put that back when it was switched off. So the one switched off last put back another one's
 * value, and switching them in a mixed order left settings wrong for good: soft spots on, Fast mode on, soft spots off, Fast mode
 * off ended without any shadows.
 *
 * Here each of them only says what it wants, or that it wants nothing any more. This place keeps the player's own value of every
 * setting somebody wants, and works the setting out again whenever a wish changes:
 *   - nobody wants anything: the player's own value
 *   - one wish, or wishes that agree: that value
 *   - wishes that differ: the cheaper one, because cheaper is what each of these features is for. Where no value is the cheaper
 *     one (a way of doing things, such as the kind of smoothing), the owner that comes first in EOwner wins.
 * So the order of switching never matters, and everything off is the same as a fresh start.
 *
 *   -SettingsTest    switches them on and off in the orders that used to go wrong and says for each whether every setting came back
 *   F1, "Fast mode"  has a line that counts the settings held right now. Enter writes them to the log, with who wants what.
 *
 * To let another feature join: add it to EOwner and call Want and Drop. A setting two owners can disagree about needs a line in
 * PriceOf (SharedSettings.cpp), or the first owner wins.
 */
class FSharedSettings
{
public:
	/** Who can want something. Where no value is the cheaper one, the earlier owner wins. */
	enum class EOwner : uint8 { Phone, FastMode, SunShadows, SoftSpots, SpeedSwitches, Quality, LookOne, TsrPair, RaceFeel, PhoneCores, LowVram, Count };

	/** The owner wants this value for this setting, in place of what it wanted before. */
	static void Want(EOwner Owner, const TCHAR* Setting, const FString& Value);
	/** The owner wants nothing for this setting any more. */
	static void Drop(EOwner Owner, const TCHAR* Setting);
	/** The owner wants nothing at all any more. */
	static void DropAll(EOwner Owner);

	/**
	 * F1 lines that show and set one of these settings themselves use these two. They show the player's own value and not what a feature holds,
	 * or a value that look 1 put there would be saved as if the player had chosen it.
	 */
	static FString Own(const TCHAR* Setting, const TCHAR* Fallback);
	static void SetOwn(const TCHAR* Setting, const FString& Value);
	/** Did the player set this to something else than it came with, with SetOwn? Look 1 and the kept shadows then leave it alone. */
	static bool IsByHand(const TCHAR* Setting);

	/** While one of these lives, wishes are only noted. The settings are worked out once, when the last one ends. */
	struct FHold
	{
		FHold();
		~FHold();
		FHold(const FHold&) = delete;
		FHold& operator=(const FHold&) = delete;
	};

	/** How many settings somebody wants something for right now. */
	static int32 Held();
	/** For F1: the count, and who holds how many. */
	static FString Summary();
	/** Writes every held setting to the log: the player's own value, who wants what, and what it is set to. */
	static void Tell();
	/** Read live values after the scene has settled, including every setting held by a feature. */
	static void Picture(TMap<FString, FString>& Live, TMap<FString, FString>& Wanted);
};
