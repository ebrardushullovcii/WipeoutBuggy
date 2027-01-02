#pragma once

#include "CoreMinimal.h"
#include "TripCards.h"
#include "TripMoney.h"
#include "TripSets.h"
#include "TripSpecial.h"
#include "TripStunts.h"

class ARoadTrip;
struct FBuggyLanding;

/** What the cards on the screen are about. */
enum class ETripPick : uint8 { None, Level, Chest, Rule, Merge, Lap };

/**
 * How the player gets stronger in a trip: the cards, stunts, souvenirs and rules, what the car and the driver add, and what a trip counts for its challenges.
 * ARoadTrip holds one as Meta, and Meta may look at everything in the trip. What stays between trips is in TripBook.h.
 */
struct FTripMeta
{
	/** Once, when a trip begins: after the car and its first weapon are there. */
	void Start(ARoadTrip& Trip);
	/** Every step while the trip runs. */
	void Step(ARoadTrip& Trip, float Dt);
	/** At the end of a trip, wrecked, won or left, right before it is saved. Whoever wins and drives on ends a second time. */
	void End(ARoadTrip& Trip);
	/** The trip's level goes away. Nothing of it may stay for an ordinary round. */
	void Leave();
	void Landed(ARoadTrip& Trip, const FBuggyLanding& Touch) { Stunts.Landed(Trip, *this, Touch); }
	/** What was picked for this trip, for ARoadTrip::BeginPlay. */
	static FName Car();
	static FName Driver();
	/** The car on the road, also after a break or on a dare. */
	static FName OnRoad(const ARoadTrip& Trip);

	// ---- the cards. Draw these, and nothing else
	const TArray<FTripCard>& Cards(const ARoadTrip& Trip) const { return Deck; }
	/** "Level up!", "Treasure!" */
	FString Heading() const;
	ETripPick About() const { return Now; }
	/** Everything in the chest is yours already: one key goes on, whatever it points at. */
	bool TakesAll() const { return Now == ETripPick::Chest; }
	FName FromPocket; // the card that was put aside, while the cards it came back with are shown
	int32 RollsLeft() const { return Rolls; }
	int32 ThrowsLeft() const { return Throws; }
	bool CanRoll() const { return Now == ETripPick::Level && Rolls > 0; }
	bool CanThrow(int32 Index) const;
	/** For the slots: the weapon or effect under the selection, or null. */
	const FOffer* OfferAt(int32 Index) const { return Deck.IsValidIndex(Index) && (Deck[Index].Kind == ETripCard::Weapon || Deck[Index].Kind == ETripCard::Effect) ? &Deck[Index].Offer : nullptr; }
	/** The next thing a boss has left behind is waiting for wheels on the ground. */
	bool OwesRule() const { return RulesOwed > 0; }

	// ---- used by TripChoices.cpp
	void Deal(ARoadTrip& Trip, ETripPick About);
	/** For the screen: goes up with every new set of cards, and which of the last ones was taken or thrown out. */
	int32 Dealt = 0, Took = INDEX_NONE, Threw = INDEX_NONE;
	/** Takes one. False when it isn't there. Another pick can follow at once. */
	bool Take(ARoadTrip& Trip, int32 Index);
	bool Roll(ARoadTrip& Trip);
	bool Throw(ARoadTrip& Trip, int32 Index);
	void Close() { Deck.Reset(); Now = ETripPick::None; }
	void Give(ARoadTrip& Trip, FName Name, int32 Many = 1);
	/** Takes off everything Give can put on. */
	void Strip(ARoadTrip& Trip) { Stunted.Reset(); Souvenirs.Reset(); Rules.Reset(); TuneUps.Reset(); AddUp(Trip); }
	/** The first weapon that was picked for this trip. None is the car's own. */
	FName FirstGun() const { return PickedGun; }
	/** How good a first weapon is from the start: with what was bought for it, and how often it was used. */
	int32 FirstLevel(FName Gun, int32 Rank) const;
	int32 GunRankHere = 1; // what this car gives its own first weapon

	// ---- what the car has
	TArray<FTripHas> Stunted, Souvenirs, Rules, TuneUps;
	int32 Stunt(FName Name) const { return TripCards::Count(Stunted, Name); }
	int32 Souvenir(FName Name) const { return TripCards::Count(Souvenirs, Name); }
	bool Rule(FName Name) const { return TripCards::Count(Rules, Name) > 0; }
	/** What souvenirs, rules, tune-ups and the car add to this number, all together. */
	/** Somebody was beaten: who it was and with what, for the challenges and the album. Beat@KiteSurfer, With@SharkPack. */
	void WentDown(const ARoadTrip& Trip, const FSurfer& S, const struct FDamageFrom& From);
	float Sum(FName Stat) const { return Sums.FindRef(Stat); }
	/** How much harder everything hits right now. 0.5 is 50%. */
	float DamageNow() const { return Harder; }
	bool UseUp(FName Of);
	static constexpr int32 StuntLevels = 3;
	int32 StuntPlaces() const { return 3 + FMath::RoundToInt(Shop.FindRef("StuntPlace")); }
	FTripStunts Stunts;
	FTripSets Sets;
	FTripSpecial Special;
	/** The set this car counts for from the start. */
	FName CarSet() const { return SetOfCar; }
	/** The badge this trip began with. */
	FName Badge;
	/** How many gold levels a weapon has. */
	int32 Gold(FName Weapon) const { return Golds.FindRef(Weapon); }
	static constexpr int32 GoldLevels = 5;
	/** Two weapons have become this one. */
	void Merged(ARoadTrip& Trip, FName Super);
	/** F1: one more gold level, of this way or any. */
	void GiveGold(ARoadTrip& Trip, FName Weapon, FName Way = NAME_None);
	/** Adds everything up again, after a set has changed. */
	void Refresh(ARoadTrip& Trip) { AddUp(Trip); }
	float WeaponMore(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) const { return Sets.More(Trip, S, Weapon) * Special.More(Trip, S) * Known(S); }
	/** What challenges and the shop add against this one. */
	float Known(const FSurfer& S) const;
	/** More XP and money in a land that the player knows well. */
	float AtHome() const { return LandMore; }
	/** How much harder a car built for ramming hits a boss it drives into: 1 without anything, up to about 2.5. */
	float BossRam() const;
	FTripMoney Money;
	int32 MoneyNow() const { return FMath::FloorToInt(Counted.FindRef("Money")); }

	// ---- what the trip counts
	void Count(FName What, float More);
	void Best(FName What, float Value);
	const TMap<FName, float>& Counts() const { return Counted; }

	/** For tests and films: which card to take, instead of asking. */
	TFunction<int32(const TArray<FTripCard>&)> Decide;
	/** Every card that was taken, with the minute, for the reports. */
	TArray<FString> Taken;

private:
	friend struct FTripSave;
	friend struct FTripLadders;
	friend struct FTripDriverRanks;
	friend struct FTripDares;
	friend struct FTripDaily;
	friend struct FTripDetours;
	friend struct FTripLaps;
	friend struct FTripSecrets;
	friend struct FTripDeals;
	friend struct FTripCurios;
	friend struct FTripCurios2;
	friend struct FTripScrapbook;
	friend struct FTripRecipes;
	friend struct FTripPacking;
	void AddUp(ARoadTrip& Trip);
	void TuneCar(ARoadTrip& Trip);
	void DealLevel(ARoadTrip& Trip, TConstArrayView<FName> NotThese);
	void OpenChest(ARoadTrip& Trip);
	/** Chests that were ordered in the shop, by the clock. */
	void Deliver(ARoadTrip& Trip);
	FTripCard Card(const ARoadTrip& Trip, const FOffer& O) const;
	FTripCard Card(const FTripPart& P) const;
	/** Every weapon that can go on in gold, and one such card. */
	TArray<FName> CanGold(const ARoadTrip& Trip) const;
	FTripCard GoldCard(ARoadTrip& Trip, FName Weapon);
	bool FindGold(ARoadTrip& Trip, FTripCard& To, TConstArrayView<FName> NotThese);
	void ForTheSet(ARoadTrip& Trip, TConstArrayView<FName> NotThese);
	bool FindStunt(ARoadTrip& Trip, FTripCard& Out, TConstArrayView<FName> NotThese, bool bOwnedOnly = false);
	const FTripPart* RandomSouvenir(float Luck, bool bRare);
	bool Allowed(FName Name) const;
	/** A new weapon that came late or that the player is good with starts higher. */
	void Lift(const ARoadTrip& Trip, FOffer& O) const;
	void Apply(ARoadTrip& Trip, const FTripCard& C);
	void Have(FName Name);

	TArray<FTripCard> Deck;
	ETripPick Now = ETripPick::None;
	int32 Rolls = 0, Throws = 0, RulesOwed = 0;
	TSet<FName> Out;
	TMap<FName, float> Sums, Counted, Shop;
	TSet<FName> Evolved;
	/** From the challenges, for the whole trip. */
	TSet<FName> Targets, Locals;
	/** How many levels higher a weapon comes. */
	TMap<FName, int32> Skills;
	float LandMore = 0.f;
	int32 Delivered = 0;
	/** Numbers that some challenge wants for this land, car, driver, route or level alone, by the plain name: AirSeconds is AirSeconds@Moon. */
	TMap<FName, TArray<FName>> Here;
	/** The boss that fell last. */
	FName BossGone;
	int32 HereZone = -1;
	FName CarStat, PickedGun, SetOfCar;
	TMap<FName, int32> Golds;
	float PerLevel = 0.f, MostOfIt = 0.f, Harder = 0.f, XpWas = 0.f, XpRest = 0.f, NextLook = 0.f, Unhurt = 0.f, HealthWas = 0.f, SizeNow = 1.f;
	/** What the car of a round gets on top of its health, because a trip has no tower to hide at. */
	float CarHealth = 1.f;
	float TopSpeed = -1.f, MostHealth = -1.f, RamDamage = 0.f, RamSlowdown = 1.f, RamTaken = 1.f, SumSpeed = 0.f;
	int32 RankWas = 0, KillsWas = 0, BossesWas = 0, ChestsWas = 0, StarsWas = 0, ThiefWas = 0;
	FVector LastAt = FVector::ZeroVector;
	FRandomStream Dice;
};
