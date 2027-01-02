#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FSurfer;
struct FTripFoes;
struct FTripMind;

/**
 * The four who were made for towers and do something to a car on a trip: the sandcastle builder puts a castle in the way, the balloon seller lifts others over the crowd,
 * the lullaby singer sings the car slow until it rams him, and the twins only stay down when both fall within a few seconds.
 * FTripFoes owns one and hands everybody with such a job to Move. docs/road-trip-enemies.md says how each is beaten.
 */
struct FTripFolk
{
	struct FCastle
	{
		FVector2f At = FVector2f::ZeroVector;
		float Yaw = 0.f, Built = 0.f, Left = 0.f, Next = 0.f;
		double Opened = -100.;
		int32 Builder = 0, Guests = 0;
	};
	TArray<FCastle> Castles;
	/** How often each of them did their thing, and how often the player had the answer. For tests and for the challenges. */
	TMap<FName, int32> Did;

	void Step(ARoadTrip& Trip, FTripFoes& Foes, float Dt);
	/** Moves whoever has one of these jobs. */
	bool Move(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt);
	/** One of them is beaten. */
	void Gone(ARoadTrip& Trip, FTripFoes& Foes, const FTripMind& M, const FSurfer& S);
	void Leave() { Castles.Reset(); Lull = 0.f; }
	/** How sleepy the car is, 0 to 1. */
	float Sleepy() const { return Lull; }

	/** F1: how long a castle stands in seconds, how many a balloon seller lifts at once (times), and how much of its speed the song takes from the car in a second. */
	static inline float CastleStands = 22.f, Lifts = 1.f, Song = .4f;

private:
	float Lull = 0.f;
	bool bSung = false;
	double TwinsPaid = -100.;
	void Build(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt);
	void Float(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt);
	bool Fly(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt);
	void Sing(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt);
	void Pair(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt);
	void Break(ARoadTrip& Trip, FTripFoes& Foes, int32 Index, bool bBoost);
};
