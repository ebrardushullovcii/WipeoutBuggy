#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class FPropArt;
class UWorld;
struct FSoftObjectPath;

/**
 * Loads what this round can show, and only that, while the round is already running: the towers that were picked and what they can merge into, this map's looks and things, this car's.
 * It comes in the background, the nearest needs first, and is let go when the next round has its own. Whatever isn't here when somebody wants it is still loaded on the spot, so nothing can be missing.
 */
class FRoundArt
{
public:
	/** The round knows its towers, map and car. Everything for it starts to come. */
	static void Start(ARoundGame& Round);
	/** Tower defense has a round that never begins (bStage), so nobody calls Start for it. Everything its matches can show comes in the background while the player still picks an island: these things first, then the crowd. */
	static void Stage(ARoundGame& Round, const TArray<FString>& Things);
	/** This can come next in tower defense, so it loads in the background. Asking again costs nothing. */
	static void Ahead(const ARoundGame& Round, const TArray<FString>& Things);
	/** Everyone who can walk around on this map, all at once instead of one after the other. Waits for them. */
	static void FetchCrowd(FName Map);
	/** Starts loading this map's crowd meshes asynchronously in the background without waiting. */
	static void PrewarmCrowd(FName Map);
	/** Every round plays from the same sounds. The First ones come right away, the others a few per picture, in this order, and stay in memory from one map to the next. */
	static void Sounds(TArray<FSoftObjectPath>&& Files, int32 First);
	/** How many things and pools are still to come. */
	static int32 Left();
	/** Pools that can be made now, because everything for them is here. */
	static int32 PoolsLeft();

	/** True when Start brings the pieces of this world's props, so they don't have to load all of them by themselves. */
	static bool Brings(const UWorld* World);
	/** A set of props that was made after the round began, for example with the first handbag: its pieces come in the background too. */
	static void Join(FPropArt& Art, const UWorld* World);
	/** The level has shown nothing yet, and the switch LoadBeforeStart says that this is the time to wait for files. */
	static bool IsOpening(const UWorld* World);
	/** This piece is wanted soon, so it comes before the others. False if there is no round to bring it. */
	static bool Soon(FPropArt& Art, FName Piece, const FString& Mesh, const UWorld* World);
	/** Two towers are about to merge. Where merging is allowed, everything for it is here already. Saved games and tests merge without that, and then this fetches the tower and all it throws at once, instead of one by one in the seconds after. */
	static void Merging(const ARoundGame& Round, FName Merged);
	/** Something made for another map: BuilderDesert at the coast, Tent_Dam in the desert. */
	static bool IsForOtherMap(const FString& Name, FName Map);
	/** The same, and also something from the coast that this map has its own of. Has says whether a name exists. */
	static bool IsNeverHere(const FString& Name, FName Map, TFunctionRef<bool(const FString&)> Has);
	/** Something made for another car: Ghost_SwanBoat for the buggy. */
	static bool IsForOtherCar(const FString& Name, FName Car);
	/** Whether a piece from a list of props can show up in this round. */
	static bool Comes(const ARoundGame& Round, const FPropArt& Art, FName Piece);

	/** From the F1 menu: milliseconds per picture for making pools ahead of their first show. */
	static inline float PoolMs = 0.5f;
	static inline int32 LastCount = 0;
	static inline float LastSeconds = 0.f;
};
