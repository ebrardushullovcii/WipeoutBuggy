#pragma once

#include "CoreMinimal.h"

/** One moving part during a move: a key per frame, or a single one if that doesn't change. In its parent's space, like the art. */
struct FMoveTrack
{
	TArray<FVector> Loc, Size;
	TArray<FQuat> Rot;
	/** Blends this moment into a pose. */
	void Into(FTransform& Pose, float Frame, float Weight) const;
};

struct FTowerMove
{
	float Seconds = 1.f;
	/** Hold: stays in the last pose until something else plays it back. */
	bool bLoop = false, bHold = false;
	TMap<FName, float> Events;
	TMap<FName, FMoveTrack> Parts;
	/** Parts that appear or disappear on the way: from when on, and 1 shown, -1 hidden, 0 as the tier says. */
	TMap<FName, TArray<TPair<float, int8>>> Show;
	/** Degrees it leans over, for towers that topple. */
	TArray<float> Tilt;
};

/** All moves of one tower, from Content/Data/tower_moves.json. The import writes that file from the art's own moves.json. */
struct FTowerMoves
{
	float Fps = 30.f, Ball = 0.f;
	TArray<FVector2f> Support;
	TMap<FName, FTowerMove> Moves;
	const FTowerMove* Find(FName Name) const { return Moves.Find(Name); }
	/** None for towers without moves. */
	static const FTowerMoves* Of(FName Tower);
};
