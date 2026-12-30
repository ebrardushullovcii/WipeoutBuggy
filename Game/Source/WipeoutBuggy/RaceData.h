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
	/** The same on the longer version of the course with faster cars. 0 takes RivalPace. */
	float RivalPaceLong = 0.f;
	/** How much of the shared UpgradeEdge counts on this course, and on its longer version: 1 is all of it. Courses differ a lot in how much a better car brings. */
	float UpgradeHelp = 1.f, UpgradeHelpLong = 1.f;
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
	/** A course's own two numbers, or what the F1 menu says instead: how fast its rivals are, on the longer version or not, and how much of the waiting it wants. */
	static FName PaceKey(FName Course, bool bLong) { return FName(*(TEXT("Pace") + Course.ToString() + (bLong ? TEXT("Long") : TEXT("")))); }
	static FName WaitKey(FName Course) { return FName(*(TEXT("Wait") + Course.ToString())); }
	float PlainPace(FName Course, bool bLong) const { if (const float* Set = Rules.Find(PaceKey(Course, bLong))) return *Set; const FRaceTrackRow& T = Track(Course); return bLong && T.RivalPaceLong > 0.f ? T.RivalPaceLong : T.RivalPace; }
	float PaceOf(FName Course, bool bLong) const { const float* Mine = Tried.Find(PaceKey(Course, bLong)); return Mine ? *Mine : PlainPace(Course, bLong); }
	static FName HelpKey(FName Course, bool bLong) { return FName(*(TEXT("Help") + Course.ToString() + (bLong ? TEXT("Long") : TEXT("")))); }
	float PlainHelp(FName Course, bool bLong) const { if (const float* Set = Rules.Find(HelpKey(Course, bLong))) return *Set; const FRaceTrackRow& T = Track(Course); return bLong ? T.UpgradeHelpLong : T.UpgradeHelp; }
	float HelpOf(FName Course, bool bLong) const { const float* Mine = Tried.Find(HelpKey(Course, bLong)); return Mine ? *Mine : PlainHelp(Course, bLong); }
	float PlainWait(FName Course) const { const float* Set = Rules.Find(WaitKey(Course)); return Set ? *Set : Track(Course).RivalWait; }
	float WaitOf(FName Course) const { const float* Mine = Tried.Find(WaitKey(Course)); return Mine ? *Mine : PlainWait(Course); }
	/** What the player's car makes of its speed on a track, next to the buggy: the rivals go so much faster or slower against it. RacePace in cars.csv, 1 for a car without one. */
	/** More of what a car does only in races: its grip altogether, and how much more it has right after a landing. RaceGrip and RaceLandingGrip in cars.csv. */
	static FName GripKey(FName Car) { return FName(*(TEXT("Grip") + Car.ToString())); }
	static FName LandingKey(FName Car) { return FName(*(TEXT("Landing") + Car.ToString())); }
	/** How readily it steers in a race, next to a round: how fast the wheels and then the nose follow, and how far they turn at speed. RaceSteering in cars.csv. */
	static FName SteeringKey(FName Car) { return FName(*(TEXT("Steering") + Car.ToString())); }
	float SteeringOf(FName Car) const { const float* Mine = Tried.Find(SteeringKey(Car)); return Mine ? *Mine : PlainOf(SteeringKey(Car), Car, "RaceSteering", 1.f); }
	float PlainOf(FName Key, FName Car, FName Column, float Or) const;
	float GripOf(FName Car) const { const float* Mine = Tried.Find(GripKey(Car)); return Mine ? *Mine : PlainOf(GripKey(Car), Car, "RaceGrip", 1.f); }
	float LandingOf(FName Car) const { const float* Mine = Tried.Find(LandingKey(Car)); return Mine ? *Mine : PlainOf(LandingKey(Car), Car, "RaceLandingGrip", 0.f); }
	static FName CarKey(FName Car) { return FName(*(TEXT("Car") + Car.ToString())); }
	float PlainCar(FName Car) const;
	float CarOf(FName Car) const { const float* Mine = Tried.Find(CarKey(Car)); return Mine ? *Mine : PlainCar(Car); }
	/** Puts a car's grip and steering for races into its driving numbers. */
	void Steady(class UBuggyTuning& T, FName Car) const;
	static FRaceData& Get();
	void Load();

private:
	TMap<FName, float> Rules, Tried;
};
