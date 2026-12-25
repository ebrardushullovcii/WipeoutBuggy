#pragma once

#include "NewCars.h"
#include "UObject/WeakObjectPtr.h"

/** The two trucks from the first ten cars: Fetch, the tow truck, and Sundae Driver, the ice cream truck. */
class USceneComponent;

FCarModel MakeTowTruck();
FCarModel MakeIceCreamTruck();

/**
 * What belongs to the trucks alone: the music that brings surfers off their road, the queue behind it, and what their moving parts have to know.
 * Numbers are in data/cars.csv, data/garage_stats.csv and data/car_extras.csv, tricks in CarTricksMore.cpp. Both have a page in the F1 menu.
 */
struct FTrucks
{
	static const FName Tow, IceCream;
	static bool Is(FName Car) { return Car == Tow || Car == IceCream; }

	/** Called by FNewCars::Reset and Advance. */
	static void Reset();
	static void Advance(ARoundGame& Round, ABuggyPawn& Car, float Dt);
	/** How much more a tower's hit takes from this surfer, because he stands in the queue behind the ice cream truck. 1 is nothing. For ACrowd::Hurt. */
	static float Queued(const ARoundGame& Round, const FSurfer& S, const FDamageFrom& From);
	/** How many times longer somebody hangs on the harpoon chain than the level says. For AArsenal::MoveDogs. */
	static float DragTime(const ARoundGame& Round);
	/** For the F1 menu: how long the queue is right now, and how many hang on the chain. */
	static FString Say(ARoundGame* Round);
	static FString SayChain(ARoundGame* Round);

	/** How far the music reaches and how long somebody follows it, compared to the tables, and how loud it plays. */
	static inline float MusicReach = 1.f, MusicStay = 1.f, MusicLoud = 1.f;
	/** The growing chain: how many it holds, how long, and how close somebody has to come, compared to the tables. */
	static inline float ChainMost = 1.f, ChainTime = 1.f, ChainGrab = 1.f;
};

/** What the tricks and the round want to see on the trucks, and what the F1 menu holds still. There is only one of them in a round: the player's. */
struct FTruckMoves
{
	/** How far a hammer throw is, from 0 to 1. Below 0 there is none. */
	float Hammer = -1.f;
	/** The end of the crane's hook in the world, for the chains. Only while the tow truck's real model is there. */
	FVector Hook = FVector::ZeroVector;
	/** The hook itself, for a tower that hangs on it. */
	TWeakObjectPtr<USceneComponent> HookPart;
	bool bHook = false;
	/** The numbers both trucks show at the back: everybody who was on the chain, and everybody who stood in the queue. */
	int32 Towed = 0, Served = 0;
	/** Seconds since a giant scoop was dropped. Every scoop on the organ jumps then. */
	float Scoop = 100.f;
	/** Somebody swings, so the chain may rattle. FTrucks::Advance makes the sound. */
	bool bRattle = false;

	static FTruckMoves& Get() { static FTruckMoves Is; return Is; }

	/** For the F1 menu: how wild everything loose moves by itself, how high the scoops jump in m, and whether the organ plays. */
	static inline float Wild = 1.f, ScoopHop = .3f;
	static inline bool bOrgan = true;
	/** Holds the crane where a hammer throw has it, from 0 to 1. 0 leaves it alone. */
	static inline float Hold = 0.f;
};
