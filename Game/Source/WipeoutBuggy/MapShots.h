#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "MapShots.generated.h"

/**
 * Pictures from the player's camera at places spread over a map's roads, with nobody else there.
 * `/Game/Maps/Dam -JustDrive -MapShots=<full folder>`, and -Spots=8 for how many. `-TripPlaces=<folder> -LandShots` takes the same in the lands of a Road Trip, so the two can be laid side by side.
 */
UCLASS()
class UMapShots : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UMapShots, STATGROUP_Tickables); }

private:
	struct FSpot { FVector At; FVector Way; FString Name; };
	TArray<FSpot> Spots;
	FString Folder;
	int32 Now = -1, Frames = 0;
};
