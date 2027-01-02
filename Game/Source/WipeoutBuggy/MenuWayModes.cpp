// The postcards of Tower Defense and Road Trip on the page "Where to?". Their names and lines stand in data/modes.csv.
#include "Engine/World.h"
#include "GameModes.h"
#include "MenuScreens.h"
#include "MenuWay.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "TripBook.h"
#include "TripRoute.h"
#include "TripSave.h"

namespace MenuWayModes
{
	static bool There(FName Mode) { return FGameModes::Shown().ContainsByPredicate([Mode](const FModeInfo* M) { return M->Name == Mode; }); }
	static FString StarsOnIslands() { const FTideBoard Board; int32 Most = 0; for (int32 i = 0; i < Tide::Maps; ++i) Most += Tide::Levels * 3; return FString::Printf(TEXT("%d of %d stars"), Board.AllStars(), Most); }
	static FString Driven()
	{
		const FTripBook& Book = FTripBook::Get();
		int32 Done = 0, All = 0;
		for (const auto& R : TripRoutes::All()) { ++All; for (const auto& L : TripRoutes::Levels()) if (Book.Finished(R.Name, L.Name)) { ++Done; break; } }
		return FString::Printf(TEXT("%d of %d routes finished"), Done, All);
	}
	static FString TripWaits()
	{
		if (!FTripSave::Has()) return FString();
		const FTripSave::FWaits W = FTripSave::Waits();
		const auto* R = TripRoutes::All().FindByPredicate([&W](const auto& X) { return X.Name == W.Route; });
		return FString::Printf(TEXT("%s, minute %d"), R ? *R->Title : TEXT("Your trip"), FMath::FloorToInt(W.Seconds / 60.f) + 1);
	}

	static FMenuWay::FMake Trip({ "RoadTrip", 10, FString(), FString(), TEXT("way-trip"), TEXT("Hit the road"), [] { return There("RoadTrip"); }, [] { return Driven(); }, [] { return TripWaits(); },
		[](SMenuScreens& M) { return FGameModes::Start(M.World(), "RoadTrip"); } });
	static FMenuWay::FMake Tide({ "TowerDefense", 20, FString(), FString(), TEXT("way-tide"), TEXT("To the islands"), [] { return There("TowerDefense"); }, [] { return StarsOnIslands(); }, [] { const FTideBoard Board; return Board.Waiting(); },
		[](SMenuScreens& M) { return FGameModes::Start(M.World(), "TowerDefense"); } });
}
