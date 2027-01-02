#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
class FJsonObject;
namespace Sign { class FPainter; }

/** One tile on a page of the garage, ready to be drawn. */
struct FTripTile
{
	FName Name;
	/** What the big sign beside the tiles says. */
	FString Title, What;
	/** What to do for it while it's locked, and how far that is. */
	FString How;
	float Now = 0.f, Need = 0.f;
	/** A picture, or empty for a disc in Color with a star on it. bCar is for the long pictures of cars. */
	FString Icon;
	FLinearColor Color = FLinearColor(.1f, .45f, .5f);
	/** A word or two in the corner: "Rank 4", "Won". */
	FString Note;
	/** Small lights under the picture: this many of so many. */
	int32 Level = 0, Most = 0;
	/** Not open: dark with a lock. Hidden: not even its name shows, and What says where to look. */
	bool bOpen = true, bHidden = false, bPicked = false, bNew = false, bCar = false;
	/** Open, but not to be had right now: it costs too much. */
	bool bFaint = false;
	/** The picture lies on a disc in Color, and Note is a price in gas money. */
	bool bDisc = false, bCosts = false;
};

/** A page of the garage that is made of tiles. Whoever has one only says what is on it, and TripTiles.cpp draws it and reads the keys. */
struct FTripTilePage
{
	virtual ~FTripTilePage() = default;
	/** Nothing in it means that the page isn't there. Filter is one of Filters. */
	virtual TArray<FTripTile> Tiles(int32 Filter) const = 0;
	/** What can be shown alone, the first one is everything. F goes through them. */
	virtual TArray<FString> Filters() const { return {}; }
	/** Enter on a tile. False when that isn't possible. */
	virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) { return false; }
	/** What Enter does with this one: "Pick", "Leave at home". Empty for nothing. */
	virtual FString Verb(const FTripTile& Tile) const { return FString(); }
	virtual int32 Columns() const { return 6; }
	/** One line below the tiles: "112 of 214 found". */
	virtual FString Line() const { return FString(); }
	/** False when the key for a new trip should do the same as Enter here. */
	virtual bool CanDriveOff(int32 Filter) const { return true; }
	/** For a page that draws its left side itself, such as a map: everything in this box, and Spot for each of Tiles that can be clicked. False leaves it to the tiles. */
	virtual bool Draw(const Sign::FPainter& P, int32 Filter, int32 Selected, FVector2f At, FVector2f Size, TFunctionRef<void(int32, FVector2f, FVector2f)> Spot) const { return false; }
};

/** The page of an extra, by its place in the garage. Each name is one of FTripPages::EPage. */
enum class ETripShelf : uint8 { None, Dares, Daily, Vacation, Ranks, Secrets, Scrapbook, Trims, Freight, Habits };

/**
 * A piece of Road Trip with a file of its own, such as the dares or the ladders of the cars. The trip calls all of them at the same moments, so none has to touch the others.
 * They live as long as the game, and a trip begins with Start, so everything about the last one has to be forgotten there.
 * What stays between trips goes into FTripBook: Note and SetNote keep a number, and Meta.Count counts for challenges.
 */
struct FTripExtra
{
	virtual ~FTripExtra() = default;
	/** For the saved trip. */
	virtual FName Name() const = 0;
	/** A new trip, after the car has its first weapon, stunt and souvenir and before the numbers are added up. */
	virtual void Start(ARoadTrip& Trip) {}
	/** Every step while the trip runs. */
	virtual void Step(ARoadTrip& Trip, float Dt) {}
	/** Every picture while the trip runs, after the weapons are drawn. */
	virtual void Draw(ARoadTrip& Trip, float Dt) {}
	/** A boss has fallen. BossCount is already one more. */
	virtual void BossDown(ARoadTrip& Trip, FName Who) {}
	/** The end of a trip, before the book adds it up. Whoever wins and drives on ends a second time. */
	virtual void End(ARoadTrip& Trip) {}
	/** The level goes away. Nothing may stay for an ordinary round. */
	virtual void Leave() {}
	/** What it adds to the car's numbers, by stat, as in data/trip_cards.csv. Trip.Meta.Refresh asks again. */
	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName Stat, float Value)> Put) const {}
	/** Whether this weapon, effect, stunt, souvenir or rule may come in this trip. */
	virtual bool Allows(FName Card) const { return true; }
	/** A trip that is left and goes on. Resume comes after Start and before the numbers are added up. */
	virtual void Keep(FJsonObject& Out) const {}
	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) {}
	/** On the screen while driving, in design pixels. */
	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) {}
	/** Its page in the garage, if it has one. */
	virtual FTripTilePage* Page(ETripShelf Shelf) { return nullptr; }
};

/** All of them, called by the trip. */
namespace TripExtras
{
	const TArray<FTripExtra*>& All();
	void Start(ARoadTrip& Trip);
	void Step(ARoadTrip& Trip, float Dt);
	void Draw(ARoadTrip& Trip, float Dt);
	void BossDown(ARoadTrip& Trip, FName Who);
	void End(ARoadTrip& Trip);
	void Leave();
	void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put);
	bool Allows(FName Card);
	void Keep(FJsonObject& Out);
	void Resume(ARoadTrip& Trip, const FJsonObject& From);
	/** Left and Right: where the first plate fits under what already stands in the two upper corners. */
	void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H, float Left = 82.f, float Right = 28.f);
	/** The next free place in an upper corner for a plate this high. Everyone who puts one there asks for it, so that none lies on another. */
	float PlaceLeft(float High);
	float PlaceRight(float High);
	/** What the last Paint has covered, so that the arrows go around it. */
	void Cover(FVector2f At, FVector2f Size);
	const TArray<FBox2f>& Covered();
	FTripTilePage* Page(ETripShelf Shelf);
}

// Each one is made in the file of its name.
FTripExtra& TheTripLadders(); // TripLadders.cpp: every car and driver grows with use
FTripExtra& TheTripDares();   // TripDares.cpp: odd trips and things that make one harder for more pay
FTripExtra& TheTripDaily();   // TripDaily.cpp: the trip of the day
FTripExtra& TheTripDetours(); // TripDetours.cpp: harder and harder after a win on hard
FTripExtra& TheTripVacation(); // TripVacation.cpp: seven stops with a map
FTripExtra& TheTripLaps();    // TripLaps.cpp: the shape of the endless part
FTripExtra& TheTripSecrets(); // TripSecrets.cpp: one in every land
FTripExtra& TheTripDeals();   // TripDeals.cpp: risks at the roadside
FTripExtra& TheTripCurios();  // TripCurios.cpp: what souvenirs do that is more than a number
FTripExtra& TheTripCurios2(); // TripCurios2.cpp: twenty more of them, half with a price, and eight rules
FTripExtra& TheTripScrapbook(); // TripScrapbook.cpp: license plates and letters from drivers
FTripExtra& TheTripRecipes();   // TripRecipes.cpp: two things on the car that do something together
FTripExtra& TheTripPacking();   // TripPacking.cpp: which of the open cards a trip takes along
FTripExtra& TheTripOwnRoute();  // TripOwnRoute.cpp: what a finished own route counts for
FTripExtra& TheTripTrims();     // TripTrims.cpp: things on the car that only look good
FTripExtra& TheTripFreight();    // TripFreight.cpp: something to deliver, and the signs of who sends it
FTripExtra& TheTripHabits();     // TripHabits.cpp: bad habits, wrong turns and bucket lists
FTripExtra& TheTripBossPhotos(); // TripBossPhotos.cpp: three photos of every boss
FTripExtra& TheTripSquads();  // TripSquads.cpp: twelve mixed enemy squads with driving answers
