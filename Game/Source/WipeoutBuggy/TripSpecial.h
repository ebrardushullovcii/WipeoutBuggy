#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FSurfer;
struct FTripMeta;

/**
 * What the driver can do on a key of their own, once it has charged: one line of data/trip_specials.csv each. Time charges it, and every rammed surfer a little more.
 * In an ordinary round that key throws the first thing from the trunk. A trip has no trunk.
 */
struct FTripSpecial
{
	void Start(FName Driver);
	void Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt);
	void Draw(ARoadTrip& Trip) const;
	/** False while it is still charging. */
	bool Press(ARoadTrip& Trip, FTripMeta& Meta);
	float More(const ARoadTrip& Trip, const FSurfer& S) const;

	// ---- for the screens
	FName Who;
	FString Title, What;
	/** 0 to 1, and 1 is ready. */
	float Charge = 0.f;
	/** Seconds it still runs, and how long in all. */
	float Left = 0.f, Lasts = 0.f;
	bool IsReady() const { return Charge >= 1.f && Left <= 0.f && !Who.IsNone(); }
	/** What a driver does, in words, for the garage. */
	static FString Say(FName Driver);

	// ---- what it changes while it runs
	float Faster() const { return Left <= 0.f ? 0.f : Does == "DJCoconut" ? 1.5f : Does == "LuckyLou" && bWild ? 1.5f : 0.f; }
	float Ram() const { return Left > 0.f && Does == "NanaNitro" ? 3.f : 1.f; }
	float Xp() const { return Left > 0.f && Does == "CaptainCrumbs" ? 1.f : 0.f; }
	int32 Used = 0;

private:
	friend struct FTripSave;
	struct FDrop { FVector2f At = FVector2f::ZeroVector; float Wait = 0.f; };
	/** Kevin does what somebody else does. */
	FName Does;
	float Needs = 40.f, Every = 0.f;
	bool bWild = false, bTold = false;
	int32 RammedWas = 0;
	TArray<FDrop> Drops;
};
