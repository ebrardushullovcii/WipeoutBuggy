#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "Subsystems/WorldSubsystem.h"
#include "RaceBelts.generated.h"

class ARaceDirector;
struct FRacer;

/** One row of data/race_belts.csv, in metres along the race road. */
struct FRaceBelt
{
	FString Title;
	float From = 0.f, Until = 0.f;
	/** Its middle, to the right of the road's middle, and half its width. */
	float Side = 0.f, Half = 4.f;
	/** In m/s along the road. Below zero it runs against the race. */
	float Speed = 0.f;
	/** One that looks like a carpet: a woven runner whose pattern moves along with the arrows. */
	bool bCarpet = false;
	/** Where its arrows are right now. */
	float Phase = 0.f;
};

/**
 * Belts on a race road. Whoever drives on one is carried along, the player like every rival, through the same place in the car as the airport map's belts:
 * FMapForces::Carry in MapForces.h (PR 175). For the rivals it needs SetPlace in RaceRival.h, too. Without both the belts only lie there, so the race stays fair.
 * Any race can have belts: they are rows in data/race_belts.csv.
 */
UCLASS()
class ARaceBelts : public AActor
{
	GENERATED_BODY()

public:
	ARaceBelts();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** This race's belts, or null where there are none. */
	static ARaceBelts* Of(const UWorld* World);
	static TArray<FRaceBelt> Read(FName Track);
	const TArray<FRaceBelt>& All() const { return Belts; }

	/** How fast the ground under this racer moves, in cm/s. */
	FVector Under(const FRacer& X) const;
	/** What this racer has taken on from the belts so far, in cm/s, so other track forces can combine with it. */
	FVector CarryOf(int32 RacerId) const { return Ride.IsValidIndex(RacerId) ? Ride[RacerId] : FVector::ZeroVector; }
	/** Where a rival who wants to be at Lane goes instead, once a belt is right ahead: off one that runs against it, onto one that helps. */
	float LaneFor(const FRacer& X, float Lane, float Edge) const;
	/**
	 * How fast a belt takes this racer back, in m/s: above zero only on a belt that runs against the race, and only while the racer moves.
	 * Whoever drives there makes way on the belt while the belt takes most of it back, and is slow for a while without being stuck.
	 * A car that stands still although the belt runs under it hangs on something, so for that one this is zero.
	 */
	float TakesBack(const FRacer& X) const;

	// ---- for the F1 menu
	static inline bool bOn = true, bRivalsKnow = true;
	/** A car that drives against a belt doesn't count as stuck or blocked. */
	static inline bool bNotStuck = true;
	/** The magic carpets are carpets. Off is only the arrows, as before. */
	static inline bool bCarpets = true;
	/** 1 is the speed from the table. */
	static inline float Share = 1.f;
	/** Belts that run against the race are slower while the player drives a slow car. */
	static inline bool bEasy = true;

private:
	void Draw(float Dt);
	/** The part of the carpets that lies still, once. */
	void Weave();
	/** The pattern that runs along one of them, around the player. */
	void DrawPattern(const FRaceBelt& B, float Here);
	/** How fast a belt really runs right now, in m/s along the road. The same for everybody, because the rivals copy the player's speed. */
	float Runs(const FRaceBelt& B) const;

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Look;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Cloth;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> PatternLook;
	FInstancePool Arrows, Pattern;
	bool bWoven = false;
	TArray<FRaceBelt> Belts;
	/** What each racer has taken on from the belts so far, by its Id. */
	TArray<FVector> Ride;
};

/** Puts them into every race that has rows in the table. */
UCLASS()
class URaceBeltStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
