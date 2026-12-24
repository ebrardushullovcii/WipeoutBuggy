#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "FadingAir.generated.h"

/**
 * Black Run ends 600 m up in the sky, and gravity fades on the way to the moon: whole at the bottom, 0.4 of it at the top, for the player and for every rival.
 * It works through the same place in the car as the moon's own gravity, see MapForces.h, and like there it only counts in the air.
 * Where it starts, where it ends and what is left are in data/race_rules.csv. On every other race and map this does nothing.
 */
UCLASS()
class AFadingAir : public AActor
{
	GENERATED_BODY()

public:
	AFadingAir();
	virtual void Tick(float Dt) override;

	/** The race that runs has it. */
	static bool IsHere(const UWorld* World);
	/** Share of gravity that is left this far along the road. */
	static float ShareAt(float Station);

	// ---- for the F1 menu
	static inline bool bOn = true;
	/** A number from data/race_rules.csv, or what the menu made of it. */
	static float Num(FName Name);
	static void SetNum(FName Name, float To);

private:
	static inline TMap<FName, float> Changed;
};

/** Puts it into Black Run's level, so the level itself doesn't have to know about it. */
UCLASS()
class UFadingAirStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
