#pragma once

#include "CoreMinimal.h"
#include "TripGround.h"

class ARoadTrip;

/** What one thing on the endless land does, a line of data/trip_toys.csv. A thing may have several lines, so a windmill can turn all day and still spin faster when the car comes by. */
struct FTripToy
{
	enum class EDo : uint8
	{
		/** All the time: turns by Power degrees a second, sways by Power degrees, goes up and down by Power metres, or is pulled up Power metres, waits there and drops. */
		Turn, Sway, Bob, Drop,
		/** When the car comes: a trampoline that throws it up by Power m/s. */
		Bounce,
		/** Spins Power times. */
		Spin,
		/** Bursts and grows back. */
		Pop,
		/** Shoots Power metres up and comes down again. */
		Shoot,
		/** Sits in its box until the car comes, then springs out. */
		Jump,
		/** A fountain for Power seconds. */
		Spout,
		/** Shakes. */
		Wobble,
		/** Falls over by Power degrees and stands up again by itself. */
		Tip,
		/** Flies away from the car, Power metres far, rolls over, and lands on whoever stands there. Later a new one stands in its place. */
		Fly
	};
	FName Name, Sound;
	EDo Do = EDo::Wobble;
	/** Which of the model's pieces moves, or -1 for all of it, and about which of its axes. */
	int32 Part = -1;
	FVector Axis = FVector::UpVector;
	float Power = 1.f;
	/** How close the middle of the car has to come, in metres, and how long until it works again. */
	float Near = 3.f, Again = 4.f;
	/** What it does to everybody around it: how far in metres, percent of their health, and how fast they fly away and up. */
	float Crowd = 0.f, Hurts = 0.f, Throw = 0.f, Up = 0.f;
	/** What the driver gets. Boost is a share of the tank. */
	float Stars = 0.f, Boost = 0.f;
	/** The crowd sets it off, too. Only for what bounces. */
	bool bPeople = false;
	FLinearColor Color = FLinearColor::White;
	/** Said the first time in every trip. */
	FString Line;
	bool IsIdle() const { return Do <= EDo::Drop; }
};

/**
 * The things along the road that react to the car: whatever has a line in data/trip_toys.csv, whether it is a small thing, a house, a sight or a giant.
 * They never stop the car and never hurt it. People around them fly, and the driver gets a few stars.
 */
class FTripToys
{
public:
	void Start(ARoadTrip& Trip);
	/** Another land, or the same one put down again. */
	void NewLand(ARoadTrip& Trip);
	void Step(ARoadTrip& Trip, float Dt);
	/** F1: puts the car in front of the next kind of toy. False if this land has none. */
	bool Visit(ARoadTrip& Trip);
	/** What went off last, how often, and how many people flew because of it. */
	FName Last;
	int32 Used = 0, Flew = 0;
	/** Cars and cones that the player has kicked away since somebody last looked. */
	int32 Kicked = 0;
	const TArray<FTripToy>& All() const { return Lines; }

private:
	struct FLive { FLandToy Toy; double Hit = -1000.; float PeopleIn = 0.f; FVector2f Away = FVector2f(1.f, 0.f); bool bIn = false, bFresh = true, bMoved = false, bLanded = true; };
	/** From a hit until it comes down. */
	static constexpr float Flight = 1.15f;
	void Blast(ARoadTrip& Trip, const FTripToy& T, const FVector& At, const FVector2f& Away);
	TArray<FTripToy> Lines;
	/** The lines of each model. */
	TArray<TArray<int32>> Of;
	TArray<FLive> Live;
	TSet<FName> Told;
	const void* Land = nullptr;
	float Look = 0.f, Puffs = 0.f;
	double Clock = 0.;
	int32 Seen = -1;
	FRandomStream Dice;
	void SetOff(ARoadTrip& Trip, FLive& L);
	void Pose(ARoadTrip& Trip, FLive& L, bool bFar);
};
