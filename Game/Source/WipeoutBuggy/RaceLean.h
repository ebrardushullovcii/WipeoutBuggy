#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "RaceLean.generated.h"

/**
 * Abandon Ship runs through a sinking ship, and it leans to one side and then the other while everybody races through it.
 * It works like the ship's own lean, see ShipTrick.cpp: only gravity and the picture lean, the ship never moves, and every car feels the same.
 * Off the ship it's level. How far, how often and from where to where are in data/race_rules.csv. On every other race and map this does nothing.
 */
UCLASS()
class ARaceLean : public AActor
{
	GENERATED_BODY()

public:
	ARaceLean();
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** This race's lean actor, or null where there is none. */
	static ARaceLean* Of(const UWorld* World);
	/** The race that runs has it. */
	static bool IsHere(const UWorld* World);
	/** Adds the ship's gravity pull and sideways slide at Station to Out. */
	void AddTo(float Station, struct FMapForces& Out) const;
	/** Degrees after so many seconds of the race. Above zero the left side of the start is the low one. */
	static float AngleAt(float Seconds);
	/** How much of it somebody feels this far along the road: all of it inside the ship, nothing outside. */
	static float ShareAt(float Station);

	// ---- for the F1 menu
	static inline bool bOn = true;
	/** A number from data/race_rules.csv, or what the menu made of it. */
	static float Num(FName Name);
	/** The same for a name written in the code, Num("ShipLean"), which is made into a name once. See KeptNumbers.h. */
	static float Num(const ANSICHAR* Name);
	static void SetNum(FName Name, float To);

private:
	static inline TMap<FName, float> Changed;
	TWeakObjectPtr<class ACarDeck> Deck;
	virtual void BeginPlay() override;
	float Clock = 0.f;
};

/** Puts it into Abandon Ship's level, so the level itself doesn't have to know about it. */
UCLASS()
class URaceLeanStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
