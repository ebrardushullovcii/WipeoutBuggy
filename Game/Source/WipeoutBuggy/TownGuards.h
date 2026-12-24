#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "TownGuards.generated.h"

class UShapeComponent;
class UStaticMeshComponent;

/**
 * Invisible walls in the dam's sunken town, so no car gets wedged there. The street climbs under the bridge between two roofs and ends below its boards, so that
 * gap is closed, and a pile of lost things with a sign shows it. And where the ground climbs beside a house, a car got caught under the edge of the roof, so the walls stand as far out as the roofs do.
 * Only cars feel them, as at the tank, see TankGuards.h. They are measured from the houses in the level and need no import.
 */
UCLASS()
class ATownGuards : public AActor
{
	GENERATED_BODY()

public:
	ATownGuards();
	virtual void BeginPlay() override;

	// ---- for the F1 menu
	static inline bool bOn = true, bShown = false, bThings = true;
	/** After one of these has changed. */
	static void Refresh(UWorld* World);

private:
	void Apply();
	void AddWall(const FVector& Middle, const FVector& Half, const FRotator& Turn = FRotator::ZeroRotator);
	void AddThings(const FVector& Bridge);
	UPROPERTY() TArray<TObjectPtr<UShapeComponent>> Walls;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Lost;
};

/** Puts them into any level with the dam's houses. */
UCLASS()
class UTownGuardStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
