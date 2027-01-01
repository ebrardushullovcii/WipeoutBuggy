#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"
#include "Subsystems/WorldSubsystem.h"
#include "SoftSpots.generated.h"

class AActor;

/**
 * The cheapest shadows there are: the sun casts none, and everything gets one long soft spot on the ground, on the side away from the sun.
 * Two draw orders for all of them. Lost on purpose: true outlines, shadows on walls and on other things. Off unless somebody turns it on.
 */
UCLASS()
class USoftSpots : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** F1 > Light & shadows, or -SpeedOn=SoftSpots=1. */
	static inline bool bOn = false;
	/** For phones: when the sun throws no real shadows, the car and the rivals get one small spot each. */
	static inline bool bCars = false;
	/** The sun throws real shadows. Then nobody gets a spot. */
	static inline bool bReal = false;
	/** The surfers' simple spots (FSpeedLab::bStandInCrowdBlobs) begin with this model, 0 for everybody to 3 for the farthest ones. The nearer ones throw real shadows, and nobody gets both. */
	static inline int32 CrowdFrom = 0;
	/** How dark those are, 0 to 1. */
	static inline float CrowdDark = 0.55f;
	/** How dark the tight one right under them is, 0 to 1. */
	static inline float Under = 0.7f;
	/** 0 to 1. */
	static inline float Dark = 0.8f;
	/** How far away the surfers' spots still show, in metres. */
	static inline float SurfersUpTo = 110.f;

	static void Set(bool bWant);

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(USoftSpots, STATGROUP_Tickables); }

private:
	/** Something this wide and tall, in cm, with its feet Above the ground. */
	void Put(FInstancePool& Pool, const FVector& Ground, const FVector& Up, float Radius, float Tall, float Above, float Shade) const;
	bool FindGround(const FVector& From, float Down, const AActor* Without, FVector& OutAt, FVector& OutUp) const;
	bool Prepare();
	void PutStill();
	void PutMoving();
	void Clear();

	UPROPERTY() TObjectPtr<AActor> Holder;
	FInstancePool Moving, Still;
	/** Where a shadow falls on flat ground, and how long it is for each cm of height. */
	FVector Away = FVector::ForwardVector;
	float Long = 1.f, NextStill = 0.f, StillDark = -1.f, SleepAccum = 0.f;
	int32 StillFor = -1;
};
