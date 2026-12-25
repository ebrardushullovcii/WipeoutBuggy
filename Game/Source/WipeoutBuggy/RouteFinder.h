#pragma once

#include "CoreMinimal.h"

/**
 * Finds a way a car can really drive: over bridges, around cliffs and out of the gorge. For the drivers that play the test rounds.
 * The ground is measured once, as a grid of cells. Going from one to the next is allowed when it isn't too steep.
 */
class FRouteFinder
{
public:
	bool IsReady() const { return High.Num() > 0; }
	void Measure(const UWorld* World, const FVector& Min, const FVector& Max, float WaterLevel, float MaxWater);
	/** The way from here to there, as points on the ground. If nothing leads there, it ends as close as a car gets. Blocked: places to keep away from, such as towers. */
	TArray<FVector> Find(const FVector& From, const FVector2f& To, const TArray<FVector2f>& Blocked) const;
	/** Can a car go there in a straight line? */
	bool Straight(const FVector& From, const FVector& To) const;
	/** Whether something solid is above this place, like the tank above its garage. */
	bool Roofed(const FVector& From) const;
	/** Is it under a bridge? The cells only know the boards above, so the way starts at the closest place in the open that is about as high as the car. */
	bool Under(const FVector& From, FVector2f& Out) const;

private:
	static constexpr float Cell = 300.f;
	int32 At(const FVector2f& P) const { return FMath::Clamp(FMath::FloorToInt((P.Y - Low.Y) / Cell), 0, Tall - 1) * Wide + FMath::Clamp(FMath::FloorToInt((P.X - Low.X) / Cell), 0, Wide - 1); }
	FVector Middle(int32 I) const { return FVector(Low.X + (I % Wide + 0.5f) * Cell, Low.Y + (I / Wide + 0.5f) * Cell, High[I]); }
	/** What it costs to go from one cell to its neighbour, or less than zero if a car can't. */
	float Step(int32 A, int32 B, float Length) const;
	FVector2f Low = FVector2f::ZeroVector;
	int32 Wide = 0, Tall = 0;
	TArray<float> High, Risk;
};
