#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Loadout.h"
#include "PropArt.h"
#include "LootField.generated.h"

class ARoundGame;

/** A chest on the map. It watches you, clacks its teeth when it is about to leave, and hops off when you are too slow. */
struct FChest
{
	FVector At = FVector::ZeroVector;
	float Yaw = 0;
	/** On the crowd's clock. */
	double Born = 0, Until = 0;
	bool bLanded = false, bLeaving = false, bJump = false;
	float Clack = 0;
	FPropMemo Memo;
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
	/** This many chests over the coming wave, one after the other. */
	void PlanWave(int32 Count);
	/** Drops one right here. Jump chests are those that need a good jump. */
	void Drop(const FVector& At, bool bJump);
	/** For the F1 menu: right in front of the car, or one on every spot. */
	void DropAhead();
	void DropEverywhere();
	void Advance(float Dt);
	void Draw(FPropArt& Art, float Dt);
	/** What a chest would show now, without a chest. */
	void Open();

	// ---- the pick
	bool IsPicking() const { return bPicking; }
	const TArray<FOffer>& Offers() const { return Signs; }
	/** Takes a sign. Returns the super weapon it made, if any. */
	FName Take(int32 Sign);
	/** The world runs again. */
	void Close();

	const TArray<FChest>& Chests() const { return Boxes; }
	float SecondsLeft(const FChest& C) const;
	int32 Spots() const { return Places.Num(); }

	/** A test decides by itself, without the screen and without a pause. */
	TFunction<int32(const TArray<FOffer>&)> Decide;
	int32 Opened = 0, Missed = 0, Seen = 0;
	/** Everything that was picked this round, with the wave: for the tests. */
	TArray<FString> Picks;

	// ---- from the F1 menu
	static inline float StaySeconds = 0.f, ChestScale = 1.f;

private:
	struct FPlan { double At; int32 Place; };
	void Touch(int32 Chest);
	double Now() const;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	TArray<FTransform> Places;
	TArray<FPlan> Plan;
	TArray<FChest> Boxes;
	TArray<FOffer> Signs;
	bool bPicking = false;
	FRandomStream Dice;
};
