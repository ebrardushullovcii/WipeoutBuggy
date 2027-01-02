#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripCard;
namespace Sign { class FPainter; }

/**
 * Endless laps after the win (TripLaps.cpp and data/trip_laps.csv).
 * Every five minutes brings a new named lap with a lasting twist, bosses in pairs from lap two, a lap-only prize choice, a board of your own records, and a trophy for the album.
 */
namespace TripLaps
{
	struct FLapInfo
	{
		FName Name, Twist;
		int32 Number = 1;
		FString Title, Trophy, Icon, What;
	};

	struct FPrizeInfo
	{
		FName Name, Stat, Stat2;
		FString Title, Icon, What;
		float Value = 0.f, Value2 = 0.f;
	};

	inline bool bEnabled = true;
	/** Minutes per lap (default 5). */
	inline float LapMinutes = 4.f;
	/** How much later a minute after the win makes the crowd. Before the win it's .57. */
	inline float LateHeat = .4f;
	/** Extra lap danger scaling (default 1). */
	inline float LapBite = 1.f;
	/** Show the lap counter and records board on screen. */
	inline bool bShowBoard = true;

	const TArray<FLapInfo>& AllLaps();
	const TArray<FPrizeInfo>& AllPrizes();
	const FLapInfo* FindLap(int32 Number);
	const FPrizeInfo* FindPrize(FName Name);
	void Reload();

	/** Current lap (0 before endless begins, 1+ once in endless). */
	int32 LapNow();
	/** Completed laps in the running trip. */
	int32 CompletedNow();
	/** Seconds remaining until the next lap starts. */
	float SecondsLeft(const ARoadTrip& Trip);
	/** Lasting twists currently active in the running trip. */
	TArray<FName> ActiveTwists();
	/** Lap-only prizes taken in the running trip. */
	TArray<FName> TakenPrizes();
	/** True while a lap prize is queued and waiting for wheels on the ground. */
	bool OwesPrize();

	/** Deals lap-only prizes into Deck (3 by default, 4 with LapChoice4). */
	void Deal(ARoadTrip& Trip, TArray<FTripCard>& Deck);
	/** Applies the chosen lap-only prize. */
	void Take(ARoadTrip& Trip, const FTripCard& Card);
	/** One of the prizes that are owed was taken. */
	void Paid();
	/** Heading for the lap prize card screen. */
	FString Heading();
	/** Draws the new lap twist and own-records board on the lap prize screen. */
	void PaintBoard(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H);
	/** Icon name for a lap prize or trophy. */
	FString IconOf(FName Name);
	/** Trophy title and text for the album and reveal screen. */
	bool Trophy(FName Name, FString& Title, FString& What);

	/** Persistent own records kept in FTripBook. */
	int32 BestOverall();
	int32 BestForCar(FName Car);
	int32 BestForRoute(FName Route);

	/** Lap-shaped damage multiplier for endless mode (returns 1 before endless, or original 1.15^Late when laps are off). */
	float HitScale(float LateMinutes);

	/** F1 and tests: jump straight to lap N (starts endless if not won yet), or offer a lap prize right now. */
	void JumpToLap(ARoadTrip& Trip, int32 TargetLap);
	void OfferPrize(ARoadTrip& Trip);
}
