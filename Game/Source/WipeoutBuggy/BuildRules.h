#pragma once

#include "CoreMinimal.h"

class ARoundGame;

/** A place for a tower: where it really goes, and why not if it can't. */
struct FBuildSpot
{
	bool bOk = false;
	/** The top of the base. It may be a little beside where somebody pointed, because towers that could merge snap to the right distance. */
	FVector Where = FVector::ZeroVector;
	float Yaw = 0.f;
	/** How high the base under it is, in cm, so it stands level on a slope. */
	float Base = 0.f;
	/** Short, and ready for the screen. */
	FString Why;
	/** The tower it could merge with, once both are finished. */
	int32 Partner = INDEX_NONE;
	/** The special square it goes on, when somebody points at one or close beside it. */
	int32 Square = INDEX_NONE;
};

/** Where towers may stand, away from the marked squares. The squares themselves are always fine. */
class FBuildRules
{
public:
	/** Cheap enough for every frame. */
	/** Leaving is a tower that only moves: neither it nor the car that carries it is in its own way. */
	static FBuildSpot Check(const ARoundGame& Round, const FVector2f& At, FName Type, const class ATowerActor* Leaving = nullptr);
	/** Whether two finished towers of these kinds can become one. */
	static bool CanMerge(FName A, FName B);
	/** How many towers there may be in a round on this map. */
	static int32 Most(const ARoundGame& Round);
	/** How many there are. A merged tower is still the two it was made of. */
	static int32 Count(const ARoundGame& Round);
	/** How far apart these two have to stand, in metres. Kicker's ramp is longer than a square, and so is Sublet's camper van. */
	static float Between(FName A, FName B) { return A == "RampTower" || B == "RampTower" || (A == "HermitCrab" && B == "HermitCrab") ? FMath::Max(FromTowers, 16.f) : FromTowers; }
	/** Without a walking grid nobody knows the ground, so only the squares are left. */
	static bool Knows(const ARoundGame& Round);

	/** From the F1 menu, in metres. */
	static inline bool bAnywhere = true, bSnap = true;
	static inline float FromTowers = 14.f, FromRoads = 12.f, FromTank = 26.f, FromShips = 25.f, Uneven = 5.f, SnapTo = 18.f;
	/** This close to the middle of a free special square, a tower goes onto it, in metres. */
	static constexpr float OntoSquare = 8.f;
	/** The two that cars drive through can't stand on anything higher, or nobody gets in from below. */
	static constexpr float UnevenForGates = 2.5f;
	static inline int32 MostTowers = 45;

private:
	static FBuildSpot Look(const ARoundGame& Round, const FVector2f& Pointed, FName Type, const class ATowerActor* Leaving);
};
