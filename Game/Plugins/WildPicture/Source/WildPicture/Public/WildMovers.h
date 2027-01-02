#pragma once

#include "CoreMinimal.h"
#include "Features/IModularFeature.h"

/** Something that moves by itself: a box where it was in the last picture, turned as it was, and how far it has come since. */
struct FWildMover
{
	FVector Was = FVector::ZeroVector;
	FVector Moved = FVector::ZeroVector;
	FVector Half = FVector::ZeroVector;
	FQuat Turn = FQuat::Identity;
};

/** The game tells the made up pictures what moves. Only this header is shared, so neither side links to the other. */
class IWildMovers : public IModularFeature
{
public:
	static FName FeatureName() { return "WildMovers"; }
	/** Game thread, once for every made up picture. Whatever is near the eye and moved in this very step. */
	virtual void Gather(const UWorld& World, const FVector& Eye, TArray<FWildMover>& Out) = 0;
	/** True when 120 Hz pacing (FPhonePace) is on an in-between frame where gameplay did not step. */
	virtual bool IsBetween() const { return false; }
	/** Called when in-between pictures turn off so tracking stops and held buffers are freed. */
	virtual void Clear() {}
};
