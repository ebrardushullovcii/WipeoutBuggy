#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "TankGuards.generated.h"

class UBoxComponent;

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
	static inline bool bOn = true, bShown = false;
	/** After one of the two above has changed. */
	static void Refresh(UWorld* World);

private:
	void Apply();
	UPROPERTY() TArray<TObjectPtr<UBoxComponent>> Walls;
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
