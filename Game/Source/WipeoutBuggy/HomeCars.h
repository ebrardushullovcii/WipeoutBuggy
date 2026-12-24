#pragma once

#include "NewCars.h"
#include "MapForces.h"

/**
 * The five cars that are at home somewhere: the snow cat in the ski valley, the popcorn harvester in the corn, the piano on the ship, the suitcase at the airport
 * and the flying saucer on the moon. A map's trick bothers each of them less, or helps it more, than it does any other car. Everywhere else they drive like the rest.
 * Their numbers are in data/cars.csv and data/car_extras.csv, their shapes in CarsHome.cpp, their tricks in HomeCarTricks.cpp and their moving parts in HomeCarLooks.cpp.
 */
struct FHomeCars
{
	static const FName Cat, Harvester, Piano, Luggage, Saucer;
	static bool Is(FName Car) { return Car == Cat || Car == Harvester || Car == Piano || Car == Luggage || Car == Saucer; }
	/** The map each one is at home on. */
	static FName HomeOf(FName Car);

	// ---- what being at home means. For ABuggyPawn::SetPlace and SetThrough, so only the player's car and never a rival
	/** What this car feels of what a map does to every car. */
	static FMapForces Felt(FName Car, const FMapForces& Map, const FVector& Way);
	/** The share of its speed that corn leaves this car. */
	static float Through(FName Car, float Share);
	/** For the F1 menu: what it feels right now, in words. */
	static FString Say(const ABuggyPawn* Car);

	/** Shares from 0 to 1: how much of its lost grip on ice the cat gets back, how much of the corn's brake the harvester shrugs off, and how much of the ship's lean the piano feels. */
	static inline float CatIce = .6f, HarvesterCorn = .8f, PianoLean = .35f;
	/** How much of a belt the suitcase feels: when it carries the car along, and when it runs against it. */
	static inline float LuggageWith = 1.5f, LuggageAgainst = .35f;
	/** The saucer's own share of gravity while it flies, on every map. */
	static inline float SaucerAir = .85f;

	// ---- tower bonuses. Called by FNewCars::Advance and Reset
	static void Reset();
	static void Advance(ARoundGame& Round, ABuggyPawn& Car, float Dt);

	// ---- the tricks. Null and empty for everybody else's
	static TSharedPtr<FNewCarTrick> MakeTrick(FName Kind);
	static const TCHAR* TitleOf(FName Kind);

	/** Sizes and speeds of the tricks that are in no table: the hairball in m/s and how much it grows per metre in cm, how high the saucer hops in m, and how much popcorn flies. */
	static inline float BallSpeed = 15.f, BallGrows = 5.f, TeaHop = 3.2f, PopcornAmount = 1.f;
};

/** What the tricks want to see on these five, and what the F1 menu holds still. */
struct FHomeMoves
{
	/** The cat coughs, the reel races, the piano's lid and the suitcase stand open, the tea is stirred. All from 0 to 1. */
	float Act = 0.f;
	static FHomeMoves& Get() { static FHomeMoves Is; return Is; }

	/** For the F1 menu: at least this much, whatever the car is doing. And how wild everything loose moves by itself. */
	static inline float Hold = 0.f, Wild = 1.f;
};
