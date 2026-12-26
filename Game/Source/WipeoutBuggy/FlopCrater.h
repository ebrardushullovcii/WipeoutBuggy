#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"

class ARoundGame;

/**
 * What the monster truck's belly flop leaves behind: a crater as wide as the truck is long, and three crabs who hold up 10, 10 and 2.
 * The models are in art/car-tricks/belly-flop-crater and come in with Import-Weapons.ps1. Without them nothing is drawn, as before.
 * Nothing here stops a car or hurts anybody.
 */
struct FFlopCrater
{
	/** The moment the truck hits the ground. Yaw is where it looks. */
	void Land(ARoundGame& Round, const FVector& At, float Yaw, float CarSize);
	/** Loads the models once. With the car, not with the first flop, so that one doesn't stutter. */
	void Ask(ARoundGame& Round);
	bool HasModel() const { return Pools[0].Mesh != nullptr; }
	void Advance(float Dt) { if (T >= 0.f) T += Dt; }
	/** Every frame, also while paused. */
	void Draw(ARoundGame& Round);
	/** True in its first moments, so the meteor landing leaves its footprint out: it would lie in the same spot. */
	bool IsFresh() const { return T >= 0.f && T < 1.f; }

	// ---- for the F1 menu
	static inline bool bOn = true, bJudges = true;
	/** Seconds until the judges go down again, and its size beside the model's own. */
	static inline float Stays = 4.f, Size = 1.f;
	/** 0 is the map's own ground. The others are the rows of the art's table. */
	static inline int32 Ground = 0;
	/** "Belly flop here": the next frame puts one under the car. */
	static inline bool bNow = false;

private:
	FInstancePool Pools[2];
	FTransform Lies;
	FLinearColor Top, Soil;
	int32 LandedIn = -1;
	float T = -1.f;
	double Next = 2.;
	bool bAsked = false, bShown = false;
};
