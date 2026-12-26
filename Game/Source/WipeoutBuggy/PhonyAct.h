#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
class FMergedAct;

/**
 * Big Phony, the decoy tower who fools surfers and throws Nana's Handbag into the thickest crowd near him.
 * Follows docs/big-phony.md. All F1 menu controls live here so PhonyPage.cpp can show and reset them.
 */
struct FPhony
{
	static inline bool bRoadPremiere = true;
	// ---- F1 menu tuning (saved by TunePanel, resettable per line)
	/** 0 = by his tier, 1 = purse, 2 = smaller handbag, 3 = big handbag. */
	static inline int32 WhichBag = 0;
	/** Seconds between bags, throw reach (m), bag pull radius (m), max seconds on ground, smallest crowd. */
	static inline float BagEvery = 25.f, BagReach = 75.f, BagPull = 20.f, BagSeconds = 12.f;
	static inline int32 BagLeast = 4;
	/** Percent of table values for room at the bag and health of the bag. */
	static inline float BagRoom = 100.f, BagHealth = 100.f;
	/** Only one bag on the whole map at once. */
	static inline bool bOnlyOneBag = false;
	/** Car hunters fall for him/bags: 0 = never, 1 = from Superstar 4 (plus chased-car throws), 2 = always. */
	static inline int32 CarHunters = 1;
	/** How far he fools surfers himself (base m; Superstar 1 adds +20 m on top), and rest seconds before fooled again. */
	static inline float LureRange = 75.f, RestSeconds = 12.f;
	/** Show debug rings for his reach and his bags' pull radius. */
	static inline bool bShowReach = false;
	/** Flight tuning from art/road-items/README.md: flight seconds, arch height (%), somersaults. */
	static inline float FlightSeconds = 1.6f, FlightArch = 100.f;
	static inline int32 Somersaults = 2;

	/** For F1 move preview and action stats. */
	static inline int32 TryMove = 0;
	static inline int32 BagsThrown = 0, SurfersBagged = 0, RocketsLanded = 0;

	/** Names of his moves for the F1 preview dropdown. */
	static TArray<FString> MoveNames();
	/** Ask the closest Big Phony in this round to do something ("Throw", "ThrowChased", "Premiere", "Rocket", "Topple", "Move"). */
	static FString Ask(ARoundGame& Round, FName What);

	/** Called by FMergedAct for the four merged towers that contain Big Phony (Dunk Tank, Wacky Walter, Free Samples, Bug Zapper). */
	static void MergedTick(FMergedAct& Merged, float Dt);
	static void MergedStop(FMergedAct& Merged, bool bRemoveBags = true);
};
