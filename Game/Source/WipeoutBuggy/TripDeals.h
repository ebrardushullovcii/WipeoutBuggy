#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** The six kinds of roadside deals in data/trip_deals.csv. */
enum class ETripDeal : uint8 { CursedCard, BloodChest, EliteBet, EarlyBoss, ScrapSwap, RushHour, Num };

/** One line of data/trip_deals.csv. */
struct FTripDealInfo
{
	FName Name;
	ETripDeal Kind = ETripDeal::CursedCard;
	FString Title, Get, Cost, Icon;
	FLinearColor Color = FLinearColor(.7f, .25f, .85f);
	float ParamA = 0.f, ParamB = 0.f, ParamC = 0.f, Duration = 0.f;
};

/**
 * Deals at the roadside: optional risk/reward offers that appear beside the road about every two minutes.
 * Drive into the glowing marker to take a deal, or drive past to skip it.
 * Implemented in TripDeals.cpp as FTripExtra (TheTripDeals).
 */
namespace TripDeals
{
	// ---- F1, page "Road Trip deals"
	inline bool bOn = true;
	/** Seconds into a trip until the first offer, and between offers. */
	inline float First = 75.f, Gap = 115.f;
	/** Metres ahead and to the side of the car where an offer stands, and its pickup radius. */
	inline float Ahead = 88.f, Side = 21.f, Wide = 8.5f;
	/** Multipliers for deal rewards and risks, for F1 tuning. */
	inline float RewardScale = 1.f, RiskScale = 1.f;
	/** Optional single-deal filter for F1 and tests (NAME_None = all six kinds). */
	inline FName OnlyKind;

	struct FOfferState
	{
		bool bOffered = false;
		FName Name;
		ETripDeal Kind = ETripDeal::CursedCard;
		FVector Spot = FVector::ZeroVector;
		float Since = 0.f;
		int32 Curses = 0, Swaps = 0, Taken = 0, Skipped = 0;
		bool bBetActive = false, bEarlyBossPending = false, bRushActive = false;
		float BetLeft = 0.f, RushLeft = 0.f;
	};

	const TArray<FTripDealInfo>& All();
	const FTripDealInfo* Find(FName Name);
	/** Current roadside offer and active deal summary, for HUD, tests and test drivers. */
	bool State(FOfferState& Out);
	/** Whether a clever driver should take the currently offered deal in this trip's state. */
	bool ShouldTakeClever(const ARoadTrip& Trip);
	/** F1 and tests: place an offer beside the road now (NAME_None picks one). */
	bool OfferNow(ARoadTrip& Trip, FName Which = NAME_None, bool bRightAhead = false);
	/** F1 and tests: accept the currently offered deal right now. */
	bool AcceptNow(ARoadTrip& Trip);
	/** F1 and tests: clear active curses, swaps, bets and timers. */
	void ClearNow(ARoadTrip& Trip);
	/** Reload data/trip_deals.csv on next lookup. */
	void Reload();
}
