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
	/** For phones: only the car and the rivals get their spots, next to the sun's real shadows of everything else. */
	static inline bool bCars = false;
	/** How dark the tight one right under them is, 0 to 1. */
	static inline float Under = 0.9f;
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
