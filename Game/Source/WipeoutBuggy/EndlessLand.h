#pragma once

#include "CoreMinimal.h"

/** One kind of land on the endless trip, a line of data/trip_zones.csv. Lengths in metres. */
struct FLandZone
{
	FName Name;
	FString DisplayName;
	FString Scenery;
	float Size = 3.f;
	/** How high it lies, how high its hills are and how far apart. */
	float Base = 0.f, Hills = 6.f, HillSize = 90.f;
	/** Long waves that all look the same way, steep on one side. */
	float Dunes = 0.f, DuneSize = 40.f;
	/** Round holes with a rim: how deep, and one in every square of this size. */
	float Craters = 0.f, CraterSize = 80.f;
	/** Paint in the hollows, on the hills and where it's steep. In linear light. */
	FLinearColor Low = FLinearColor::White, High = FLinearColor::White, Steep = FLinearColor::Gray;
	/** The physical surface under the wheels: 1 dirt, 2 grass, 3 sand, 4 mud, 5 wood. */
	int32 Surface = 1;
	/** See FMapForces. 1 changes nothing. */
	float AirGravity = 1.f, Grip = 1.f;
};

/** Which zones meet at a place, and how much of each. The shares add up to 1. */
struct FLandMix
{
	static constexpr int32 Most = 9;
	int32 Zone[Most];
	float Share[Most];
	int32 Num = 0;
	/** The one with the biggest share. */
	int32 Main = 0;
};

/**
 * The land of the endless trip. It isn't stored anywhere: every place follows from the seed, so the same seed is the same land and it has no edge.
 * It never changes after it was made, so any thread may ask at any time. Places come in the game's axes and in cm, like everywhere else.
 */
class FEndlessLand
{
public:
	/** The first zone is where every trip starts. At least one is needed. */
	FEndlessLand(int32 InSeed, TArray<FLandZone> InZones);
	static TArray<FLandZone> ReadZones(bool bPair);

	/** How high the ground is, in cm. */
	float Height(const FVector2D& At) const;
	float Height(const FVector2f& At) const { return Height(FVector2D(At)); }
	FVector Normal(const FVector2D& At) const;
	FLandMix MixAt(const FVector2D& At) const;
	const FLandZone& ZoneAt(const FVector2D& At) const { return Zones[MixAt(At).Main]; }
	/** What the ground looks like where it has this height and points this way. */
	FLinearColor Paint(const FVector2D& At, float HeightCm, const FVector& Up) const;

	const TArray<FLandZone>& AllZones() const { return Zones; }
	int32 GetSeed() const { return Seed; }

	/** One zone is about this wide, and over so many metres one turns into the next. */
	static constexpr double ZoneSize = 460., Border = 70.;

private:
	uint32 Hash(int32 X, int32 Y, uint32 Salt) const;
	/** From 0 up to 1. */
	float Roll(int32 X, int32 Y, uint32 Salt) const { return float(Hash(X, Y, Salt) >> 8) / 16777216.f; }
	/** Smooth, from -1 to 1. One hill is about 1 wide. */
	float Noise(double X, double Y, uint32 Salt) const;
	int32 KindOf(int32 CellX, int32 CellY) const;
	/** One zone's own height in metres. */
	float ZoneHeight(const FLandZone& Z, int32 Index, double X, double Y) const;

	int32 Seed = 1;
	TArray<FLandZone> Zones;
	/** Zones sorted into four groups. Neighbours always take from different ones, so no zone ever borders on itself. */
	TArray<int32> Groups[4];
};
