#pragma once

#include "EndlessLand.h"

class AActor;

/** The worker only knows the formula. Components, collision and scenery stay on the game thread. */
class FTripGround
{
public:
	static TSharedPtr<FTripGround> Make(AActor& Owner, TSharedPtr<const FEndlessLand> Land);
	virtual ~FTripGround() = default;
	virtual void Follow(const FVector& Car) = 0;
	virtual void PrepareLanding(const FVector& Car) = 0;
	virtual float Floor(const FVector2f& At) const = 0;
	virtual int32 Built() const = 0;
};
