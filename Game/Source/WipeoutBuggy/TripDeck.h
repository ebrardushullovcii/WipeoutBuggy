#pragma once

#include "CoreMinimal.h"
#include "LootScreen.h"
#include "SignKit.h"
#include "TripCards.h"

class ARoadTrip;

/**
 * The cards of a trip, on the hanging signs of a round's chest. Weapons, effects and merges are painted by FLootScreen itself, so they always look the same in both.
 * A level comes a dozen times as often as a chest, so its cards drop in without one, and whatever was picked flies to its place while the car is driving again.
 */
struct FTripDeck
{
	/** Every picture, before anything is painted: sees new cards and those that are gone. */
	void Watch(ARoadTrip& Trip, double Now);
	void Paint(const Sign::FPainter& P, ARoadTrip& Trip, Sign::FSpots& Spots, float W, float H, float Dt);
	/** What still flies away once the car drives. */
	void PaintGone(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H, float Dt);
	/** For a moment a press still belongs to the driving. Without a screen there is nothing to wait for. */
	bool IsReady() const { return Seen < 0 || Now - Since > ReadyAt; }

private:
	void Card(const Sign::FPainter& P, const ARoadTrip& Trip, const FTripCard& C, int32 Number, bool bFocus, bool bIcon, bool bAll) const;
	void SetTabs(const Sign::FPainter& P, const ARoadTrip& Trip, const FTripCard& C, float Foot) const;
	void Buttons(const Sign::FPainter& P, ARoadTrip& Trip, Sign::FSpots& Spots, float W, float H) const;
	float High() const;

	/** The round's cards, for their paint. */
	mutable FLootScreen Look;
	TArray<FTripCard> Shown;
	/** Which deal is on the screen. -1: none was ever shown. */
	int32 Seen = -1, Newest = INDEX_NONE;
	bool bUp = false, bChest = false, bBurst = false;
	double Now = 0, Since = 0;
	float ReadyAt = 0.f, BurstAt = 0.f;
	struct FGone { FTripCard Card; int32 Place = 0, Of = 3; double Since = 0; bool bTaken = false, bThrown = false; };
	TArray<FGone> Gone;
};
