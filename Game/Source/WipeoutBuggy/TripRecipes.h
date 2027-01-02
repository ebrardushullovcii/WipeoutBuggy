#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** Two things on the car that do something new together. Found by carrying both, and every one of them has a hint in the scrapbook. In TripRecipes.cpp and data/trip_recipes.csv. */
namespace TripRecipes
{
	struct FRow
	{
		FName Name, A, B, When, Do, Sound;
		FString Title, What, Hint;
		/** How much of When it takes, and how many seconds lie between two times at least. */
		float Amount = 0.f, Rest = 1.f;
		int32 Times = 1;
		float Metres = 8.f, Power = .3f;
		FLinearColor Color = FLinearColor::White;
	};
	const TArray<FRow>& All();
	const FRow* Find(FName Name);
	bool Known(FName Name);
	int32 Found();
	/** Both are on the car right now. */
	bool Cooks(const ARoadTrip& Trip, const FRow& R);
	/** For a card that would complete one: its name when it's known, otherwise that there is something. Empty for the rest. */
	FString ForCard(FName Card);
	void Reload();

	// ---- for F1 and the tests
	inline bool bOn = true, bShow = true;
	inline float Power = 1.f, Pace = 1.f;
	/** How often each one has done something in this trip. */
	inline TMap<FName, int32> Went;
	/** Cooks without its two things. None is as in the game. */
	inline FName Try;
}
