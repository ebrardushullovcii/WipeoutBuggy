#pragma once

#include "CoreMinimal.h"

enum class ERaceItem : uint8 { None, Balloon, Banana, Wave, Gull };

struct FRaceType
{
	FName Name;
	FString Title;
	/** Speeds and acceleration are shares of the player's car. */
	float Mass = 600, TopSpeed = 1, Accel = 1, BoostSpeed = 1, BoostSeconds = 3, BoostPerSecond = 0.05f, SideGrip = 29, Toughness = 50, RamPower = 1, RamDamage = 8;
};

struct FRaceRivalRow
{
	FName Name, Type;
	FString Title;
	int32 Number = 0, Grid = 1;
	float Pace = 1, Fight = 0.5f, Brave = 0.5f, Slips = 1, ItemWait = 2, Lane = 0, Tricks = 0.5f;
	/** How much it likes each way of going after the player: hitting from the side or behind, pushing to the edge, getting in the way, braking in front. */
	float Ram = 0.5f, Squeeze = 0.5f, Block = 0.5f, Brake = 0.2f;
};

struct FRaceItemRow
{
	FString Title;
	float Damage = 0, SpinSeconds = 0, Reach = 0, Speed = 0, Radius = 0, Seconds = 0, Front = 1, Middle = 1, Back = 1;
};

struct FRacePointRow
{
	FString Title, Call;
	/** How many stylish hits it counts as. Each pays what garage_points.csv says. */
	int32 Hits = 0;
};

/** A race course: its level is /Game/Maps/<Name>, everything about its road is in that level's ARaceTrack. */
struct FRaceTrackRow
{
	FName Name;
	FString Title, Won, Lost;
	/** The map that the first win unlocks. */
	FName OpensMap;
	/** Makes the rivals of this course faster or slower than the shared rules say. */
	float RivalPace = 1.f;
	/** How much the rivals far ahead wait for the player on this course: 1 is all that the shared rules say, 0.5 half of it, close to 0 not at all. */
	float RivalWait = 1.f;
	/** Spots to start from, for the F1 menu. */
	TArray<TPair<FString, float>> Places;
	/** Its level. With faster races it's the longer one, if there is one. */
	FString Level() const;
	FString LevelOf(bool bLong) const;
};

/** The numbers from data/race_*.csv. Read again at every start, so a change only needs a new race. */
struct FRaceData
{
	TMap<FName, FRaceType> Types;
	TArray<FRaceRivalRow> Rivals;
	FRaceItemRow Items[5];
	TMap<FName, FRacePointRow> Points;
	TArray<FRaceTrackRow> Tracks;
	const FRaceTrackRow& Track(FName Name) const;

	float Rule(FName Name) const;
	/** What the file says, whatever the F1 menu has changed since. */
	float PlainRule(FName Name) const;
	/** From the F1 menu. It stays when the files are read again. */
	void TryRule(FName Name, float Value) { Tried.Add(Name, Value); }
	static FRaceData& Get();
	void Load();

private:
	TMap<FName, float> Rules, Tried;
};
