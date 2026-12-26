#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "TankGuards.generated.h"

class UShapeComponent;

/**
 * Smooth, invisible walls at the water tank, so no car gets caught there: over the two side rooms of the garage, along its inner walls, and in the gaps between
 * the columns beside the entrances. Only cars feel them. They answer no traces at all, so surfers, waves, loot and the camera don't know they are there.
 * The tank is the same model on every map, so these are measured from its middle and need no import.
 */
UCLASS()
class ATankGuards : public AActor
{
	GENERATED_BODY()

public:
	ATankGuards();
	virtual void BeginPlay() override;

	// ---- for the F1 menu
	static inline bool bOn = true, bShown = false, bPastSigns = true;
	/** After one of the first two above has changed. */
	static void Refresh(UWorld* World);
	/**
	 * The two signs beside the entrances are part of the tank's model, and a sign between car and camera would pull the camera in for a moment.
	 * If the camera's way from the car hit one, this is how far along the way it's past, from 0 to 1. Negative if it hit anything else.
	 */
	static float PastSign(const FHitResult& Hit, const FVector& From, const FVector& To);
	/**
	 * True where no car can drive while the walls are on: between them and the tank, under its belly, and in the side room. A car that is there anyway was set
	 * down there, and the game must not keep that place as a good one to put it back to.
	 */
	static bool Behind(const UWorld* World, const FVector& Where);

private:
	void Apply();
	UPROPERTY() TArray<TObjectPtr<UShapeComponent>> Walls;
};

/** Puts them at the tank of any level that has one, so the levels themselves don't have to know about them. */
UCLASS()
class UTankGuardStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
