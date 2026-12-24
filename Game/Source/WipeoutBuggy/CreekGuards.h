#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "CreekGuards.generated.h"

class UBoxComponent;

/**
 * Invisible walls in the creek on the coast, so no car gets wedged there. Under the first bridge both banks climb right up to the boards. A car drove up there and
 * ended up jammed under them, or on its roof. Now the banks end in a wall there. And beside the geyser, a slope leads around the corner under the big rock.
 * Only cars feel them, as at the tank, see TankGuards.h. They need no import.
 */
UCLASS()
class ACreekGuards : public AActor
{
	GENERATED_BODY()

public:
	ACreekGuards();
	virtual void BeginPlay() override;

	// ---- for the F1 menu
	static inline bool bOn = true, bShown = false;
	/** After one of these has changed. */
	static void Refresh(UWorld* World);

private:
	void Apply();
	void AddWall(const FVector& Middle, const FVector& Half, const FQuat& Turn);
	UPROPERTY() TArray<TObjectPtr<UBoxComponent>> Walls;
};

/** Puts them into any level with the coast's first bridge. */
UCLASS()
class UCreekGuardStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
