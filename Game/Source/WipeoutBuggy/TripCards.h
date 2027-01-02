#pragma once

#include "CoreMinimal.h"
#include "Loadout.h"

/** What a card in a trip can be. Weapons and effects are those of the ordinary rounds. The rest only exists in here, in data/trip_cards.csv. */
enum class ETripCard : uint8
{
	Weapon, Effect,
	/** A way of driving that hurts the crowd. The car has room for three, with three levels each. */
	Stunt,
	/** From chests. Small or strange, and as many as you find, also of the same kind. */
	Souvenir,
	/** One big change to the trip, after every boss. */
	Rule,
	/** When nothing else is left to improve, for as long as the trip goes on. */
	TuneUp,
	/** Two weapons become one, or stay two. */
	Merge, Keep,
	/** A weapon at its last level goes on in gold, one of several ways at a time. Name is the weapon and Way is how. */
	Gold,
	/** A great prize that only exists in endless laps. */
	Lap
};

/** One line of data/trip_cards.csv. */
struct FTripPart
{
	FName Name, Stat, Stat2;
	ETripCard Kind = ETripCard::Stunt;
	FString Title, What;
	float Value = 0.f, Value2 = 0.f;
	int32 Rarity = 0;
};

/** One card, ready to be drawn. Whoever draws it needs nothing else. */
struct FTripCard
{
	/** For the picture. */
	FName Name;
	ETripCard Kind = ETripCard::Weapon;
	FString Title, What;
	/** The small line: "Weapon, level 3", "Evolves now", "Souvenir, your 2nd". */
	FString Detail;
	/** 0 common, 1 rare, 2 epic. */
	int32 Rarity = 0;
	/** What it is after this pick, and before. 0 when it is new. */
	int32 Level = 1, From = 0;
	/** This very pick teaches a weapon its trick. */
	bool bEvolves = false;
	/** Held for the next pick. */
	bool bHeld = false;
	/** The weapon it goes with, if any: "Evolves Shark pack". */
	FString GoesWith;
	/** Gold only: Heavy, Quick, Wide or Double. */
	FName Way;
	/** For weapons and effects only. */
	FOffer Offer;
};

/** Something with a level, or a number of the same. */
struct FTripHas { FName Name; int32 Count = 1; };

namespace TripCards
{
	/** Everything in data/trip_cards.csv that is ready, in its order. Read once, and again with Reload. */
	const TArray<FTripPart>& All();
	void Reload();
	const FTripPart* Find(FName Name);
	int32 Count(const TArray<FTripHas>& In, FName Name);
	/** What a kind of card is called on the card. */
	const TCHAR* KindName(ETripCard Kind);
	/** The words of a weapon or effect in a trip. Some of them talk about towers in an ordinary round. */
	FString What(const FLoadout& Load, FName Name);
	FString Title(const FLoadout& Load, FName Name);
	/** Weapons that only do something between towers. A trip never offers them. */
	bool NeedsTowers(FName Weapon);
}
