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

/** Where a held bag sits at release and which frame of its _Fly clip matches that pose. */
struct FBagFlight
{
	FVector Root = FVector::ZeroVector;
	int32 FlyFrame = 0;
};

/** Attachment track for Big Phony's handbag during his bag-throwing clips, from art/road-items/phony-bag-moves.json. */
struct FBagMove
{
	FName On;
	float Starts = 0.f, LetGo = -1.f;
	TMap<FName, FMoveTrack> Tracks;
	TMap<FName, FBagFlight> Flight;
	bool IsSet() const { return !On.IsNone() && Tracks.Num() > 0; }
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
	/** Bag grip and release info, for Big Phony's bag clips. */
	FBagMove Bag;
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
