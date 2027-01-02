#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** A journey to choose from before a trip, a line of data/trip_routes.csv. It has as many stretches as there are bosses, and every stretch leads through one main land. */
struct FTripRoute
{
	FName Name = "CoastRoad";
	FString Title = TEXT("The coast road"), Line, Picture = TEXT("overview");
	/** The first and the last stretch's land, and what the exits in between may lead to. */
	FName Start = "Coast", End = "Coast";
	TArray<FName> Lands;
	/** An own route knows the land of every stretch, and both exits lead there. Empty for all others. See TripOwnRoute.h. */
	TArray<FName> Order;
	/** A house rule that counts from the first second, see data/trip_cards.csv. */
	FName Rule;
	float Crowd = 1.f, Tough = 1.f, Money = 1.f;
	/** The land somebody must have been to before this route is open. All means every one. */
	FName Opens;
};

/** A line of data/trip_levels.csv. All numbers are times the usual. */
struct FTripLevel
{
	FName Name = "Medium";
	FString Title = TEXT("Medium"), Line;
	float Crowd = 1.f, Tough = 1.f, Hits = 1.f, Boss = 1.f, Money = 1.f;
};

namespace TripRoutes
{
	const TArray<FTripRoute>& All();
	const TArray<FTripLevel>& Levels();
	/** The first one when nobody knows the name. */
	const FTripRoute& Route(FName Name);
	const FTripLevel& Level(FName Name);
	void Reload();
}

/** What waits behind an exit besides another land. */
enum class ETripPerk : uint8 { Chest, Repair, Stars, Money, Crowded, Count };

struct FTripExit
{
	int32 Zone = 0;
	ETripPerk Perk = ETripPerk::Chest;
	FVector At = FVector::ZeroVector;
};

/**
 * The way through a trip: which stretch it is, the two exits after every boss, and the moment in which one land becomes the next.
 * ARoadTrip holds one as Journey. The next land is always the player's choice: whoever drives through neither exit stays, and the exits close when the next boss comes.
 */
struct FTripJourney
{
	// ---- F1, page "Road Trip route"
	static inline bool bExits = true;
	/** Seconds from a beaten boss to the exits, and metres from the car to them and to each side. */
	static inline float OpensAfter = 4.f, Ahead = 120.f, Aside = 27.f;
	/** The shortest time the picture between two lands stays, in seconds. */
	static inline float CoverLasts = 2.4f;

	/** Before the land is made: reads what was picked. */
	void Pick();
	/** Once, when everything else of the trip is there. */
	void Begin(ARoadTrip& Trip);
	void Step(ARoadTrip& Trip, float Dt);
	/** While the picture between two lands is up the world stands still, and this runs instead. In real seconds. */
	void Between(ARoadTrip& Trip, float RealDt);
	bool IsBetween() const { return Cover >= 0.f; }
	bool IsOpen() const { return Exits.Num() > 0; }
	void Open(ARoadTrip& Trip);
	void Close(ARoadTrip& Trip);
	void Take(ARoadTrip& Trip, int32 Exit);
	/** How much of the picture is there, 0 to 1, since when it is up, and where it leads. */
	float Shown() const;
	float Age() const { return FMath::Max(Cover, 0.f); }
	const FTripExit& Going() const { return Next; }
	/** The stretch that is running or about to begin, from 0. */
	int32 Stretch() const { return StretchNow; }
	static FString PerkTitle(ETripPerk Perk);
	static const TCHAR* PerkIcon(ETripPerk Perk);
	/** For this stretch and this level. */
	float CrowdNow() const { return Route.Crowd * Level.Crowd * (bCrowded ? 1.3f : 1.f); }
	float ToughNow() const { return Route.Tough * Level.Tough; }
	float XpNow() const { return bCrowded ? 1.4f : 1.f; }
	float MoneyNow() const { return Route.Money * Level.Money; }

	FTripRoute Route;
	FTripLevel Level;
	/** The lands of the stretches so far, the one it is in last. */
	TArray<int32> Lands;
	TArray<FTripExit> Exits;
	/** Seconds since they opened. */
	float OpenFor = 0.f;
	bool bCrowded = false;

private:
	friend struct FTripSave;
	int32 ZoneNamed(const ARoadTrip& Trip, FName Name) const;
	void Arrive(ARoadTrip& Trip);
	void Reward(ARoadTrip& Trip);
	float OpenIn = -1.f, Cover = -1.f, Leave = -1.f;
	int32 StretchNow = 0, BossesWas = 0, Chests = 0, GoldChests = 0;
	bool bMoved = false;
	FTripExit Next;
};
