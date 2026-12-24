#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "LookFilm.generated.h"

/**
 * A short flight over the towers of a speed test's scene, as numbered pictures. Two runs with different console settings fly the same way, so their films can be laid side by side.
 * Tools/Film-Look.ps1 does all of that. By hand: -LookFilm=<folder> next to -SpeedTest=<scene>, with -benchmark -UseFixedTimeStep -FPS=60.
 * -LookSeconds=8 is how long it flies, -LookWait=12 how long the scene runs before that.
 */
UCLASS()
class ULookFilm : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(ULookFilm, STATGROUP_Tickables); }

private:
	void Fly(float Along);

	float Clock = 0.f;
	int32 Shot = 0;
	FVector Middle = FVector::ZeroVector;
	UPROPERTY() TObjectPtr<class ACameraActor> Cam;
};
