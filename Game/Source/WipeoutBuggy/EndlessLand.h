#pragma once

#include "CoreMinimal.h"

/** What is painted on a zone's ground, apart from its hills. */
enum class ELandPattern : uint8
{
	Plain,
	/** Layers of rock on every slope. */
	Strata,
	/** A ship's deck: planks, a red running track and swimming pools. */
	Planks,
	/** Moving belts one way, runways the other. */
	Airfield,
	/** Square fields with lanes between them, and crop circles. */
	Fields,
	/** Groomed snow. */
	Pistes,
	/** An amusement park at night: plazas with straight paths between them, and roads that are roller coasters. See EndlessLandNew.cpp. */
	Park,
	/** A city: streets every 96 m both ways, and a level block between them. Every block is a terrace, so the streets go up and down. */
	City,
	/** A bed: big soft hills under a patchwork quilt, with the legs of whoever sleeps in it. */
	Nap
};

/** One kind of land on the endless trip, a line of data/trip_zones.csv. Lengths in metres. */
struct FLandZone
{
	FName Name;
	FString DisplayName;
	/** How high it lies, how high its hills are and how far apart. */
	float Base = 0.f, Hills = 6.f, HillSize = 90.f;
	/** Long waves that all look the same way, steep on one side. */
	float Dunes = 0.f, DuneSize = 40.f;
	/** Round holes with a rim: how deep, and one in every square of this size. */
	float Craters = 0.f, CraterSize = 80.f;
	/** Flat tops with sloped sides, in two storeys: how high one is, and how far apart. */
	float Mesas = 0.f, MesaSize = 90.f;
	/** Long smooth channels, one in every strip of this width: how deep. */
	float Channels = 0.f, ChannelSize = 96.f;
	/** Round launch humps, at most one in every square of this size: how high. */
	float Kickers = 0.f, KickerSize = 90.f;
	/** Nothing lies lower than this above Base, and what would is a level pool. -100 is no pool. */
	float Pool = -100.f;
	ELandPattern Pattern = ELandPattern::Plain;
	/** Paint in the hollows, on the hills and where it's steep. In linear light. */
	FLinearColor Low = FLinearColor::White, High = FLinearColor::White, Steep = FLinearColor::Gray, Water = FLinearColor::Blue;
	/** What grows on the hills, from so many metres above Base on. -100 is nothing. */
	FLinearColor Top = FLinearColor::Green;
	float TopFrom = -100.f;
	/** Patches of another colour, and small rare ones. The shares are how strong they are. */
	FLinearColor Spot = FLinearColor::White, Rare = FLinearColor::White;
	float SpotShare = 0.f, RareShare = 0.f;
	/** The physical surface under the wheels: 1 dirt, 2 grass, 3 sand, 4 mud, 5 wood. */
	int32 Surface = 1;
	/** See FMapForces. 1 changes nothing. */
	float AirGravity = 1.f, Grip = 1.f, PoolGrip = 1.f;
	/** The lands that may lie here and there in this one, when it is the one a leg of the trip leads through. */
	TArray<FName> Fits;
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
	/** The patch of land it belongs to, and how far its middle is, in metres. That's where its sight stands. */
	FIntPoint Patch = FIntPoint(0, 0);
	float ToMiddle = 0.f;
	float ShareOf(int32 Index) const
	{
		for (int32 i = 0; i < Num; ++i) if (Zone[i] == Index) return Share[i];
		return 0.f;
	}
};

/** One point of the ground for the material. The first number of each pair changes evenly over the ground, so lines worked out from it are sharp between the points too. */
struct FLandLook
{
	/** Wet ground at a shore, or in the desert sand (1) and rock (0). */
	float Own = 0.f;
	/** Metres to the middle of the nearest piste, and how far inside the corn it is. */
	FVector2D Piste = FVector2D(90., -10.);
	FVector2D DesertMoon = FVector2D::ZeroVector, SnowDeck = FVector2D::ZeroVector;
	/** Metres inside a swimming pool, and how much of this is the airport. */
	FVector2D PoolAirport = FVector2D(-20., 0.);
};

/**
 * The land of the endless trip. It isn't stored anywhere: every place follows from the seed, so the same seed is the same land and it has no edge.
 * Most of it is one main land, and what fits that lies in between. Another main land is another FEndlessLand, see FTripGround::Change.
 * It never changes after it was made, so any thread may ask at any time. Places come in the game's axes and in cm, like everywhere else.
 */
class FEndlessLand
{
public:
	/** At least one zone is needed. */
	FEndlessLand(int32 InSeed, TArray<FLandZone> InZones, int32 InMain = 0);
	int32 MainLand() const { return Main; }
	/** Where a car starts: on level ground, in the middle of the road if this land has any, looking along it. */
	FTransform Start() const;
	/** How many of 100 patches are another land than the main one. */
	static constexpr float Others = 30.f;
	static TArray<FLandZone> ReadZones(bool bPair);

	/** How high the ground is, in cm. */
	float Height(const FVector2D& At) const;
	float Height(const FVector2f& At) const { return Height(FVector2D(At)); }
	FVector Normal(const FVector2D& At) const;
	FLandMix MixAt(const FVector2D& At) const;
	const FLandZone& ZoneAt(const FVector2D& At) const { return Zones[MixAt(At).Main]; }
	/** What the ground looks like where it has this height and points this way. */
	FLinearColor Paint(const FVector2D& At, float HeightCm, const FVector& Up) const { return Paint(MixAt(At), At, HeightCm, Up, true); }
	/** The same for Unreal, whose material draws every line, plank and layer sharp by itself. Without them the paint is only the ground below. */
	FLinearColor Paint(const FLandMix& Mix, const FVector2D& At, float HeightCm, const FVector& Up, bool bPatterns) const;
	/** What Tools/shaders/trip_ground.hlsl has to know about a place besides its paint. */
	FLandLook LookAt(const FLandMix& Mix, const FVector2D& At, float HeightCm, const FVector& Up) const;

	/** The launch humps whose middle lies in a square, and the zone each belongs to. Whoever draws the land gives them a pattern: the ground's own colours are too coarse for one. */
	void HumpsIn(const FVector2D& From, double Wide, TArray<TPair<FVector2D, int32>>& Out) const;
	/** From the middle of a hump to its edge, in metres. */
	static constexpr float HumpRadius = 13.5f;
	/** The same, where the mix and the height are known already. From 0 to 1: how much this is a pool. */
	float PoolShare(const FVector2D& At, const FLandMix& Mix, float HeightCm) const;
	/** How high the water stands here, in cm. Where there is none it lies a little below the ground, so a surface through these heights ends at the shore. */
	float WaterAt(const FVector2D& At, const FLandMix& Mix, float HeightCm) const;
	/** Which way the ground under your feet moves here, in cm/s: the airport's belts. */
	FVector2f Belt(const FVector2D& At, const FLandMix& Mix) const;
	/** The same for a whole crowd: only somebody on a belt's strip costs more than a glance. */
	FVector2f Belt(const FVector2D& At) const;
	/** From 0 to 1: how much this is a runway. */
	float Runway(const FVector2D& At, const FLandMix& Mix) const;
	/** Whether corn stands here. */
	bool InField(const FVector2D& At) const { return FieldEdge(At) > 0.; }
	/** How far inside the corn a place is, in metres. The lanes between the squares are left out if you ask for the inside only. */
	double FieldEdge(const FVector2D& At, bool bLanes = true) const;
	/** Metres to the middle of the nearest groomed run. */
	float RedGround(double X, double Y) const;
	double PisteAt(double X, double Y) const;
	/** The same runs are dirt roads in the other lands that have room for one. So a road goes on from land to land. */
	static bool HasRoad(const FLandZone& Z) { return Z.Pattern == ELandPattern::Plain || Z.Pattern == ELandPattern::Strata || Z.Pattern == ELandPattern::Pistes || Z.Pattern >= ELandPattern::Park; }
	/** How far beside the middle of its road the things along it stand, in metres. The roads of the newer lands are wider. */
	static double Kerb(const FLandZone& Z) { return Z.Pattern == ELandPattern::Park ? 10.6 : Z.Pattern == ELandPattern::City ? 10.4 : 6.8; }
	/** Metres to the middle of the nearest road, with a sign for its two sides. 90 where there is none. */
	double RoadAt(const FVector2D& At) const { return HasRoad(ZoneAt(At)) ? PisteAt(At.X / 100., At.Y / 100.) : 90.; }
	/** Moves a place so that it lies this many metres beside the middle of the nearest road, and says which way the road goes there. False if none is near. */
	bool ToRoad(FVector2D& At, double Beside, float& Yaw) const;
	static constexpr float RoadWide = 9.f;
	/** How far inside a swimming pool of the ship's deck a place is. Below 0 it's outside. This one is in metres. */
	double DeckPool(double X, double Y) const;
	/** How far the nearest plaza of the park is, and where its middle is. In metres. */
	static double Plaza(double X, double Y, FVector2D& Middle);
	/** Is this on a path or a plaza of the amusement park, or in the city anywhere but on a lawn? In metres. */
	bool OnPath(double X, double Y) const;
	/** The whole land is a city. Its blocks are the tiles of the land, so a block and what stands on it is always one piece. */
	bool IsCity() const { return Zones[Main].Pattern == ELandPattern::City; }
	static constexpr double Block = 96.;
	/** What a block is: 0 paved, 1 a lawn, 2 a car park. */
	int32 BlockKind(int32 X, int32 Y) const;
	/** How far inside one of the city's speed bumps a place is, in metres, on the streets that run along Y or across. -10 where there is none. */
	double SpeedBump(double X, double Y, bool bAcross) const;
	/** The middle of the block around a place in metres, or the place itself in every other land. */
	double Snap(double At) const { return IsCity() ? (FMath::FloorToDouble(At / Block) + .5) * Block : At; }
	/** Where the middle of a patch is, in cm. The start's own patch has its sight beside the start instead. */
	FVector2D Middle(FIntPoint Patch) const;
	int32 ZoneOf(FIntPoint Patch) const { return KindOf(Patch.X, Patch.Y); }
	/** From 0 up to 1, the same every time. For whoever puts things on the land. */
	float Chance(int32 X, int32 Y, uint32 Salt) const { return Roll(X, Y, 90000u + Salt); }

	const TArray<FLandZone>& AllZones() const { return Zones; }
	int32 GetSeed() const { return Seed; }

	/** One zone is about this wide, and over so many metres one turns into the next. */
	static constexpr double ZoneSize = 460., Border = 70.;
	/** Belts run along X in the middle of every strip this wide, and every third strip along Y is a runway. In metres. */
	static constexpr double BeltStrip = 96., BeltWide = 18., RunwayStrip = 288., RunwayWide = 33.;
	/** The ground around a sight is level this far from the middle of the patch, and the hills are whole from the second distance on. */
	static constexpr float YardFlat = 34.f, YardFull = 84.f;

private:
	uint32 Hash(int32 X, int32 Y, uint32 Salt) const;
	/** From 0 up to 1. */
	float Roll(int32 X, int32 Y, uint32 Salt) const { return float(Hash(X, Y, Salt) >> 8) / 16777216.f; }
	/** Smooth, from -1 to 1. One hill is about 1 wide. */
	float Noise(double X, double Y, uint32 Salt) const;
	FVector2D Warp(double MX, double MY) const;
	/** The round hump of a square: its middle in metres, or false if it has none. */
	bool Kicker(const FLandZone& Z, int32 Index, double X, double Y, FVector2D& Middle) const;
	int32 KindOf(int32 CellX, int32 CellY) const;
	/** One zone's own height in metres. */
	float ZoneHeight(const FLandZone& Z, int32 Index, double X, double Y) const;
	/** What the lands in EndlessLandNew.cpp add to their height, their lines and their paint. */
	float NewHeight(const FLandZone& Z, int32 Index, double X, double Y, float H) const;
	void NewLook(const FLandZone& Z, double X, double Y, FLandLook& L) const;
	bool NewPaint(const FLandZone& Z, double X, double Y, FLinearColor& C) const;

	int32 Seed = 1, Main = 0;
	TArray<FLandZone> Zones;
	/** What lies between the main land's patches. */
	TArray<int32> Guests;
};
