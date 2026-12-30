#pragma once

#include "CoreMinimal.h"
#include "GameSettings.h"

class ARoundGame;
struct FMenuPick;

/**
 * The tutorial: five short waves on the coast, started from the title and never by a map. Its waves are the First rows of data/waves.csv.
 * All words that belong to it are in Tutorial.cpp, so a change of the rules only has to be told there.
 * What it pays, and that everybody gets that, is in Profile.cpp. See docs/first-hour.md.
 */
class FTutorial
{
public:
	/** One line while driving, and only while it helps. In the order of their texts in Tutorial.cpp. */
	enum class ETip : uint8 { None, Repair, Fight, Chest, Build, Upgrade, Boost, Flip, Goal, Last, Start, Count };

	/** This round is the tutorial. */
	static bool Is(const ARoundGame* Round);
	/** Always the same car, driver, difficulty and towers. The player's own picks stay as they are. */
	static FMenuPick Pick();
	/** How many waves it has. */
	static int32 Waves();

	// ---- words
	static const TCHAR* Text(ETip Tip);
	/** The button a tip is about. False when it's about none. */
	static bool Button(ETip Tip, EAct& Out);
	static FString OfferTitle();
	/** Points and Gift: what comes either way. 0 and empty when this save has had it. */
	static FString OfferText(int32 Points, const FString& Gift);
	/** What stays when somebody leaves it. */
	static FString Keeps(int32 Points, const FString& Gift);

	/** The tip for right now. Time is in seconds and only runs while the sign can be seen. */
	ETip Now(const ARoundGame& Round, double Time);

	// ---- the F1 page "First hour"
	static inline bool bTips = true;
	/** The next tip of the list for eight seconds, in any round. */
	static void ShowNext() { bShowNext = true; }

private:
	/** What helps most, leaving out what was said long enough. */
	ETip Wanted(const ARoundGame& Round) const;
	static float Longest(ETip Tip);
	static inline bool bShowNext = false;
	float Told[int32(ETip::Count)] = {};
	int32 OfRound = -1, Example = 0;
	double Last = -1., Since = 0., ShowUntil = 0.;
	ETip Up = ETip::None;
	bool bBoosted = false;
};
