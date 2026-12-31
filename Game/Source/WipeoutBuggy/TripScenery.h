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
		Tuft
	};
	enum class EWhere : uint8 { Any, Dry, Shore, Level, Lane, Field, Verge, Belt, Grass };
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
	float PerTile = 0.f;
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
	/** Everything on one tile but the sights. More is the player's wish for more or less of it. */
	void OnTile(FIntPoint K, float More, TArray<FLandThing>& Out) const;
	/** The sight of a patch, or false where a zone has none. */
	bool Sight(FIntPoint Patch, FLandThing& Out) const;
	/** How far away its reward starts, in cm. */
	float YardOf(const FLandModel& M) const { return (FMath::Max(M.Solid, 10.f) + 17.f) * 100.f; }

private:
	bool Suits(FLandModel::EWhere Where, const FVector2D& At, const FLandMix& Mix, float Height) const;
	TSharedPtr<const FEndlessLand> Land;
	TArray<FLandModel> All;
	/** The models of each zone, by kind. */
	TArray<TArray<int32>> Of[5];
};
