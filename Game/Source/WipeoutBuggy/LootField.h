#pragma once

#include "CoreMinimal.h"
#include "CarGround.h"
#include "GameFramework/Actor.h"
#include "Loadout.h"
#include "PropArt.h"
#include "LootField.generated.h"

class ARoundGame;

/** A chest on the map. It watches you, clacks its teeth when it is about to leave, and hops off when you are too slow. */
struct FChest
{
	FVector At = FVector::ZeroVector;
	/** What it lies on. It floats when the water is higher. */
	double Floor = 0;
	float Yaw = 0;
	/** On the crowd's clock. */
	double Born = 0, Until = 0;
	bool bLanded = false, bLeaving = false, bJump = false;
	/** Golden: on a roof, a cliff or an island that takes a good jump. Its loot is better. */
	bool bGold = false;
	float Stay = 45;
	float Clack = 0;
	/** Where its owner was beaten. It jumps from there to where a car can fetch it, in so many seconds. Zero falls from the sky. */
	FVector From = FVector::ZeroVector;
	float Hops = 0.f;
	/** How high it jumps over the straight line, in cm. */
	float Peak = 0.f;
	/** How long it is in the air. */
	float InAir() const;
	/** A jump this far is an event, with a trail and a sign. A shorter one is only a hop. */
	static constexpr double BigHop = 1000.;
	double HopFar() const { return Hops > 0.f ? FVector::Dist2D(From, At) : 0.; }
	bool IsBigHop() const { return HopFar() >= BigHop; }
	/** On its jump, after this share of it. */
	FVector OnArc(double A) const { return FMath::Lerp(From, At, A) + FVector(0, 0, Peak * 4. * A * (1. - A)); }
	/** Where it is right now while it jumps, and where it lies otherwise. */
	FVector Flying(double Clock) const { return bLanded || Hops <= 0.f ? At : OnArc(FMath::Clamp((Clock - Born) / Hops, 0., 1.)); }
	FPropMemo Memo;
};

/** What a chest brings when nothing on the car can get better any more. In this order on the cards, and by number in a saved round. */
enum class EFullPrize : uint8 { None, Xp, Points, Repair };

struct FFullOffer
{
	EFullPrize Kind = EFullPrize::None;
	FString Name, What;
	/** What it does right now, in numbers. */
	TArray<FString> Lines;
	bool bBest = false;
};

/**
 * Loot: chests that drop onto the map's loot spots during a wave and run out, and the pick of 1 of 3.
 * The world stands still while the player picks. What the pick does is up to the Loadout.
 */
UCLASS()
class ALootField : public AActor
{
	GENERATED_BODY()

public:
	ALootField();
	void Setup(ARoundGame* InRound);
	void Clear();
	/** Advances one queued chest weapon preload while the world is covered by the loot screen. */
	void StepPreload();
	/** This many chests over the coming wave, one after the other. */
	void PlanWave(int32 Count);
	/** Count across waves. Most waves only budget one, so rounding each wave would give none. */
	int32 MapCount(int32 Previous, int32 Count) const;
	static inline bool bCarriers = true, bShowCarriers = true;
	/** Prizes a wave plans, on the map and on marked enemies together. One, and more in the middle of the round, where the car is built. F1 changes how many that is, below 0 is rules.csv. */
	static inline float ManyPrizes = -1.f;
	/** F1: the last wave with several prizes. Below 0 it is PrizesToWave in rules.csv. */
	static inline float LastPrizes = -1.f;
	// ---- a chest when everything is full, see FullChest.cpp
	/** From F1, and below 0 it is what rules.csv says, or garage_points.csv for the points. The last three are percent of a whole one. */
	static inline float FullXp = -1.f, FullPoints = -1.f, FullTank = -1.f, FullCar = -1.f, FullTowers = -1.f;
	/** The screen shows the three cards for a full car. */
	bool IsFullChest() const { return bPicking && bFull; }
	TArray<FFullOffer> FullOffers() const;
	/** The one that helps most right now. */
	EFullPrize BestFull() const;
	/** Takes one of them. bAlways: from now on without asking, until the round is over. */
	void TakeFull(EFullPrize Kind, bool bAlways = false);
	/** Gives it right here, without a card. */
	void GiveFull(EFullPrize Kind);
	/** Taken without asking for the rest of this round. None asks. */
	EFullPrize Always = EFullPrize::None;
	static const TCHAR* NameOf(EFullPrize Kind);
	int32 XpNow() const;
	int32 PointsNow() const;
	/** Garage points from chests in this round. They are in the profile already. */
	int32 Points = 0;
	/** So many chests of this round found nothing left to improve. */
	int32 FullOnes = 0;
	static int32 Prizes(int32 Wave)
	{
		const FGameData& D = FGameData::Get();
		return Wave >= D.Rule("PrizesFromWave") && Wave <= (LastPrizes >= 0.f ? LastPrizes : D.Rule("PrizesToWave")) ? FMath::Max(FMath::RoundToInt(ManyPrizes >= 0.f ? ManyPrizes : D.Rule("PrizesPerWave")), 1) : 1;
	}
	static inline float MapShare = -1.f, LooseShare = -1.f, CarrierStay = -1.f;
	static float MapFraction() { return MapShare >= 0.f ? MapShare : FGameData::Get().Rule("MapChestShare"); }
	static float LooseFraction() { return LooseShare >= 0.f ? LooseShare : FGameData::Get().Rule("LooseChestShare"); }
	static float CarrierSeconds() { return CarrierStay >= 0.f ? CarrierStay : FGameData::Get().Rule("CarrierSeconds"); }
	/** Leave the earliest drops on the map if the boats cannot take them all. */
	int32 GiveAway(int32 Room)
	{
		const int32 N = FMath::Clamp(Room, 0, Plan.Num());
		Plan.SetNum(Plan.Num() - N, EAllowShrinking::No);
		return N;
	}
	/** Drops one right here. Jump chests are those that need a good jump. CustomStay overrides ChestSeconds when > 0 (unless F1 StaySeconds is set). bQuiet: whoever drops it plays the sound. */
	void Drop(const FVector& At, bool bJump, float CustomStay = 0.f, bool bQuiet = false);
	/** One from a saved round, exactly where it was and for as long as it had left. Falls: how long it has been in the air, or below 0 when it lies there. */
	void PutBack(const FVector& At, bool bJump, bool bGold, float Left, float Falls);
	/** For the F1 menu: right in front of the car, or one on every spot. */
	void DropAhead(bool bGold = false);
	/** A golden one, wherever that is. For the big events of the maps. */
	void DropGold(const FVector& At) { Drop(At, false); Boxes.Last().bGold = true; }
	void DropEverywhere();
	/** Three on exactly the same spot in front of the car, which have to end up side by side. */
	void DropTogether();
	/** Between the two chests that are closest to each other, seen from above, in metres. 0 with fewer than two. */
	float Closest() const;
	void Advance(float Dt);
	void Draw(FPropArt& Art, float Dt);
	/** What a chest would show now, without a chest. Luck: more than a golden chest has, for this one chest. Below 0 is the usual. */
	void Open(bool bGold = false, float Luck = -1.f);

	// ---- the pick
	bool IsPicking() const { return bPicking; }
	/** The merges this chest asks about first. While there are any, there are no signs yet. */
	const TArray<FName>& Asks() const { return Merges; }
	/** Merge into this one, or none to keep both weapons. Then the chest shows its three signs. False if it has nothing more to show. */
	bool Answer(FName Super);
	const TArray<FOffer>& Offers() const { return Signs; }
	void Take(int32 Sign);

	// ---- a second roll, and throwing something out. How often is in rules.csv: LootRerolls per wave and LootThrowOuts per round.
	/** So many new rolls are left in this wave, for all of its chests together. */
	int32 RollsLeft() const { return FMath::Max(MostRolls() - (RolledIn == WaveNow() ? Rolled : 0), 0); }
	int32 ThrowsLeft() const { return FMath::Max(MostThrows() - ThrownOuts, 0); }
	/** There is one left, the signs hang, and at least one of the new ones would be something else. */
	bool CanRoll() const;
	/** New signs instead of these. What hangs there now only comes again when there isn't enough else. */
	bool Roll();
	/** The car can go without this sign for the rest of the round, and at least one sign stays. */
	bool CanThrow(int32 Sign) const;
	/** This one is never offered again in this round. Another one takes its place, or none when nothing else is left. */
	bool ThrowOut(int32 Sign);
	/** Goes up with every new roll and everything thrown out. The save watches it. */
	int32 SignsChanged = 0;
	/** F1: both can be used again, and nothing is thrown out any more. */
	void GiveBack();
	static int32 MostRolls() { return RollsPerWave >= 0 ? RollsPerWave : UsualRolls(); }
	static int32 MostThrows() { return ThrowsPerRound >= 0 ? ThrowsPerRound : UsualThrows(); }
	static int32 UsualRolls() { return FMath::RoundToInt(FGameData::Get().Rule("LootRerolls")); }
	static int32 UsualThrows() { return FMath::RoundToInt(FGameData::Get().Rule("LootThrowOuts")); }
	/** The world runs again. */
	void Close();

	const TArray<FChest>& Chests() const { return Boxes; }
	/** Where chests can land. These are the map's hidden places. */
	const TArray<FTransform>& AllPlaces() const { return Places; }
	/** Where the chests of this map stand, from the table. */
	void ReadPlaces();
	/** F1: a chest that somebody lost lands where a car can fetch it, and at least this many metres from the border. */
	static inline bool bLand = true;
	/** F1: how high a lost chest jumps when nothing is in the way, in metres, whether its sign travels along, and how long its trail stays after it has landed. */
	static inline float HopHigh = 8.f, HopTrail = 1.f;
	static inline bool bHopSign = true;
	/** How high it has to jump from here to there without going through a railing, a wall, a rock or a tower, in cm. bFree: whether it gets there that way. */
	float HopPeak(const FVector& From, const FVector& To, bool* bFree = nullptr) const;
	static inline float FromBorder = 25.f;
	/** Where a brand new car gets to and back. */
	const FCarGround& Ground() const { LookAtWater(); return CarGround; }
	/** A place for something that a car should fetch: right here when it is easy to get to and nothing else lies there, or else the nearest such place. */
	bool IsEasy(const FVector2f& At) const;
	/** Where a chest lost here lands: right here if a new car easily gets there, or else at the nearest such place. Never on top of another one. */
	FVector Landing(const FVector& Where) const;
	static constexpr float LandReach = 12000.f;
	/** The same for a star. It may also lie at the edge, as long as a car comes close enough to pick it up. */
	FVector StarLanding(const FVector& Where, float PickupReach) const;
	float SecondsLeft(const FChest& C) const;
	int32 Spots() const { return Places.Num(); }
	int32 GoldSpots() const { int32 N = 0; for (const bool b : Hard) N += b; return N; }
	bool IsGold() const { return bOpenGold; }

	/** A test decides by itself, without the screen and without a pause. */
	TFunction<int32(const TArray<FOffer>&)> Decide;
	/** Without it, a test takes the card for a full car that helps most. */
	TFunction<EFullPrize()> DecideFull;
	/** Without it, a test says yes to the first merge. */
	TFunction<FName(const TArray<FName>&)> DecideMerge;
	/** Without these, a test never rolls again and throws nothing out, so its rounds stay what they were. The second one says which sign goes, or none. */
	TFunction<bool(const TArray<FOffer>&)> DecideRoll;
	TFunction<int32(const TArray<FOffer>&)> DecideThrow;
	int32 Opened = 0, Missed = 0, Seen = 0, EnemyDrops = 0, MarkedDrops = 0, MapDrops = 0;
	/** Everything that was picked this round, with the wave: for the tests. */
	TArray<FString> Picks;

	// ---- from the F1 menu
	/** F1: how many cards a chest offers. 0 is the rule LootChoices. */
	static inline int32 Cards = 0;
	static inline float StaySeconds = 0.f, ChestScale = 1.f, GoldLuck = 1.2f;
	/** Below 0 is what the rules say. */
	static inline int32 RollsPerWave = -1, ThrowsPerRound = -1;

private:
	friend class FRoundSave;
	int32 Incoming = 0; // catches kept in a checkpoint, opened one at a time
	struct FPlan { double At; int32 Place; };
	void Touch(int32 Chest);
	bool Deal();
	/** Signs for this chest, with its luck. */
	TArray<FOffer> DrawSigns(bool bRareForSure, TConstArrayView<FName> NotThese = {}, int32 Count = 0);
	int32 MostWeapons() const;
	int32 WaveNow() const;
	/** Their pictures and models are on the way before anybody picks. */
	void PreloadSigns();
	/** The wave of the last new roll and how many there were in it, and how much was thrown out in this round. */
	int32 RolledIn = -1, Rolled = 0, ThrownOuts = 0;
	double Now() const;
	/** Whether there's room for a chest here, seen from above. */
	bool IsFree(const FVector& At) const;
	/** This spot, or the nearest one beside the chests that are there already. */
	FVector Beside(const FVector& At) const;
	/** How much of a spot's surroundings is a drop or water. Measured, so a new map needs no list. */
	float DropAround(const FVector& At) const;
	TArray<bool> Hard;
	bool bOpenGold = false;
	/** The open chest's own luck, from Open. It lasts until the next chest opens, so it still counts when the signs are dealt after a merge question. */
	float OpenLuck = -1.f;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	TArray<FTransform> Places;
	/** Looked at again whenever the water has fallen. */
	mutable FCarGround CarGround;
	mutable float SeenWater = -1e9f;
	void LookAtWater() const;
	FVector2f BorderLow = FVector2f(-1e7f, -1e7f), BorderHigh = FVector2f(1e7f, 1e7f);
	TArray<FPlan> Plan;
	TArray<FChest> Boxes;
	/** The clock at the last step. If it is earlier now, the clock started again and the chests' times go back with it. */
	double TimeBefore = 0;
	void KeepTime();
	TArray<FOffer> Signs;
	TArray<FName> Merges;
	/** Merges that were answered with "keep both", and when on the loadout's clock. */
	TMap<FName, double> Rested;
	TArray<FName> PendingPreloads;
	bool bPicking = false;
	/** Nothing was left to improve, so this chest has the other three cards. */
	bool bFull = false;
	/** The sign is in the car already, and the screen closes in a moment. A save from here must not bring the signs back. */
	bool bTook = false;
	FRandomStream Dice;
};
