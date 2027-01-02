#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FBuggyLanding;
struct FSurfer;
struct FTripMeta;

/**
 * What stunts, souvenirs and rules do while driving. The plain numbers of souvenirs and rules are in FTripMeta::AddUp, and only what needs code is in here.
 * It watches the car and hits the crowd, and it never changes how the car drives.
 */
struct FTripStunts
{
	void Reset() { *this = FTripStunts(); }
	void Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt);
	void Landed(ARoadTrip& Trip, FTripMeta& Meta, const FBuggyLanding& Touch);
	/** How much harder and faster the weapons are because of the driving right now. */
	float Damage() const { return HopDamage; }
	/** What the snowball adds to ramming, from 0 to 1. */
	float Snow = 0.f;
	bool bRamming = false;

	// ---- for the screen and the challenges
	/** The near misses since the last bang, and how many it takes. 0 without the stunt. */
	int32 Shaves = 0, ShavesNeeded = 0;
	int32 Hops = 0;
	/** How far round the car is on its circle, 0 to 1. */
	float Circle = 0.f;

	// ---- also for the sets and the driver's special
	void Hit(ARoadTrip& Trip, const FTripMeta& Meta, FSurfer& S, float Flat, float Share, FName Of, const FVector& Kick = FVector::ZeroVector) const;
	/** Everybody around a place, thrown outwards. Returns how many. */
	int32 Bang(ARoadTrip& Trip, const FTripMeta& Meta, const FVector& At, float Metres, float Flat, float Share, FName Of, const FLinearColor& Color, float Throw = 700.f) const;
	/** Everybody in a lane, thrown to its sides. Long and Wide in cm, Wide to each side. */
	int32 Lane(ARoadTrip& Trip, const FTripMeta& Meta, const FVector2f& From, const FVector2f& Way, float Long, float Wide, float Flat, float Share, FName Of, float Throw) const;

private:
	friend struct FTripSave;
	struct FBomb { FVector At = FVector::ZeroVector; float Left = 0.f; int32 Level = 1; };
	struct FSpot { FVector2f At = FVector2f::ZeroVector; float Turned = 0.f; };
	void WatchCircle(ARoadTrip& Trip, FTripMeta& Meta, float Dt);
	void WatchShaves(ARoadTrip& Trip, FTripMeta& Meta, float Dt);

	float Drift = 0.f, DriftGap = 0.f, Boosting = 0.f, SinceRam = 0.f, SinceHop = 10.f, HopDamage = 0.f, NextWake = 0.f, NextRam = 0.f, NextSauce = 0.f;
	float Globe = 6.f, Vacuum = 10.f, Ticket = 0.f, Cushion = 0.f, HealthWas = 0.f, LastYaw = 0.f, Straight = 0.f, HalfFlips = 0.f;
	int32 RammedWas = 0;
	TArray<FBomb> Bombs;
	TArray<FSpot> Round;
	/** Whoever was passed lately, and for how long they don't count again. */
	TMap<int32, float> Passed;
	/** Hit by the ram lately. */
	TMap<int32, float> Shoved;
};
