#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripMeta;

struct FTripCoin
{
	FVector At = FVector::ZeroVector, From = FVector::ZeroVector;
	float Worth = 1.f, Age = 0.f;
	/** On its way to the car, 0 to 1. Below 0 it lies there. */
	float Fly = -1.f;
};

/** Gas money on the road: trails of coins to drive along, and what bosses, thieves and chests hand out. It pays for the shop between trips. */
struct FTripMoney
{
	void Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt);
	void Draw(ARoadTrip& Trip) const;
	/** Everything that lies there, at once: before another land. */
	void Collect(ARoadTrip& Trip, FTripMeta& Meta);
	/** A burst of coins around a place. */
	void Burst(ARoadTrip& Trip, const FVector& At, int32 Many, float Metres);
	/** The browser draws these. */
	TArray<FTripCoin> Coins;

private:
	friend struct FTripSave;
	void Trail(ARoadTrip& Trip);
	void Pay(ARoadTrip& Trip, FTripMeta& Meta, const FTripCoin& C);
	/** Later coins are worth more. */
	static float Worth(const ARoadTrip& Trip);
	float NextTrail = 5.f;
	int32 Chests = 0, Bosses = 0;
	FVector BossAt = FVector::ZeroVector, ThiefAt = FVector::ZeroVector;
	bool bThief = false;
};
