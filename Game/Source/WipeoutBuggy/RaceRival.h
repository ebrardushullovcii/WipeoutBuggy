#pragma once

#include <atomic>
#include "CoreMinimal.h"
#include "BuggySim.h"
#include "GameFramework/Actor.h"
#include "RaceData.h"
#include "RaceRival.generated.h"

/** Rivals feel what a place does to a car, like the player: art/race-black-run/game/fading-gravity.patch. */
#define WB_RIVAL_PLACE 1

class UAnimSequence;
class UBoxComponent;
class UCapsuleComponent;
class UPuffField;
class USkeletalMeshComponent;
class UStaticMeshComponent;

/** One of the seven Tank Chasers. Drives with the same physics as the buggy, only with the numbers of its own vehicle. */
UCLASS()
class ARaceRival : public AActor
{
	GENERATED_BODY()

public:
	/** Where the drawn ride is, with its lean and its dive. For everything that comes out of it, see ABuggyPawn::Drawn. */
	FTransform Drawn() const;
	/** Where the fire comes out at rest, from art/rivals/source/rides.py: the bottles of the board, the sled's outboard engine, and the boat's two flares. */
	static FVector PipeAt(int32 Ride, float Side) { return Ride == 0 ? FVector(-146, 54 * Side, 10) : Ride == 1 ? FVector(-172, 0, 3) : FVector(-160, 60 * Side, -20); }
	ARaceRival();
	void Setup(const FRaceRivalRow& Who, const FRaceType& What);
	/** Speeds are shares of the player's car, so a race stays close with a new car and with an upgraded one. */
	void TuneTo(const FRaceType& What, const UBuggyTuning& Car);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float SimTime) override;

	const FBuggyState& GetState() const { return State; }
	void PlaceAt(const FVector& Where, const FVector& Heading, float Speed);
	void ResetState();
	void Knock(const FVector& Push, float SpinSeconds = 0.f, float Side = 1.f);
	void AddBoost(float Amount);
	void SetOthers(const TArray<const AActor*>& Racers);
	/** How fast it may go right now without and with boost, in m/s, from the race director. */
	void SetSpeed(float InTop, float InBoostTop, float InPull = 1.f);
	/** Its own top speeds next to the player's car, in m/s. */
	float OwnTop() const { return BaseTop; }
	float OwnBoost() const { return BaseBoost; }
	/** Something thick to drive through, like corn: the share of speed and push it leaves. */
	void SetThrough(float Share) { FScopeLock Lock(&Guard); Sim.Through = Share; }
	/** What the place does to it, once a frame, as for the player's car. See MapForces.h. */
	void SetPlace(const FMapForces& Is) { FScopeLock Lock(&Guard); Sim.Place = Is; }
	/** The rider flies off and tumbles, the empty ride spins out. */
	void Wipeout(const FVector& Push, float SpinSide = 0.f);
	void ClimbBackOn();
	/** Passes through everyone, for a moment after coming back and after the finish. */
	void SetGhost(bool bGhost);
	/** Is nobody inside it who would bump into it? Only then may it stop being a ghost: two cars that turn solid inside each other get stuck or are thrown apart. */
	bool HasRoom() const;
	bool IsDown() const { return bDown; }
	FVector RiderAt() const;
	/** Are they or their flying rider, as big as they are drawn right now, between these two places? For tests. */
	bool Hides(const FVector& Eye, const FVector& To) const;

	FBuggyInput Input;
	bool bHold = false;
	/** When true, Shared input and speed caps are latched on ARaceDirector's 60 Hz step instead of every render frame. */
	bool bManualLatch = false;
	void LatchInput();

	// ---- For online races, see RaceNet.h
	/** Another game decides about this one, and here it only follows. */
	std::atomic<bool> bMirror{ false };
	void StartTape();
	bool LastMoment(struct FCarMoment& Out) const;
	/** What its own game says about it. bFresh: it was put somewhere else. */
	void Mirror(const FCarMoment& Is, const FBuggyInput& Does, float Boost, bool bFresh);
	/** Pushed from here. For so many seconds nothing that its own game says counts, because it hasn't heard of it. */
	void PushAway(const FVector& Push, float SpinSeconds, float Side, float DeafFor);
	/** Somebody else's car instead of a Tank Chaser's ride: its body, its numbers, its looks and who sits in it. */
	void BeCar(const struct FCarModel& Shape, FName Driver, TFunctionRef<void(UBuggyTuning&)> Numbers);
	FName CarName() const { return Car; }
	const struct FRaceTape* GetTape() const { return Tape.Get(); }

	DECLARE_DELEGATE_FourParams(FOnRaceTouch, ARaceRival*, AActor*, const FVector& /*Point*/, const FVector& /*Normal, away from this rival*/);
	FOnRaceTouch OnTouch;
	DECLARE_DELEGATE_TwoParams(FOnRivalLanded, ARaceRival*, const FBuggyLanding&);
	FOnRivalLanded OnLand;

private:
	UFUNCTION() void Touched(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
	void MoveParts(float Dt);
	/** The rivals' jets of flame, a bit smaller than yours. Made here, after the ride has moved, so they don't trail a picture behind. */
	void MakeJets();

	UPROPERTY() TObjectPtr<UBoxComponent> Hull;
	UPROPERTY() TObjectPtr<UCapsuleComponent> Top;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Wheels[4];
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Prop;
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Rider;
	UPROPERTY() TObjectPtr<UAnimSequence> RideClip;
	UPROPERTY() TObjectPtr<UAnimSequence> WipeClip;
	UPROPERTY() TObjectPtr<UBuggyTuning> Tuning;

	mutable FCriticalSection Guard;
	TSharedPtr<struct FRaceTape> Tape;
	FName Car;
	/** A second car that only shows itself, where this one drives. */
	TWeakObjectPtr<class ABuggyPawn> CarLook;
	void MoveCar(float Dt);
	friend struct FRaceMoment;
	FBuggySim Sim;
	FBuggyInput Shared;
	bool bReady = false;
	float BaseTop = 21.f, BaseAccel = 0.f, BaseBoost = 30.f, NowTop = 21.f, NowBoost = 30.f;

	FBuggyState State;
	TArray<const AActor*> Racers;
	float HullHeight = 75.f, WheelRadius = 30.f, PivotHeight = 95.f;
	float WheelTurn[4] = {};
	/** The size the ride is drawn in, for one that is right in front of the lens. See FRaceFeel::RivalSize. */
	float Shown = 1.f;
	/** The same for a rider who flies on their own. */
	float RiderShown = 1.f;
	float PropTurn = 0.f, Lean = 0.f, Dive = 0.f, LeanAmount = 0.f;

	bool bDown = false;
	float LyingTime = 0.f;
	FVector FlyPos = FVector::ZeroVector, FlyVel = FVector::ZeroVector, FlyAxis = FVector::RightVector;
	FQuat FlyTurn = FQuat::Identity;
	float FlySpin = 0.f;
};
