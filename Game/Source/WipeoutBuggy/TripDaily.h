#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripDare;

/** The trip of the day, the long one of the week and surprise trips: made of a number, so they are the same for everybody. TripDaily.cpp and data/trip_days.csv. */
namespace TripDaily
{
	// ---- F1, page "Road Trip days"
	/** Plays another day than today. */
	inline int32 DaysLater = 0;

	/** Days since 1970 on the player's own clock. */
	int32 Day();
	int32 Week();
	FName NameOf(const TCHAR* Kind, int32 Number);
	/** False when the name isn't one of these. */
	bool Make(FName Name, FTripDare& Out);
	/** The end of one: what it pays, and what the book keeps. */
	void Bank(ARoadTrip& Trip, const FTripDare& D, int32 Medal, float Has);
	/** "Silver". Nothing for 0. */
	FString MedalTitle(int32 Medal);
	FLinearColor MedalColor(int32 Medal);
	int32 BestMedal(FName Name);
}
