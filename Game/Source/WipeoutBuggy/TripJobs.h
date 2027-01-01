#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

enum class ETripTask : uint8 { Deliver, Collect, Rings, Ram, Clean, Drift, Follow, Air };

/** One line of data/trip_jobs.csv. */
struct FTripJobInfo
{
	FName Name, Prize;
	ETripTask Kind = ETripTask::Deliver;
	FString Title, Line, Icon;
	/** Empty: everywhere. */
	TArray<FName> Lands;
	float Need = 1.f, Seconds = 30.f;
};

/**
 * Jobs on the road. A light beside the way offers one, driving into it takes it, and then there is something to do for half a minute besides staying alive.
 * Nobody has to take one and failing costs nothing. Every third finished one in a trip pays double.
 * ARoadTrip holds it as Jobs.
 */
struct FTripJobs
{
	// ---- F1, page "Road Trip jobs"
	static inline bool bOn = true;
	/** Seconds into a stretch until the first offer, and from the end of a job to the next. */
	static inline float First = 35.f, Gap = 50.f;
	/** Metres from the car to an offer, and how wide its light is. */
	static inline float Ahead = 85.f, Wide = 9.f;
	/** How much time there is, and how much a job pays. */
	static inline float Time = 1.f, Pay = 1.f;
	static constexpr int32 BigEvery = 3;

	static const TArray<FTripJobInfo>& All();
	static FString PrizeTitle(FName Prize, bool bBig);

	void Step(ARoadTrip& Trip, float Dt);
	void Draw(ARoadTrip& Trip) const;
	/** A new land: an offer or a job from the old one is over. */
	void LeaveLand();
	/** F1 and tests: this one right now, or any for None. */
	void Offer(ARoadTrip& Trip, FName Which = NAME_None);
	void Start(ARoadTrip& Trip);
	void Finish(ARoadTrip& Trip, bool bGood);

	bool IsOffered() const { return bOffered; }
	bool IsRunning() const { return bRunning; }
	const FTripJobInfo* Info() const { return All().IsValidIndex(Which) ? &All()[Which] : nullptr; }
	/** Where to go: the offer, or the next places of the running job. */
	TArray<FVector> Places;
	/** From 0 to Need. */
	float Did = 0.f, Left = 0.f, Full = 1.f, Need = 1.f, Since = 0.f;
	int32 Done = 0, Failed = 0;
	bool NextIsBig() const { return Done % BigEvery == BigEvery - 1; }
	/** "2 of 4" */
	FString Progress() const;
	/** In the moving light right now. */
	bool bInside = false;

private:
	FVector Spot(const ARoadTrip& Trip, const FVector2f& At) const;
	int32 Which = INDEX_NONE, Last = INDEX_NONE;
	bool bOffered = false, bRunning = false;
	float NextIn = -1.f, HealthWas = 0.f, LightYaw = 0.f, NextRing = 0.f;
	int32 RammedWas = 0;
	FRandomStream Dice;
};
