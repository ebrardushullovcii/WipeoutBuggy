#pragma once

#include "TripBook.h"

/** What the files of the garage share: TripScreens.cpp has the list of its pages, and TripGarageLook.cpp, TripTiles.cpp and TripRoutePage.cpp paint them. */
namespace TripGarage
{
	/** One line for each page: its short name for the tab, what it is about, which part of the garage it belongs to, whose new things it shows, what opens it, and a picture. */
	struct FPageInfo { const TCHAR* Title; const TCHAR* About; int32 Part; const TCHAR* Kind; const TCHAR* Feature; const TCHAR* Icon; };
	extern const FPageInfo Pages[];
	extern const TCHAR* const GoalFilters[7];
	TArray<FTripGoal> GoalsIn(int32 Filter);

	/** The photo of a land. */
	FString PictureOf(FName Land);
	/** How the picture of a car is called. */
	FString CarPicture(FName Car);
	/** Where the lists begin, how wide the plate at the right is, and how much of the height stays free below it for the big sign. */
	inline constexpr float Top = 222.f, Plate = 560.f, Under = 150.f;
	/** The room left of the plate. */
	inline float Room(float W) { return W - 34.f - 624.f; }
}
