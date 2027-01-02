#pragma once

#include "CoreMinimal.h"
#include "Features/IModularFeature.h"

/** Something see-through that burns or glows over the road and stays sharp while the road streaks: from where to where, and how thick. */
struct FWildFlame
{
	FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
	float Thick = 30.f;
};

/** The game tells the streaking road what to leave out. Only this header is shared, so neither side links to the other. */
class IWildRoad : public IModularFeature
{
public:
	static FName FeatureName() { return "WildRoad"; }
	/** Game thread, once for every picture while the road streaks. The ones that matter most come first. */
	virtual void Flames(const UWorld& World, const FVector& Eye, TArray<FWildFlame>& Out) = 0;
};
