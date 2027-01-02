#pragma once

#include "CoreMinimal.h"

/** A car, a driver or a first weapon on the page before a trip. */
struct FTripChoice
{
	FName Name;
	FString Title;
	/** What makes it different in a trip, in one or two short sentences. */
	FString What;
	/** What to do for it while it's locked, and how far that is. Empty when it's open. */
	FString How;
	float Now = 0.f, Need = 0.f;
	bool bOpen = true, bPicked = false;
};

/** Which challenges a page shows. */
enum class ETripGoalKind : uint8 { All, Open, Done, Card, Garage, Money };

/** One challenge. */
struct FTripGoal
{
	FName Name;
	FString Title, What;
	/** What it opens, in words: "Car: Dragster". */
	FString Opens;
	float Now = 0.f, Need = 1.f;
	bool bDone = false;
	/** Met in the last trip, or in the one that is running. */
	bool bNew = false;
	/** What it opens, and a secret one says neither its name nor what to do until it's met. */
	FName Kind, Thing;
	bool bSecret = false;
	/** Met, but what it opens was there already. */
	bool bHad = false;
};

struct FTripRecord
{
	FString Title, Value;
	/** Beaten in the last trip. */
	bool bNew = false;
	/** Nothing to show yet. */
	bool bNone = false;
};

/** One thing in the shop between trips. */
struct FTripWare
{
	/** For Buy: "SparkPlugs", "Car.Dragster", "Tuning.Buggy". */
	FName Key;
	/** Upgrade, Car or Tuning, which is for one car alone. Group is its place in the shop. */
	FName Kind, Group;
	FString Title, What;
	/** A picture from the game. */
	FString Icon;
	/** What to do before it is for sale at all, and how far that is. */
	FString How;
	float Now = 0.f, Need = 0.f;
	/** Most is 0 when it has no end. */
	int32 Level = 0, Most = 1, Price = 0;
	bool bCanBuy = false, bOpen = true;
	bool IsEndless() const { return Most <= 0; }
	bool IsFull() const { return Most > 0 && Level >= Most; }
};

/**
 * What stays between trips: the car and driver that were picked, challenges, what they open, records, and the shop with its own money.
 * Cards, weapons and levels of a trip never stay, and none of this touches the main game's garage or its points.
 * It has a file of its own beside the player's other saves, RoadTripBook. A test keeps it in memory only.
 * Every list works before a trip is open.
 */
class FTripBook
{
public:
	static FTripBook& Get();

	// ---- for the screens
	TArray<FTripChoice> Cars() const;
	TArray<FTripChoice> Drivers() const;
	/** What a trip can start with: the car's own weapon first, then every weapon that has learned its trick in a trip before. */
	TArray<FTripChoice> Weapons() const;
	/** One card of a set to start every trip with, won by carrying six of it at once. No badge comes first. */
	TArray<FTripChoice> Badges() const;
	/** All challenges, those that are almost done first and those that are done last. */
	TArray<FTripGoal> Goals() const;
	TArray<FTripRecord> Records() const;
	/** The next few that are the closest, for the garage. */
	TArray<FTripGoal> Next(int32 Many) const;
	/** What the last trip met, for its end. */
	TArray<FTripGoal> Fresh() const;
	/** The one that was closest in the last trip and isn't met yet, for "one more try". False when there is none. */
	bool Closest(FTripGoal& Out) const;
	/** Before a trip. Kind is Car, Driver, Weapon or Badge. False when it's locked. The weapon None is the car's own. */
	bool Pick(FName Kind, FName Name);
	FName Car() const;
	FName Driver() const;
	/** The set the next trip starts with one card of. */
	FName Badge() const;
	/** The journey and how hard it is. */
	TArray<FTripChoice> Routes() const;
	FName Route() const;
	FName Hardness() const;
	bool IsRouteOpen(FName Name) const;
	/** Whether that one was finished, and how many bosses fell on it at best. */
	bool Finished(FName OfRoute, FName OnLevel) const;
	int32 BossesOn(FName OfRoute, FName OnLevel) const;
	/** What the next trip starts with. */
	FName Weapon() const;

	/** A dare brings its own car, driver and way. As long as one is set here, it counts instead of what was picked. */
	struct FLoan
	{
		FName Dare, Car, Driver, Route, Level, Gun, Land; // Land only if it begins somewhere else than its route does
		int32 Seed = 0;
		/** Nothing that was bought or won counts, and every card is open. */
		bool bFair = false;
		/** What was picked in the garage counts, and only the way is given. */
		bool bOwn = false;
	};
	FLoan Loan;

	// ---- the shop. Its code is in TripShop.cpp
	/** Gas money, picked up on the road. */
	int32 Money() const { return FMath::FloorToInt(Purse); }
	/** What a challenge pays when the car or driver it opens is there already. */
	static constexpr float HadPays = 300.f;
	/** What the last trip has earned, or the running one so far. */
	int32 Earned() const { return FMath::FloorToInt(Running.FindRef("Money") + Won); }
	/** Small upgrades, the tuning of the picked car, then the cars that aren't there yet. */
	TArray<FTripWare> Shop() const;
	bool Buy(FName Key);
	/** What all upgrades together have cost so far. */
	int32 Spent() const;
	/** Gives all upgrades and tuning back for what they cost. Cars stay. Returns the money. */
	int32 Refund();
	int32 Level(FName Key) const { return FMath::RoundToInt(Bought.FindRef(Key)); }
	/** What the upgrades and this car's tuning add, by stat. Nothing with the switch off. */
	TMap<FName, float> Extras(FName ForCar) const;
	void Pay(int32 More) { Purse = FMath::Max(Purse + More, 0.f); Save(); }
	void BuyAll();

	// ---- for the trip
	bool IsOpen(FName Kind, FName Name) const;
	/** The same, but also on a fair trip, where IsOpen hides what was won before. */
	bool IsOpenAlways(FName Kind, FName Name) const;
	/** What challenges give for good, and nobody has without them: Skill and Skill3 (a weapon comes at level 2 and 3), Target (weapons hit this surfer harder), Local (more XP and money in this land). */
	TArray<FName> Earned(FName Kind) const;
	static constexpr float TargetMore = .15f, LocalMore = .15f;
	/** One of the first few trips, and no more than one boss beaten in any. The car is saved once then. */
	bool IsBeginner() const { return !Loan.bFair && Totals.FindRef("Trips") < 5.f && Bests.FindRef("Bosses") < 2.f; }
	/** Reads what this trip has counted. True when a challenge was met just now, and it's in Out. */
	bool Look(const TMap<FName, float>& Trip, FTripGoal& Out);
	void Begin();
	/** A trip that was left goes on: what it has been paid for already, so that nothing counts twice. */
	void Resume(const TMap<FName, float>& Before);
	const TMap<FName, float>& PaidSoFar() const { return Added; }
	/** Adds a trip to the totals. Again for the same trip, it only adds what is new since then. */
	void Finish(const TMap<FName, float>& Trip, FName Car, FName Driver, bool bWon);
	void LearnedTrick(FName Weapon);
	/** All the numbers challenges want for one land, such as BestAir@Moon. */
	static TArray<FName> CountsIn(FName Zone);

	// ---- what was seen in the garage, and what stays there
	/** Opened since somebody last looked at it. Kind is that of a challenge: Card, Car, Driver, Badge, Dare, Look, Feature. */
	bool IsNew(FName Kind, FName Name) const;
	int32 News(FName Kind) const;
	void Seen(FName Kind, FName Name);
	/** Cards that are open but aren't wanted in any trip. */
	bool StaysHome(FName Card) const { return !Loan.bFair && Home.Contains(Card); }
	/** False when too few would be left. */
	bool LeaveHome(FName Card, bool bHome);
	/** For F1: meets the one that is closest to done, so that what it opens can be seen right away. False when all are done. */
	bool MeetNext();
	int32 AtHome() const { return Home.Num(); }
	void AllAlong() { Home.Reset(); Save(); }
	/** Any number that a piece of the mode wants to keep between trips. Put the piece in front: "Ladder.Buggy". */
	float Note(FName Key) const { return Notes.FindRef(Key); }
	const TMap<FName, float>& AllNotes() const { return Notes; }
	/** Takes away every number that Old says yes to. */
	void Prune(TFunctionRef<bool(FName)> Old) { for (auto It = Notes.CreateIterator(); It; ++It) if (Old(It.Key())) It.RemoveCurrent(); Save(); }
	void SetNote(FName Key, float Value) { if (Value == 0.f) Notes.Remove(Key); else Notes.FindOrAdd(Key) = Value; Save(); }
	/** How often something has happened in all trips together, and the most in one. */
	float Total(FName Count) const { return Totals.FindRef(Count) + Running.FindRef(Count) - Added.FindRef(Count); }
	float Best(FName Count) const { return FMath::Max(Bests.FindRef(Count), Running.FindRef(Count)); }
	/** How to open something, or null when nothing is in its way. */
	bool HowToOpen(FName Kind, FName Name, FTripGoal& Out) const;
	/** The name of whatever a challenge can open. */
	static FString TitleOf(FName Kind, FName Name);

	// ---- for the browser, which keeps the text in its own storage, and for the F1 menu
	FString Text() const;
	bool Read(const FString& Text);
	void Forget();
	void OpenAll();
	/** One challenge alone, as if it had just been met. */
	void Meet(FName Goal);
	/** One more of this from the shop, for nothing. */
	void Gift(FName Key) { Bought.FindOrAdd(Key) += 1.f; Save(); }
	static void Reload();

private:
	FTripBook();
	FString WriteJson(const TSharedRef<class FJsonObject>& Root) const;
	void Save() const;
	float NowOf(const struct FTripGoalInfo& G) const;
	FTripGoal Show(const FTripGoalInfo& G) const;
	/** Sums over all trips, and the best of a single one. */
	TMap<FName, float> Totals, Bests;
	/** What the running trip has in the totals already. */
	TMap<FName, float> Added, Running;
	TSet<FName> Done, New, Tricks, Home, Unseen;
	/** Met in this trip for something that was open already. */
	TSet<FName> Had;
	void Meet(const FTripGoalInfo& G);
	TMap<FName, float> Notes;
	/** This book is from before most cards had to be found, so what was open then stays open. */
	bool bOldHand = false;
	/** Best minutes with each car, and how often it won. */
	TMap<FName, float> CarBest, CarWins;
	/** Levels of what was bought, and what was paid for it. */
	TMap<FName, float> Bought, Paid;
	float Purse = 0.f;
	/** What the awards of this trip have paid. */
	float Won = 0.f;
	TSet<FName> NewRecords;
	FName PickedCar, PickedDriver, PickedWeapon, PickedBadge, PickedRoute, PickedLevel;
};
