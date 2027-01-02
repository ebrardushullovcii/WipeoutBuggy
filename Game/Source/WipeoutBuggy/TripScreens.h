#pragma once

#include "CoreMinimal.h"
#include "MenuPointer.h"
#include "RaceSettings.h"
#include "SignKit.h"
#include "TripDeck.h"
#include "TitleCar.h"
#include "TripOwnRoute.h"

class ARoadTrip;
struct FKey;
struct FTripGoal;
struct FTripTile;
struct FTripTilePage;

/** The pages of Road Trip besides driving: the garage before a trip, the cards, the pause and the end. ARoadTrip holds one as Pages. The garage is in TripScreens.cpp, the pause and the end in TripStop.cpp and the cards in TripDeck.cpp. */
struct FTripPages
{
	friend struct FTripDares;
	friend struct FTripDaily;
	friend struct FTripHabits;
	friend class FTripWalk;
	/** In the order of the garage: drive, grow, collect. Those from Dares on are made of tiles, see TripExtras.h. */
	enum EPage : uint8 { Routes, Cars, Drivers, Weapons, Badges, Freight, Dares, Daily, Vacation, Shop, Trims, Ranks, Habits, Home, Goals, Album, Secrets, Scrapbook, Records, Count };

	/** Set by the menu: the next trip opens with the garage. Whoever restarts goes straight back on the road. */
	static inline bool bFirst = false;

	bool IsOpen() const { return bOpen; }
	void Open(ARoadTrip& Trip, EPage At = Routes);
	/** True when the page took the key. */
	bool Press(ARoadTrip& Trip, const FKey& Key);
	void Paint(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);

	/** The pause and the end of a trip. */
	static bool IsStopped(const ARoadTrip& Trip);
	void Stop(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	bool PressStop(ARoadTrip& Trip, const FKey& Key);

	/** Every picture, in the time of the screen. */
	void Tick(ARoadTrip& Trip, double Now);
	/** Something is up that can be clicked. */
	bool WantsMouse(const ARoadTrip& Trip) const;
	/** In design pixels. */
	void MouseMoved(ARoadTrip& Trip, FVector2f At);
	void Click(ARoadTrip& Trip);

	/** The picture between two lands: the whole way with its stretches, and the car moving on to the next. */
	void Between(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) const;
	/** The loading screen of a trip: the land it starts in, until the first pictures run smoothly. Shown from 1 to 0 as it goes. */
	static void Arriving(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H, float Shown);

	/** How much smaller the pages are on a narrow screen. The mouse has to know. */
	float Smaller = 1.f;
	FTripDeck Deck;
	/** A picture of the car with what it wears, for the page of car stuff. */
	FTitleCar Model;
	void ShowModel(ARoadTrip& Trip);
	FName ModelOf;
	double ModelAt = 0.;
	bool bModel = false;
	/** Where an own route is put together. It lies over the page of routes. */
	FTripMapDesk Desk;
	Sign::FSpots Spots;
	/** The settings page of the race's pause, because the round's belongs to the round's menus. */
	FRaceSettings Settings;

private:
	void Turn(int32 Way);
	void TurnTo(EPage To);
	/** The page of tiles, or null for one that is drawn in TripScreens.cpp. */
	static FTripTilePage* TilesOf(EPage Of);
	/** Whether there is anything on it at all. */
	static bool Exists(EPage Of);
	/** The first page of a part of the garage that is there, or Count. */
	static EPage FirstIn(int32 Part);
	/** The page to begin with after a trip: what has just come, or else this one if it's there. */
	static EPage NewOr(EPage Usual);
	/** What the trip has opened, without what belongs to a page that isn't there yet. */
	static TArray<FTripGoal> Opened();
	/** The switch for a trip with nothing bought. It comes with the shop. */
	static bool HasBare();
	/** How many new things wait on it. */
	static int32 NewOn(EPage Of);
	/** It has to be opened by a challenge first. */
	static bool IsLocked(EPage Of, FTripGoal& How, FString& What);
	// What every page of the garage has: TripGarageLook.cpp.
	/** The land behind it, the way back, the four parts with their pages, and the gas money. */
	void PaintFrame(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void PaintTabs(const Sign::FPainter& P, ARoadTrip& Trip, float W);
	/** The big sign in the lower right corner: off on the road. */
	void PaintDrive(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	/** Words to choose from, in one row. Returns how high it is. */
	float PaintFilters(const Sign::FPainter& P, const TArray<FString>& Names, FVector2f At, float Room);
	/** Everything about the one that is looked at, on the plate at the right. More paints something of its own above the last button, MoreHigh pixels of it. */
	void PaintSide(const Sign::FPainter& P, ARoadTrip& Trip, const FTripTile& Tile, const FString& Verb, float W, float H, float MoreHigh = 0.f, TFunction<void(FVector2f At, float Wide)> More = nullptr);
	/** A shelf of cards, as many in a row as fit. Foot is the room that stays free below it. */
	void PaintShelf(const Sign::FPainter& P, ARoadTrip& Trip, const TArray<FTripTile>& All, FVector2f At, FVector2f Room);
	/** The challenges that are the closest to being done, so there is always a reason for one more. */
	void PaintNext(const Sign::FPainter& P, FVector2f At, float Room);
	/** How far something has come on the screen since the page was turned, from 0 to 1. */
	float In(float After, float Long = .28f) const;
	/** Scrolls so that the row that is looked at can be seen, and says which one is the first. */
	int32 FirstShown(int32 Row, int32 Rows, int32 Whole);

	void PaintTiles(const Sign::FPainter& P, ARoadTrip& Trip, const FTripTilePage& Of, float W, float H);
	void PaintChoices(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void PaintGoals(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void PaintRecords(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void PaintLocked(const Sign::FPainter& P, const FTripGoal& How, const FString& What, float W, float H);
	int32 Many() const;
	int32 Columns() const;
	void Drive(ARoadTrip& Trip);
	void PaintRoutes(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void TakeRoute(ARoadTrip& Trip);
	/** Off on the own route that lies on the desk. */
	void TakeOwnRoute(ARoadTrip& Trip, bool bDrive);
	/** A trip waits that was left: go on with it or start another one. */
	void PaintWaiting(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void GoOnLater(ARoadTrip& Trip);

	void Pause(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void Won(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	void Wrecked(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	/** What the trip has opened, big and with a picture, before the board with the numbers. TripReveal.cpp. */
	void Reveal(const Sign::FPainter& P, ARoadTrip& Trip, float W, float H);
	bool HasReveal(const ARoadTrip& Trip) const;
	TArray<FTripGoal> Unwrapped() const;
	void EndReveal();
	void Found(const Sign::FPainter& P, const ARoadTrip& Trip, FVector2f At, bool bBelow) const;
	void Question(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H);
	void Ask(const FString& Title, const FString& Yes, TFunction<void()> Act);
	void GoOn(ARoadTrip& Trip);
	void Again(ARoadTrip& Trip);
	void Leave(ARoadTrip& Trip);

	EPage Page = Routes;
	int32 Selected = 0;
	/** Which tiles or challenges show, and the page that was open last in each part of the garage. */
	int32 Filter = 0;
	EPage LastIn[4] = { Routes, Dares, Shop, Goals };
	/** When a new tab began to come down, or 0 as long as it waits for somebody to look. */
	TMap<int32, double> Landing;
	/** How far down it is, from 0 to 1. Order is its place among those that come at once. */
	float Landed(ARoadTrip& Trip, int32 Of, int32 Order);
	bool bOpen = false, bWaiting = false;
	/** The last thing that moved in the garage was a key and not the mouse. */
	bool bKeys = true;
	/** The first row of the list that shows, and how wide the shelf was: a wide screen has more in a row. */
	int32 FirstRow = 0;
	float ShelfWide = 0.f;

	/** Before starting over or leaving: what's lost and what stays. */
	struct FAsk { FString Title, Go; TFunction<void()> Yes; };
	FAsk Asked;
	FName Before;
	FVector2f Mouse = FVector2f(-1.f, -1.f);
	double Now = 0, PageAt = -100, TurnedAt = -100;
	float Dt = .016f;
	/** 1 pause, 2 won, 3 wrecked, 4 the garage. */
	uint8 Was = 0;
	float Soft = 0.f;
	/** Challenges whose prize was shown already. Whoever wins and drives on ends twice. */
	TSet<FName> Shown;
};
