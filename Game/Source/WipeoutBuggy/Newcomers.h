#pragma once

#include "CoreMinimal.h"
#include "GameData.h"

class ARoundGame;

/**
 * What tells somebody new about things that show up for the first time: a line about an enemy the save has never met, the word "Chest" on the first arrows,
 * and in the garage where hats come from. The lines are in data/enemy_tips.csv, and those of bosses in data/boss_tips.csv.
 * What the save has seen is in Newcomers.json beside the profile. Nothing here changes what anybody does.
 */
class FNewcomers
{
public:
	/** The line about this enemy or boss. Empty without one. */
	static const FString& Tip(FName Enemy);
	static bool Met(FName Enemy);
	static void Meet(FName Enemy);
	static int32 HowManyMet();
	/** For a fresh start and for the F1 menu. */
	static void ForgetAll();

	/** The next chest is one of the first few, so its arrow says what it is. */
	static bool NamesChests();
	static void OpenedChest();
	/** Use the space on the first cards to say what stays. */
	static bool FirstPick(const ARoundGame& Round);
	static bool FirstMerge(const ARoundGame& Round);
	static void AnsweredMerge(const ARoundGame& Round);
	static inline bool bPreviewCards = false;

	/** The car's own weapon that wants a word right now, or nobody: the lightning link when its first wire holds on to a tower. Many took it for something the tower does. */
	FName Weapon(const ARoundGame& Round);
	/** Its name is in the weapons table. This is what the sign says under it. */
	static const TCHAR* WeaponTip() { return TEXT("Your weapon shocks surfers between your car and nearby towers."); }
	static bool KnowsWeapon(FName Which);

	/** Who the sign is about right now, or nobody. In waits for this wave, and in its first seconds after the wave's own sign is gone. */
	FName Now(const ARoundGame& Round, const FWaveInfo& Wave, double Time);

	// ---- the F1 page "First hour"
	static inline bool bLines = true, bChests = true, bHats = true, bWeapons = true;
	/** F1: the lightning link says its line at the next wire, whether the save knows it or not. */
	static inline bool bWeaponNext = false;
	/** F1: the next enemy of the list gets his line right away, whether he was met or not. */
	static void ShowNext() { bShowNext = true; }

private:
	/** How long each line stays once the wave has started, and how many come in one wave. Whoever is left over gets his with the next wave he is in. */
	static constexpr float After = 3.1f, Stays = 7.f;
	static constexpr int32 Most = 2;
	static inline bool bShowNext = false;
	TArray<FName, TInlineAllocator<Most>> New;
	int32 OfWave = -1, OfRound = -1, Example = -1;
	double ShowUntil = 0.;
	double WeaponFrom = -1.;
	int32 WeaponRound = -1;
};
