#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;
class ARaceTrack;
class UBuggyTuning;
struct FCarInfo;

/**
 * Makes a race feel faster than it is, and only a race. A new buggy does 50 km/h, and the camera that was made for crowds sits 8 m above the road, where that looks like walking.
 *
 * Everything counts from the car's own top speed: a new car at full speed gets as much of it as a finished one. Boost always gets clearly more.
 * Every part has its own line on the F1 page "Race feel", and one line turns all of them up and down. At 0% a race looks as it did before.
 * Rounds never get any of it: Update gives back nothing unless a race controller drives.
 */
struct FRaceFeel
{
	/** F1: all of it at once. 1 is how it comes, 0 is a race as it was. */
	static inline float Strength = 1.f;
	/** Shares of the player's own distance and height. The ground rushes by faster the closer it is to the eye. */
	static inline float Near = 0.68f, Low = 0.44f;
	/** Degrees added to the width of the view at the car's own top speed, and with boost. */
	static inline float WideFast = 17.f, WideBoost = 32.f;
	/** The widest the view gets, whatever adds up. Beyond that the car is a dot. */
	static constexpr float Widest = 132.f;
	/** How much the picture bends towards its edges, 0 to 1, like through a wide lens. It grows with the width of the view, so nothing bends while the car stands. */
	static inline float Bend = 1.f;
	/** Degrees the camera leans into a bend at speed. */
	static inline float Lean = 4.f;
	/** Motion blur, 0 to 1: how long the shutter stays open. The player's car hardly moves on the picture, so it stays sharp. So does whatever is far ahead. */
	static inline float Blur = 1.f;
	/** Streaks at the edges of the picture, specks beside the road, the road in the wheels, and the air in the ears. */
	static inline float Lines = 1.f, Specks = 1.f, Rumble = 1.f, Air = 1.f;

	/** What a car's picture needs right now. All zero and one outside of races. */
	struct FNow
	{
		bool bOn = false;
		/** 0 standing, 1 at the car's own top speed. And how far the boost has taken over. Both follow softly. */
		float Fast = 0.f, Boost = 0.f;
		float Near = 1.f, Low = 1.f, Wide = 0.f, Blur = 0.f, Rumble = 0.f, Air = 0.f, Lean = 0.f;
		float DebtOfSpecks = 0.f, WasYaw = 0.f, Turning = 0.f, Swing = 0.f, Bent = -1.f;
		/** Dice of its own, so the same race runs the same with and without. */
		FRandomStream Dice = FRandomStream(7);
	};
	static void Update(const ABuggyPawn& Car, FNow& Now, float Dt);

	/**
	 * F1: faster races, one switch for all of it. New cars start faster, every car gets faster on top, and the track gets longer, see RaceStretch.cpp.
	 * It counts from the next time a race loads, and only on tracks that are ready for it: nobody drives faster cars on a road that is too short for them.
	 */
	static inline bool bFast = false;
	/** With faster races: how fast every car is, the player's and with it the rivals'. 1 is as in the garage. */
	static inline float RealSpeed = 1.2f;
	/** With faster races: how much longer the tracks are that are ready for it. Counts from the next time a race loads. */
	static inline float Longer = 1.3f;
	static float LongerFor(FName Track) { return bFast && Track == "SaltRush" ? Longer : 1.f; }
	/** How much longer the race that is loaded right now is. */
	static inline float LongerNow = 1.f;
	/** Is it a race with faster cars? */
	static bool IsFast() { return LongerNow > 1.f; }
	/** The track that these ask, set when a race loads. */
	static inline TWeakObjectPtr<const ARaceTrack> Road;
	/** Where something is now that was measured on the track as it was built: a station, and a place beside the road in cm. And the other way round for a station. */
	static float Station(float Built);
	static FVector Place(const FVector& Built);
	static float Built(float Station);
	static void MakeFaster(UBuggyTuning& Tuning);

	/**
	 * With faster races: they start from a faster car. A new buggy does 50 km/h, so everybody's first races are the slowest ones. This moves a car's driving numbers so much of the way
	 * to those of a fully upgraded one, 0 to 1, and only in races. Upgrades still help, and nobody gets faster than the garage can make them, which is what the tracks were built for.
	 * Rivals copy the player's car, so they come along.
	 */
	static inline float Base = 0.6f;
	static void Lift(FCarInfo& Info);

	/**
	 * F1: how small a rival gets right in front of the lens, as a share of their size. The camera sits so close that somebody right behind the player's car used to fill a corner of the picture.
	 * They stay where they are and grow back as they pull up beside the car.
	 */
	static inline float RivalSmall = 0.36f;
	static float RivalSize(const FVector& At);

	/** The streaks for the race's screens: how strong they are right now, 0 to 1. */
	static float LinesNow(const ABuggyPawn& Car);
	/** Whether the engine should have motion blur ready. Races ask for it, everything else gives it back. */
	static void NeedBlur(bool bNeed);
	/** The same for bending the picture: how much, and 0 gives it back. */
	static void NeedBend(float Much);

private:
	/** Where the lens is, which way it looks on the map, and how far ahead of it the player's car is, in cm. 0 when rivals keep their size, as when looking behind. */
	static inline FVector Lens = FVector::ZeroVector, LensWay = FVector::ForwardVector;
	static inline float ToCar = 0.f;
};
