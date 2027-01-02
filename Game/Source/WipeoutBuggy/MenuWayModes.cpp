// The signs and postcards of Tower Defense and Survival on the title. Their names and lines stand in data/modes.csv.
#include "Engine/World.h"
#include "GameModes.h"
#include "MenuScreens.h"
#include "MenuWay.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "TripBook.h"
#include "TripDaily.h"
#include "TripRules.h"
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

	static FString TripToday()
	{
		const FName Day = TripDaily::NameOf(TEXT("Day"), TripDaily::Day());
		FTripDare D;
		return FTripBook::Get().Total("Trips") > 0.f && FTripBook::Get().IsOpen("Feature", "Daily") && !TripDaily::BestMedal(Day) && TripDaily::Make(Day, D) ? D.Title : FString();
	}

	static FMenuWay::FMake Trip({ "RoadTrip", 10, TEXT("way-trip"), [] { return There("RoadTrip"); }, [] { return Driven(); }, [] { return TripWaits(); },
		[](SMenuScreens& M) { return FGameModes::Start(M.World(), "RoadTrip"); },
		{ TEXT("Your weapons fire by themselves. You only have to drive."), TEXT("After every boss two exits open, and the signs say what waits there."), TEXT("Cards that belong together wake up something more at two, four and six."),
			TEXT("A trip you leave waits for you, so take a break whenever you like."), TEXT("Every ram shortens a boss fight. Get some speed first.") }, 3, [] { return TripToday(); } });
	static FMenuWay::FMake Tide({ "TowerDefense", 20, TEXT("way-tide"), [] { return There("TowerDefense"); }, [] { return StarsOnIslands(); }, [] { const FTideBoard Board; return Board.Waiting(); },
		[](SMenuScreens& M) { return FGameModes::Start(M.World(), "TowerDefense"); },
		{ TEXT("Your driver goes wherever you click, straight through whoever is in the way."), TEXT("A crate falls in every wave after the first. Click it before it hops away."), TEXT("Every island does something by itself. A sign tells you a wave ahead."),
			TEXT("After every fifth wave you pick one of three prizes, and it stays."), TEXT("A garden gnome hides on one of the islands. Click him and he's yours.") }, 2, [] { const FTideBoard Board; return Board.DayWaits(); } });
}
