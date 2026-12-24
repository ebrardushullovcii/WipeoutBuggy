#pragma once

#include "CoreMinimal.h"

/** Something that moves by the clock: places at certain seconds. */
struct FFinaleTrack
{
	struct FKey { float At; FVector Is; };
	TArray<FKey> Keys;

	/** Straight from point to point. */
	FVector Line(float T) const;
	/** The same points, but round, for anything the camera follows. */
	FVector Curve(float T) const;
	float End() const { return Keys.Num() ? Keys.Last().At : 0.f; }

private:
	/** The point before this second, and how far it is to the next one, from 0 to 1. */
	int32 Before(float T, float& Share) const;
};

/** From this wave on, in metres. */
struct FFinaleStage { int32 Wave = 1, Road = 0; float Water = 20.f, WaveHeight = 14.f; };
/** A swim ring to ride through, or a surfer who wants to come along. Where it floats is in map metres. */
struct FFinaleThing { bool bLift = false; FName Piece, Surfer; float Second = 0.f, X = 0.f, Y = 0.f, Yaw = 0.f; };
struct FFinaleBack { FName Enemy; int32 Road = 1; float Second = 0.f, Share = .3f; };
struct FFinaleCar { float OnGoldBoard = 0.f, OverWater = .2f; bool bFirstSeat = true; };

/** Everything in data/finale*.csv: when things happen at the end of the dam, and where. Read again with every new round. */
class FFinalePlan
{
public:
	static FFinalePlan& Get();
	/** Keeps what the F1 menu changed. */
	void Load();
	bool IsReady() const { return Stages.Num() > 1 && Ride.Keys.Num() > 3 && Rules.Num() > 0; }

	/** A number of finale.csv. */
	float Rule(FName Name) const;
	/** The same as it is in the file, for the F1 menu's reset. */
	float Plain(FName Name) const { const float* V = Rules.Find(Name); return V ? *V : 0.f; }
	void Change(FName Name, float To) { Changed.Add(Name, To); }
	FFinaleCar Car(FName Name) const;
	/** From which wave on a tower square of the dam is dry, by its number on the map. */
	int32 OpensAt(int32 Site) const;

	TArray<FFinaleStage> Stages;
	/** The water in the lake, and the foot and height of the big wave, by the seconds of the ending. */
	FFinaleTrack Water, Foot, LoseFoot;
	/** The golden board, and the king's way into the pool. Map metres. */
	FFinaleTrack Ride, King;
	TArray<FFinaleThing> Things;
	TArray<FTransform> Seats;
	TArray<FFinaleBack> Bosses;

private:
	TMap<FName, float> Rules, Changed;
	TMap<FName, FFinaleCar> Cars;
	TMap<int32, int32> Sites;
};
