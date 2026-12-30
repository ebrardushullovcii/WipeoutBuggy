#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "GameFramework/Actor.h"
#include "RacePlaneRules.h"
#include "Subsystems/WorldSubsystem.h"
#include "RacePlane.generated.h"

class ARaceDirector;
class AStaticMeshActor;
class UBoxComponent;
class UStaticMeshComponent;
struct FRacer;

/**
 * Flight 10 at the end of Final Boarding Call. When the first racer passes the call it starts to roll, and from then on its tail is the finish line.
 * Whoever crosses it drives up the ramp and is brought to a seat. When the door closes the plane takes off, and the race is over for a player who isn't on it.
 * The moving finish and the way to the seats need art/race-airport/game/plane.patch, and carrying the cars needs PR 175 and SetPlace in RaceRival.h.
 * Without any of them, or switched off in the F1 menu, the plane stands behind the last line with its door open and the race ends at that line.
 * What moves is in RacePlaneRules.h.
 */
UCLASS()
class ARacePlane : public AActor
{
	GENERATED_BODY()

public:
	ARacePlane();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** Null in every other race. */
	static ARacePlane* Of(const UWorld* World);

	// ---- for the race
	/** The station where this racer has finished. Track is the length of the course. */
	float LineFor(const ARaceDirector& Race, const FRacer& X, float Track) const;
	/** Rivals close behind it steer for the door. */
	float LaneFor(const FRacer& X, float Lane) const;
	/**
	 * How fast this rival has to go from now on to be at the door Spare seconds before it closes, in m/s.
	 * Zero as long as it can afford to wait for the player: until that takes the share From of what its car can do. And zero again once the door is out of its reach.
	 */
	float HurryFor(const FRacer& X, float Spare, float From);
	/** It crossed the line in time and belongs to the plane now. */
	bool Carries(const FRacer& X) const;
	/** The plane door has closed and nobody else can board. */
	bool IsShut() const { return bHere && Now.IsShut(); }
	/** Braking against the plane, on the way to the seat. */
	FBuggyInput Settle(const FRacer& X) const;

	// ---- for the F1 menu
	static inline bool bRolls = true;
	static inline RacePlane::FNumbers Numbers;
	/** The same as it counts in this race: on a longer track with faster cars the plane has a bigger head start. */
	static RacePlane::FNumbers Used();
	void StartNow();
	/** What it is doing, in a few words. */
	FString Says() const;
	void RaceFromHere();

private:
	friend struct FRaceMoment;
	struct FSeat
	{
		int32 Id = -1, Number = 0;
		float Age = 0.f, Still = 0.f, Lost = 0.f;
		/** From 0 to 1 on the way through the air into the seat, for whoever ended up beside the door. Below zero it drives by itself. */
		float Glide = -1.f;
		FTransform From;
		/** Fixed to this place in the plane. */
		bool bFixed = false;
		FTransform Place;
	};
	const FSeat* FindSeat(int32 Id) const { return Taken.FindByPredicate([Id](const FSeat& S) { return S.Id == Id; }); }

	/** A new race, or a new start of this one. */
	void Rewind();
	/** Puts it where it waits, or behind the line if it doesn't roll. Not any more once somebody is close enough to see it. */
	void ChooseEnd();
	void SeatNewcomers();
	void MovePassengers(float Dt);
	FTransform FrameAt(float Tail, float High, float Climb, float Speed) const;
	void Solid(bool bOn);

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	UPROPERTY() TArray<TObjectPtr<UBoxComponent>> Boxes;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Door;
	/** The plane from the level, floor and hull, and where they stand seen from its tail. */
	TArray<TPair<TWeakObjectPtr<AStaticMeshActor>, FTransform>> Look;

	RacePlane::FState Now;
	FTransform Frame;
	FVector Speed = FVector::ZeroVector;
	TArray<FSeat> Taken;
	/** The rivals, by Id, who have stopped waiting for the player and go for the door. */
	TSet<int32> Hurries;
	/** Everyone's height above the ground while they still stood on their wheels, by Id, in cm. */
	TArray<float> Rest;
	TArray<bool> Carried;
	/** The run of the race that all this belongs to. */
	int32 Run = -1;
	/** This race ends at the plane. */
	bool bHere = false;
	bool bWarned = false;
	float DoorDown = 0.f;
};

/** Puts it into Final Boarding Call's level, so the level itself doesn't have to know about it. */
UCLASS()
class URacePlaneStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
