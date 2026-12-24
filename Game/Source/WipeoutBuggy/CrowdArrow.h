#pragma once

#include "CoreMinimal.h"

class ACrowd;

/**
 * Where the most surfers are, for the arrow that shows while nobody is near the car. With few signs only.
 * It counts who stands where right now and knows nothing about roads, so it stays right however the crowds walk.
 * Nobody has to be asked every frame: a look at everybody takes a few microseconds, five times a second.
 */
class FCrowdArrow
{
public:
	// ---- F1
	static inline bool bOn = true;
	/** Metres. Surfers closer than this are company, and the arrow goes. */
	static inline float Near = 60.f;

	/** Once per frame, in real seconds. */
	void Step(const ACrowd& Crowd, const FVector& Car, float Dt);
	void Reset() { *this = FCrowdArrow(); }

	/** From 0 to 1. */
	float Shown() const { return Alpha; }
	const FVector2f& At() const { return Where; }
	int32 Count() const { return Heads; }

private:
	void Look(const ACrowd& Crowd, const FVector2f& Car);
	/** How many are around a spot. The spot moves to their middle. */
	static int32 Around(const ACrowd& Crowd, FVector2f& Spot);

	FVector2f Where = FVector2f::ZeroVector;
	int32 Heads = 0;
	float Alpha = 0.f, Wait = 0.f, Alone = 0.f;
	bool bCompany = true;
	/** How many stand in each square. Kept, so that it isn't made anew each time. */
	TMap<FIntPoint, int32> Squares;
};
