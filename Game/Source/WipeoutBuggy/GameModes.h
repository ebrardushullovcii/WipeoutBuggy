#pragma once

#include "CoreMinimal.h"

class UWorld;

/** Another way to play besides the usual rounds and races, a line of data/modes.csv. */
struct FModeInfo
{
	FName Name;
	/** What the menu says. */
	FString Title, Line;
	/** The level in /Game/Maps it plays in. None for a mode that needs no level of its own. */
	FName Level;
	/** Off: the menu leaves it out, unless F1 shows unfinished modes. */
	bool bReady = false;
};

/**
 * The other ways to play. The menu asks Shown() what to offer and calls Start(). It doesn't know any mode itself:
 * each one says how it starts, with one static line in its own file, for example
 *   static FGameModes::FStarter Mine("RoadTrip", [](UWorld* World) { return FRoadTrip::Begin(World); });
 * The usual rounds are no mode in this sense, and nothing in here touches them.
 */
struct FGameModes
{
	/** Gets the mode going and says whether that worked. */
	using FStart = TFunction<bool(UWorld*)>;
	struct FStarter { FStarter(FName Mode, FStart Start); };

	/** Every mode of the table, in its order. Empty when there is no table. */
	static const TArray<FModeInfo>& All();
	/** Null for a name the table doesn't have. */
	static const FModeInfo* Find(FName Mode);
	/** What the menu offers now: ready ones, or all with the F1 switch, and only those whose code is there. */
	static TArray<const FModeInfo*> Shown();
	/** False if there is no such mode, if nobody has said how it starts, or if it can't start here. Then nothing has changed. */
	static bool Start(UWorld* World, FName Mode);

	/** F1: the menu also offers modes that aren't finished. */
	static inline bool bShowUnfinished = false;
	/** The menu has it, so F1 shows its pages too. */
	static bool InMenu(FName Mode) { const FModeInfo* M = Find(Mode); return M && (M->bReady || bShowUnfinished); }
};
