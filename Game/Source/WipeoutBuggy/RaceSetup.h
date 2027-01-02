#pragma once

#include "CoreMinimal.h"

/** One set of race rules, a row of data/race_modes.csv. Classic is the race that leads to the next map. */
struct FRaceRuleRow
{
	FName Name = "Classic";
	FString Title, Line;
	/** What is in the item boxes: All, None, or one item's name from race_items.csv. With None there are no boxes at all. */
	FName Items = "All";
	/** Shares of everybody's health, of how much the rivals go after the player and of how fast they are. Tank is how much of a full boost comes back every second. */
	float Health = 1.f, Fight = 1.f, Pace = 1.f, Tank = 0.f;
	/** With these, whoever is last has to go: for the first time after OutFirst seconds, then every OutSeconds. 0 is never. */
	float OutSeconds = 0.f, OutFirst = 0.f;
	int32 Rivals = 7;
	static const TArray<FRaceRuleRow>& All();
	static const FRaceRuleRow& Of(FName Name);
};

/** How fast and how rough the rivals are, a row of data/race_classes.csv. */
struct FRaceClassRow
{
	FName Name = "Salty";
	FString Title, Line;
	float Pace = 1.f, Fight = 1.f, Prize = 1.f;
	static const TArray<FRaceClassRow>& All();
	static const FRaceClassRow& Of(FName Name);
};

/**
 * Everything that makes two races the same race, as plain values: the course, the rules, who drives along. A cup, the race of the day, and one day a race with friends all start from one of these.
 * Who sits in which car isn't in it, except for a car that everybody gets. The race director gets its own copy before the race begins, and never asks the save or the F1 menu for any of it.
 */
struct FRaceSetup
{
	static constexpr int32 Newest = 1;
	int32 Version = Newest;
	FName Course = "SaltRush";
	/** The longer version of the course, where there is one. */
	bool bLong = true;
	int32 Rivals = 7;
	/** With one rival: which one. */
	FName Rival;
	/** 0 rolls new dice for every start. */
	int32 Seed = 0;
	FName Rule = "Classic", Class = "Salty";
	/** Everybody drives this car. None: everybody brings their own. */
	FName FixedCar;
	/** The club lends the car out with everything built in, so a time says something about the driver. */
	bool bFullCar = false;

	const FRaceRuleRow& Rules() const { return FRaceRuleRow::Of(Rule); }
	const FRaceClassRow& Speed() const { return FRaceClassRow::Of(Class); }
	/** The same race as the one between two maps: only such a race counts for its record and its first win. */
	bool IsPlain() const { return Rule == "Classic" && Rivals == 7 && Class != "Beach" && FixedCar.IsNone() && !bFullCar; }
	/** Its level, such as /Game/Maps/SaltRushLong. */
	FString Level() const;
	/** One short line without spaces, for a friend, a server or the race of the day. FromText refuses what this version doesn't know, and then leaves Out alone. */
	FString ToText() const;
	static bool FromText(const FString& Text, FRaceSetup& Out);
	bool operator==(const FRaceSetup& O) const = default;
};
