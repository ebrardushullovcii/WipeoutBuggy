#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FBuggyLanding;
struct FDamageFrom;
struct FSurfer;
struct FTripMeta;

/** One line of data/trip_sets.csv: weapons, effects, stunts and souvenirs that belong together. */
struct FTripSet
{
	FName Name;
	FString Title;
	FLinearColor Color = FLinearColor::White;
	TArray<FName> Members;
	/** What two, four and six of them do. */
	FString What[3];
};

/**
 * Whoever goes one way with the cards gets more than the sum of them: two, four and six of a set change how the car fights, and each set does it in its own way.
 * Weapons, effects, stunts, souvenirs and rules count one each, whatever their level, a merged weapon counts two, and every car counts as one of its own set.
 */
struct FTripSets
{
	static constexpr int32 Steps = 3;
	static constexpr int32 Needs[Steps] = { 2, 4, 6 };
	static const TArray<FTripSet>& All();
	static void Reload();
	static const FTripSet* Find(FName Set);
	/** The sets this card belongs to, as places in All(). */
	static const TArray<int32>& Of(FName Card);

	// ---- for the screens
	int32 Has(FName Set) const;
	int32 Has(int32 Index) const { return Counts.IsValidIndex(Index) ? Counts[Index] : 0; }
	/** 0 to 3: how many steps of this set are there. */
	int32 Tier(FName Set) const;
	static int32 TierOf(int32 Count) { return Count >= Needs[2] ? 3 : Count >= Needs[1] ? 2 : Count >= Needs[0] ? 1 : 0; }
	/** The set with the most, at least two. INDEX_NONE without one. */
	int32 Leading() const;
	/** Would this card, new on the car, count for the set? */
	bool IsNew(const ARoadTrip& Trip, const FTripMeta& Meta, FName Card) const;

	// ---- called by FTripMeta
	void Recount(ARoadTrip& Trip, const FTripMeta& Meta);
	/** The plain numbers, added to those of souvenirs and rules. */
	void Put(TFunctionRef<void(FName, float)> Add) const;
	void Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt);
	void Draw(ARoadTrip& Trip) const;
	void Landed(ARoadTrip& Trip, FTripMeta& Meta, const FBuggyLanding& Touch);
	float More(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) const;
	void Hit(ARoadTrip& Trip, FSurfer& S, FName Weapon, float Damage);
	void Beaten(ARoadTrip& Trip, const FSurfer& S);
	/** F1: as if the car had so many more of this set. */
	static inline TMap<FName, int32> Extra;
	/** Without the badge and F1, for the challenges. */
	TArray<int32> Real;

private:
	friend struct FTripSave;
	struct FBreaker { FVector2f At = FVector2f::ZeroVector, Way = FVector2f::ZeroVector; float Left = 0.f; TSet<int32> Had; };
	struct FPop { FVector At = FVector::ZeroVector; float Health = 0.f; double When = 0.; };
	struct FWhirl { FVector2f At = FVector2f::ZeroVector; float Left = 0.f, Wide = 0.f; };
	struct FGhost { int32 To = 0; float Damage = 0.f, Left = 0.f; };
	bool IsOf(FName Card, FName Set) const;
	void Boom(ARoadTrip& Trip, FTripMeta& Meta, bool bFar);
	TArray<int32> Counts;
	TArray<FBreaker> Breakers;
	TArray<FPop> Pops;
	TArray<FGhost> Ghosts;
	FWhirl Whirl;
	uint32 Seen = 0;
	float NextBreaker = 3.f, NextBeat = 4.f, NextWhirl = 5.f, Wild = 0.f, WildRest = 0.f, Fast = 0.f, FlipRush = 0.f, NextShock = 0.f, NextCount = 0.f, NextBossRam = 0.f;
	int32 WildKills = 0, KillsWas = 0, RammedWas = 0, Rammed = 0;
};
