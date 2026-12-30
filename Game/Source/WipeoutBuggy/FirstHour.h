#pragma once

#include "CoreMinimal.h"

/**
 * A gentler first hour for somebody new: the tutorial is offered once, new things are spread over the rounds instead of in bursts, and a tip says that Easy is one click away.
 * One switch for all of it, FirstHour in data/rules.csv or the F1 page "First hour". It only ever counts for a save that was empty while the switch was on.
 * Every other save plays exactly as it always did, whatever the switch says. See docs/first-hour.md.
 */
struct FFirstHour
{
	/** The switch. With it off, nothing in here does anything. */
	static bool On();
	/** The list of waves of the tutorial, in data/waves.csv and data/wave_scaling.csv. A round saved before it was called that has the same name in its file. */
	static FName Waves() { return "First"; }
	/** At most so many new towers and tower spots after one round. What's left comes after the next rounds. */
	static int32 MostPerRound();
	/** Whether a race that opens is one of them. It's never held back either way, because it's the way to the next map. */
	static bool RaceCounts();
	/** The first so many rounds bring something new even when nothing was earned, so also after a loss. */
	static int32 GiftRounds();
	/** Garage points every new start gets once: when the tutorial ends in any way, when it's skipped, or with the first whole round. */
	static int32 StartPoints();
	/** After so many whole rounds lost in a row on Medium or Hard, a new start that never won is told that Easy is one click away. 0 never says it. */
	static int32 TipAfter();
	/** That tip comes at most so many times in one save. */
	static int32 MostTips();
	/** What that tip says. It has to be true after a loss on Medium and on Hard: a test holds it against data/difficulties.csv. */
	static FString TipText();
	/** After a lost round with several weapons and none near its last level, a save that never won is told once to finish one first. */
	static bool FinishTip();
	static FString FinishText();

	// ---- from the F1 menu. Below zero means: what data/rules.csv says
	static inline int32 AskedOn = -1, AskedMost = -1, AskedGifts = -1, AskedPoints = -1, AskedRace = -1, AskedTipAfter = -1, AskedTips = -1, AskedFinish = -1;
	/** The round that is about to start is the tutorial. Only SMenuScreens::StartTutorial sets it, and it lives on while another map's level closes. */
	static inline bool bTutorialNext = false;
	/** F1: Play on the title offers the tutorial once more, on any save. */
	static inline bool bOfferNext = false;
	/** F1: try the first win's route through the garage again without another payout. */
	static inline bool bPreviewTutorialWin = false;
	/** F1: the next lost round shows the tip about Easy, whoever plays and whatever the switch says. It isn't counted. */
	static inline bool bTipNext = false;
	/** F1: the next lost round where it's true shows the tip about one weapon, whoever plays. It isn't counted. */
	static inline bool bFinishNext = false;
};
