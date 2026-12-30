#pragma once

#include "CoreMinimal.h"

class UWorld;
class UPrimitiveComponent;
struct FCarModel;
struct FCollisionQueryParams;

/**
 * Where a car lands that is put back on the road. Straight down from 2.5 m above the wanted spot there can be more than one floor:
 * a road, and a shortcut or a bridge over it. The car belongs on the floor nearest to the height it was sent to, if it fits there.
 */
namespace PutBack
{
	/** A grounded F1 swap keeps wheel contact. A fresh spawn or rescue still starts a little higher. */
	inline bool bSwapAtRest = true;
	inline float PlacementHeight(float Height, bool bLive) { return bLive && bSwapAtRest ? Height : Height + 14.f; }
	/** Measure suspension travel above the road, even when the car is climbing a hill. */
	inline float AboveRest(const FVector& At, const FVector& FloorAt, const FVector& Normal, float Height)
	{
		return float((At - FloorAt) | Normal) - Height;
	}

	/** Room in cm between a car's roof and the floor above it, before the car counts as fitting under it. A line on the F1 page about driving. */
	inline float Room = 30.f;

	/**
	 * Looks down from 2.5 m above Where to Deep cm below it. False when nothing is there. Otherwise Point and Up are the floor to stand on:
	 * the highest one, or a lower one that is nearer to Where's height and has room above it for a car CarHigh cm tall.
	 */
	bool Floor(const UWorld& World, const FVector& Where, float Deep, float CarHigh, const FCollisionQueryParams& Q, FVector& Point, FVector& Up, int32* QueriesLeft = nullptr);

	/**
	 * Metres of open ground a car needs before it where it is put back after first getting stuck. The last good spot is often 2 to 6 m before the rail
	 * or the rocks that caught the car, and the car faces them, so it drove straight back in. Zero takes the last good spot whatever stands before it.
	 * A line on the F1 page about driving.
	 */
	inline float Ahead = 7.f;
	/** How far back along the way the car came the game looks for such a spot, in metres. */
	inline constexpr float Back = 24.f;

	/**
	 * From how much gas, forward or back, a car that goes nowhere counts as stuck: 0.2 is a fifth of the way. It was a half, so a light press on a gamepad's trigger
	 * never counted, and a test's driver with a quarter of the gas leaned on a rock of the Coast for three minutes. A line on the F1 page about driving.
	 */
	inline float Gas = 0.2f;

	/**
	 * Seconds after which a car that presses the gas and gets nowhere counts as stuck. The game calls a car stuck when it is slower than 0.9 m/s for 0.9 seconds.
	 * A car that rocks against a wall or rubs along a rock is faster than that every moment or two, so it never counted, however long it stayed.
	 * Zero is the game as it was. A line on the F1 page about driving.
	 */
	inline float NowhereSeconds = 2.5f;
	/** Looks at where the car got to and not at how fast it is: with the gas pressed and never faster than 4 m/s, it stayed within 1.5 m of one place. */
	struct FNowhere
	{
		/** True in the moment the seconds are over, and then it counts again from there. bTries: the gas is pressed and nothing holds the car on purpose. Speed in cm/s. */
		bool Tick(const FVector& At, float Dt, bool bTries, float Speed);
		void Reset() { Time = -1.f; }
	private:
		FVector From = FVector::ZeroVector;
		float Time = -1.f;
	};

	/**
	 * Seconds after which a car counts as wedged: it lay around, got its hop, and the hop took it nowhere. Zero is the game as it was: every half a second the
	 * next hop came, and each one set the clocks for a stuck car back, so a car under a low ceiling stayed there for good. A line on the F1 page about driving.
	 */
	inline float WedgedSeconds = 2.f;
	/** Looks at what a hop did. In the open even a car on its roof gets more than a metre up, so only something above or around it can keep it in its place. */
	struct FWedged
	{
		/** True in the moment the seconds are over. bHopped: the car just got a hop for lying around. bStands: at least three wheels on the ground, and upright. */
		bool Tick(const FVector& At, float Dt, bool bHopped, bool bStands);
		void Reset() { Time = -1.f; }
	private:
		FVector From = FVector::ZeroVector;
		float Time = -1.f, Stood = 0.f;
	};

	enum class ERoom { Unsafe, Short, Open };

	/** One budget shared by the latest spot, its way back and all older spots. */
	struct FSearch
	{
		FSearch(const UWorld& InWorld, const FCarModel& InCar, const FCollisionQueryParams& Params);

		/** Check Where, then up to Far metres behind it. Changes Where only on success. A short spot is safe to land on as a last resort. */
		ERoom Find(FVector& Where, const FVector& Heading, float Metres, float Far, TFunctionRef<bool(const FVector&)> Good);

		int32 Left = 192;

	private:
		const UWorld& World;
		const FCarModel& Car;
		const FCollisionQueryParams& Q;
		TArray<const UPrimitiveComponent*> Walls;
	};

	/** Metres. A car that is put back for being stuck or lying around this near to a place where that happened before is at the same place again. A line on the F1 page about driving. */
	inline float SamePlace = 10.f;
	/** Metres further away for each time it happened there before, three times at most. Zero puts the car back as if it were the first time. A line on the F1 page about driving. */
	inline float Further = 25.f;

	/**
	 * The places one car was put back from because it was stuck or lay around. The good spot from a moment ago is only a few metres from such a place
	 * and often leads straight back into it, so the next time there the car has to land farther away.
	 */
	struct FTroubles
	{
		/** Notes that the car is put back from Here, at Now seconds. Returns how far from Here it has to land, in cm: zero the first time at this place. */
		float Away(const FVector& Here, float Now);

	private:
		struct FOne { FVector Where = FVector::ZeroVector; float Time = 0.f; int32 Times = 0; };
		/** The newest eight. A place counts for ten minutes after the last time there. */
		FOne Places[8];
		int32 Num = 0;
	};
}
