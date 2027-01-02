#pragma once

#include "EndlessLand.h"

/** Something that stands on the endless land, a line of data/trip_scenery.csv. Lengths in metres. */
struct FLandModel
{
	enum class EKind : uint8
	{
		/** One in the middle of every patch, seen from far away and worth a drive. */
		Sight,
		/** A house or a rock. It stops the car. */
		Big,
		/** Falls over when the car hits it. */
		Small,
		/** Small ones in close rows. */
		Field,
		/** Grass and flowers in little groups. They only bend. */
		Tuft,
		/** As tall as a skyscraper, one or two in every view: you always know where you are and how far you have come. */
		Giant,
		/** Flowers in thick beds along the roads, all kinds of a land mixed in one. PerTile of its first line is how many beds. */
		Bed
	};
	enum class EWhere : uint8 { Any, Dry, Shore, Level, Lane, Field, Verge, Belt, Grass, Road, Plaza, Lawn };
	FName Name, Prize;
	FString DisplayName;
	int32 Zone = 0;
	EKind Kind = EKind::Small;
	EWhere Where = EWhere::Any;
	/** Its pieces under /Game/Art, and how much higher each one sits than the first. */
	TArray<FString> Pieces;
	TArray<float> Lift;
	float Scale = 1.f, Sink = 0.f;
	/** An upright pillar in its middle that stops the car, or 0 for none. */
	float Solid = 0.f, SolidHigh = 0.f;
	/** Two more pillars this far to both sides, along its own X or Y, for a gate the car drives through. */
	float PostX = 0.f, PostY = 0.f;
	float PerTile = 0.f;
	/** From this share of its height on it is wide, and below it only a thin trunk. 0 for a fir, whose branches begin at the ground. */
	float Crown = 0.f;
	/** Kind Row in the table: small ones in a row along a road, like a fence. Metres from one to the next, and degrees from the way the road goes. PerTile is how many rows. */
	float RowStep = 0.f, RowTurn = 0.f;
};

/** Several things that belong together, like a surf camp: lines of data/trip_places.csv with the same name. Places come in metres from its middle, X along the road where it stands at one. */
struct FLandPlace
{
	struct FPart { int32 Model = 0; FVector2D At = FVector2D::ZeroVector; float Yaw = 0.f; };
	FName Name;
	int32 Zone = 0;
	FLandModel::EWhere Where = FLandModel::EWhere::Level;
	/** How likely it is among its land's places. */
	float Share = 1.f;
	/** How far its middle is from the middle of the road, if it stands at one. */
	float Beside = 0.f;
	TArray<FPart> Parts;
};

/** One of them in its place, in cm. Turned about the upright axis only. */
struct FLandThing
{
	int32 Model = 0;
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, Scale = 1.f;
};

/** Says what stands where. Like the land it follows from the seed, never changes and may be asked from any thread. */
class FLandScenery
{
public:
	/** Tiles are this wide, in cm. */
	static constexpr double Tile = 9600.;
	explicit FLandScenery(TSharedPtr<const FEndlessLand> InLand);
	const TArray<FLandModel>& Models() const { return All; }
	const TArray<FLandPlace>& Places() const { return Sets; }
	/** The place on a tile, if it has one: which, where its middle is and how it's turned. */
	bool PlaceOn(FIntPoint K, float More, int32& Set, FVector2D& Middle, float& Yaw) const;
	/** The same without looking whether a giant stands there. */
	bool PickPlace(FIntPoint K, float More, int32& Set, FVector2D& Middle, float& Yaw) const;
	/** So many tiles of a hundred have a place on them. */
	static inline float PlaceShare = 55.f;
	/** Everything on one tile but the sights. More is the player's wish for more or less of it. */
	void OnTile(FIntPoint K, float More, TArray<FLandThing>& Out) const;
	/** The sight of a patch, or false where a zone has none. */
	bool Sight(FIntPoint Patch, FLandThing& Out) const;
	/** The giant of a square of GiantStep metres. They stand where four patches meet, beside the roads. */
	bool Giant(FIntPoint Cell, FLandThing& Out) const;
	static constexpr double GiantStep = FEndlessLand::ZoneSize * 2.;
	/** What stands around a sight and belongs to it, lines of data/trip_sights.csv with the same sight. Nullptr for none. */
	const FLandPlace* Around(FIntPoint Patch) const;
	/** How far away its reward starts, in cm. */
	float YardOf(const FLandModel& M) const { return (FMath::Max(M.Solid, 10.f) + 17.f) * 100.f; }

private:
	bool Suits(FLandModel::EWhere Where, const FVector2D& At, const FLandMix& Mix, float Height) const;
	TSharedPtr<const FEndlessLand> Land;
	TArray<FLandModel> All;
	TArray<FLandPlace> Sets, SightSets;
	/** The models of each zone, by kind. */
	TArray<TArray<int32>> Of[7], RowsOf;
};
