#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/**
 * Two computers, one game. Whatever somebody has on one of them is there on the other, and nothing is ever lost on the way.
 *
 * The save itself never goes to the cloud. Every computer writes one letter that only it writes: a copy of its save. The store carries the letters around (Stores.h),
 * and every computer reads those of the others when the game starts and on the title, and adds what it doesn't have yet. So there is never one file that two computers
 * fight over, it doesn't matter in which order letters arrive, and a letter that is old, late or read twice changes nothing.
 *
 * How two saves become one, see Join() in the .cpp:
 * - What somebody has (cars, maps, drivers, races won, stickers, stars) is there if either has it. Levels and records are the better of the two.
 * - What adds up (rounds, surfers, flips) is kept per computer, so the sum is right however often they meet.
 * - Garage points are all points ever earned on every computer, less what everything in the garage costs. An upgrade that both have bought is only paid once.
 * - What belongs to one computer stays there: the last choice, the settings, and a round that waits.
 *
 * Starting fresh begins a new era. Letters from before it are ignored, or they would bring everything back. Another computer asks before it follows.
 */
class FCloudSaves
{
public:
	static FCloudSaves& Get();
	/** From the F1 menu and the game's page. */
	static inline bool bWanted = true;
	/** There is a store with a cloud, and somebody wants it. Without it not one byte of any save changes. */
	bool IsOn();
	/** The player's own question has to be answered, see Accept(). */
	/** Which fresh start there is to ask about, 0 for none. */
	int32 Asks() const { return AskedEra; }

	/**
	 * Another mode with a save of its own. Write gives what goes into this computer's letter, or nothing. Read gets the same from another computer, as often as it likes to come,
	 * and adds what isn't there yet. Nothing may get lost in it and nothing may count twice: take the better one, or keep a share for each Device(), as Merge() does.
	 */
	static void Provide(FName Mode, TFunction<TSharedPtr<FJsonObject>()> Write, TFunction<void(const FJsonObject&)> Read);

	// ---- for UProfile
	/** Adds what the letters of the others have. True when that changed something. */
	bool Join(const TSharedRef<FJsonObject>& Profile);
	/** Writes this computer's letter, if it says something new. */
	void Post(const TSharedRef<FJsonObject>& Profile);
	void StartOver(const FJsonObject& Old, FJsonObject& New);
	static int32 PlayedElsewhere(const FJsonObject& Profile);

	/** Another computer has started fresh. Yes: do the same here, a copy stays in the save folder. No: this one goes its own way and is never asked again. */
	void Accept(bool bYes);
	/** Something came in since the last Join. */
	bool HasNews();

	/** For the title: "Another computer has a newer version". */
	FString Notice;
	/** For the page: what the cloud is doing. */
	FString Says();
	/** When this computer's letter was last written, and how many others there are. */
	int32 Others = 0;
	double PostedAt = -1.;
	bool bFailed = false;
	/** How often this save has started fresh, plus one. */
	int32 Era() const { return EraNow; }
	/** This computer, as the others know it. Nothing in it says whose it is. */
	const FString& Device();
	/** For tests: another computer with the same program. */
	void Forget();

	// ---- the rules, on their own. Mine and Theirs are profiles, and Me is the computer that Mine is on
	static bool Merge(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Me);
	/** Writes down which part of every sum is this computer's own. */
	static void Stamp(FJsonObject& Mine, const FString& Me);
	static int32 EraOf(const FJsonObject& Profile);
	/** Nothing was ever played with it. */
	static bool IsEmpty(const FJsonObject& Profile);

private:
	void ReadDevice();
	void KeepDevice();
	FString Id, LastPosted, Machine;
	int32 RefusedEra = 0, AskedEra = 0, NextEra = 0, SeenNews = 0, EraNow = 1;
};
