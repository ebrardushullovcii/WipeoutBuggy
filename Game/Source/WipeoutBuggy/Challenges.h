#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class UProfile;

/**
 * The funny challenges that bring new drivers. Watches a round that was started from the menu, and remembers what counts in the profile.
 * How many of something a driver wants, the words for it and the map that brings it are in data/unlocks.csv.
 */
class FChallenges
{
public:
	/** Every frame. Dt is game time, 0 while the world stands still. */
	void Watch(ARoundGame& Round, UProfile& Me, float Dt);

	/** Something to show while driving. */
	struct FNote { FName Driver; FString Text; float Age = 0.f; bool bNew = false; };
	TArray<FNote> Notes;

	/** Everyone, in the order of the driver page and of their entrance sounds. */
	static const TArray<FName>& Everyone();
	static float Need(FName Driver);
	/** What to do, from the data. */
	static FString Text(FName Driver);
	/** Every map brings three challenges. Until it's open, nobody knows about them. */
	static bool IsKnown(FName Driver, const UProfile& Me);
	/** The map that brings it, in the words of data/maps.csv. */
	static FString MapOf(FName Driver);
	static FName MapFor(FName Driver);
	/** "7 of 10", or nothing when it either happens or doesn't. */
	static FString Progress(FName Driver, const UProfile& Me);
	/** The driver's sticker. The small one is a close-up for the HUD, the worried one is for a car that is nearly broken. */
	static FString Icon(FName Driver, bool bSmall = false, bool bWorried = false);
	/** The full picture on the beach. */
	static FString Photo(FName Driver);

private:
	friend class AMenuTest;
	/** This far in this round, or in total. Unlocks the driver when it's enough. */
	void Count(UProfile& Me, FName Driver, float To, const FString& Say = FString());
	void Say(FName Driver, const FString& Text, bool bNew = false);

	int32 Serial = -1, Wave = 0, Towers = 0, Paid = 0, Free = 0;
	bool bIdle = false, bFighting = false, bOver = false, bWet = false;
	float Dry = 0.f, Unsaved = 0.f, SinceCount = 0.f;
	int32 Drops = 0, Knights = 0, Landings = 0, Beat = 0, Rammed = 0;
	float SinceLanding = 100.f;
	int32 Dips = 0;
};
