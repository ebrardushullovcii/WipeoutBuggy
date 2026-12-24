#pragma once

#include "CoreMinimal.h"
#include "SpeedTest.h"

class ABuggyPawn;
class ARoundGame;
class UWorld;

/**
 * Counts what a scene of the speed test asks of the processor: actors and parts in use, the ones that tick, groups and instances, draw orders, triangles and the pictures of what's in view.
 * It counts from the world by its own rules and never asks the graphics card, so it says the same on every computer, also on one without a graphics card.
 * That makes limits possible: Game/Tools/speed_check.py compares the counts with Game/Tests/speed-limits.json and stops a change that goes over one without saying so.
 *
 * -SpeedCount next to -SpeedTest=...   writes Saved/SpeedTests/<tag>-counts.json, one line per scene
 * Every line has the middle value of each count ("counts"), the highest ("most") and what only one sample in twenty goes over ("high").
 * The races are limited by "high", because a race changes from corner to corner and its heavy places are what the player feels.
 *
 * It also brings the scenes with one thing each, so every tower and weapon has numbers of its own:
 * -SpeedTest=towers            every tower by itself, once per path: tower_Freezer_a, tower_Freezer_b, ...
 * -SpeedTest=merged_towers     every merged tower by itself: merged_CarWash, ...
 * -SpeedTest=weapons           every weapon by itself at its last level with its mini evolution, and every merged weapon: weapon_SharkPack, ...
 * They aren't lines of the F1 page one by one, because there are about ninety. The page has one line per group.
 */
struct FSpeedCount
{
	enum EWhat : uint8 { Actors, TickingActors, Parts, TickingParts, DrawnParts, Groups, Instances, DrawOrders, ShadowOrders, Triangles, Lights, PictureMb, PartsKept, MovableParts, Bodies, Num };
	static const TCHAR* Name(int32 What)
	{
		static const TCHAR* Names[] = { TEXT("actors"), TEXT("ticking_actors"), TEXT("parts"), TEXT("ticking_parts"), TEXT("drawn_parts"), TEXT("groups"), TEXT("instances"),
			TEXT("draw_orders"), TEXT("shadow_orders"), TEXT("triangles"), TEXT("lights"), TEXT("picture_mb"), TEXT("parts_kept"), TEXT("movable_parts"), TEXT("bodies") };
		static_assert(UE_ARRAY_COUNT(Names) == Num, "Every count needs a name.");
		return Names[What];
	}
	struct FRow
	{
		double N[Num] = {};
		void Add(const FRow& More) { for (int32 i = 0; i < Num; ++i) N[i] += More.N[i]; }
	};

	/** On the command line, or switched on in the F1 menu. */
	static bool Wanted();
	static inline bool bFromMenu = false;
	/** Shows the counts of the world on the screen while you play, from the F1 menu. */
	static inline bool bShowNow = false;

	/** The world as it is in this picture. With ByOwner also split by the class of the actor every part belongs to. */
	static FRow Now(UWorld* World, TMap<FName, FRow>* ByOwner = nullptr);
	/** All of the game's own pictures that are in memory, at their full size, in megabytes. It depends on what was played before, so it has no limit. */
	static double LoadedMb();
	/** Short, for the screen. */
	static FString Text(const FRow& Row);

	/** A scene is being set up. While counting, all of the game's chance starts from the scene's seed, so two runs count the same. */
	static void Begin(const ASpeedTest::FSceneInfo& Scene);
	/** Once per measured picture of a scene. It only looks at every twelfth one. */
	static void Sample(UWorld* World, FName Scene);
	/** The scene is over: adds its line to Saved/SpeedTests/<tag>-counts.json. */
	static void End(UWorld* World, const FString& Tag, const ASpeedTest::FSceneInfo& Scene);
	/** How many files the game has stopped and waited for since it started, and the first 512 of them in order. Each one holds up the picture, so a scene should have none. */
	static inline int32 BlockingLoads = 0;
	static inline TArray<FString> BlockingLoadNames;
	/** The last finished scene, for the screen. */
	static inline FString Last;

	// ---- one tower, one merged tower or one weapon per scene
	static const TArray<ASpeedTest::FSceneInfo>& Items();
	static const ASpeedTest::FSceneInfo* Item(FName Scene);
	/** The tower or weapon a scene is about. None if it isn't one of these scenes. */
	static FName Thing(FName Scene);
	static bool IsItem(FName Scene) { return !Thing(Scene).IsNone(); }
	/** A group of them, by its name. False if it isn't one. */
	static bool AddToPlan(const FString& Group, TArray<FName>& Plan);
	/** Builds the tower or gives the car the weapon. */
	static void Build(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round);
	/** Where the car stands and where the camera looks from. */
	static void Place(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, ABuggyPawn& Car, FVector& Eye, FVector& Focus);
	/** Keeps the crowd full, every frame, and makes the weapon fire at fixed times so that slow ones show up too. */
	static void TopUp(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, FRandomStream& Dice, int32& Spawned, float Clock);
};
