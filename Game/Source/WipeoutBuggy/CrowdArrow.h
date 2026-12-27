#pragma once

#include "CoreMinimal.h"

class ACrowd;
class ARoundGame;

/**
 * One direction to the last few stragglers in either HUD. Never point to an ordinary crowd mid-wave.
 * It counts who stands where right now and knows nothing about roads, so it stays right however the crowds walk.
 * Nobody has to be asked every frame: a look at everybody takes a few microseconds, five times a second.
 */
class FCrowdArrow
{
public:
	// ---- F1
	static inline bool bOn = true;
	static inline int32 LastFew = 5;
	static inline float HitSeconds = 3.f;
	/** Both HUDs use the same rule. Testable without projecting anything onto the screen. */
	static bool RecentHit(double Clock, double Hit) { return Clock >= Hit && Clock - Hit < HitSeconds; }
	static int32 AtTank(const ACrowd& Crowd);
	static bool CanSearch(const ARoundGame& Round);
	/** Metres. Surfers closer than this are company. */
	static inline float Near = 60.f;
	/** The arrow goes once this share of the biggest crowd is company, but always at 8 surfers or a boss. With 0 a single surfer is enough. */
	static inline float Share = .25f;

	/** Once per frame, in real seconds. */
	void Step(const ARoundGame& Round, const FVector& Car, float Dt);
	void Reset() { *this = FCrowdArrow(); }

	/** From 0 to 1. */
	float Shown() const { return Alpha; }
	const FVector2f& At() const { return Where; }
	int32 Count() const { return Heads; }

private:
	void Look(const ACrowd& Crowd, const FVector2f& Car);
	/** Whether enough are near the car. Looks for the biggest crowd too, unless there are plenty anyway. */
	bool HasCompany(const ACrowd& Crowd, const FVector2f& Car);
	/** How many are around a spot. The spot moves to their middle. */
	static int32 Around(const ACrowd& Crowd, FVector2f& Spot);

	FVector2f Where = FVector2f::ZeroVector;
	int32 Heads = 0;
	float Alpha = 0.f, Wait = 0.f, Alone = 0.f;
	bool bCompany = true;
	/** How many stand in each square. Kept, so that it isn't made anew each time. */
	TMap<FIntPoint, int32> Squares;
};
