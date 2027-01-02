#pragma once

#include "TripScenery.h"

class AActor;

/** Something that topples right now. Slot is its place in what FLandScenery::OnTile said. */
struct FLandFall
{
	FIntPoint Tile = FIntPoint(0, 0);
	int32 Slot = 0;
	/** How far it has turned over and about which level axis. */
	FQuat Turn = FQuat::Identity;
	FVector2D Away = FVector2D::ZeroVector;
	float Time = 0.f;
	/** Below 1 once it fell between the camera and the car: then it goes. */
	float Size = 1.f;
};

/** Something that reacts to the car, see TripToys.h: on a tile, a sight (Of = 1) or a giant (Of = 2). */
struct FLandToy
{
	FIntPoint Tile = FIntPoint(0, 0);
	int32 Slot = 0, Model = 0, Of = 0;
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, Scale = 1.f;
	bool operator==(const FLandToy& O) const { return Tile == O.Tile && Slot == O.Slot && Of == O.Of && Model == O.Model; }
};

/** The worker only knows the formula. Components, collision and scenery stay on the game thread. */
class FTripGround
{
public:
	static TSharedPtr<FTripGround> Make(AActor& Owner, TSharedPtr<const FEndlessLand> Land);
	/** One tile by itself, 33 by 33 points 3 m apart, for whoever draws the land without Unreal. */
	static void MakeTile(const FEndlessLand& Land, const FLandScenery& Scenery, FIntPoint K, TArray<FVector>& Points, TArray<FColor>& Paint, TArray<FLandThing>& Things);
	/** The skins of the launch humps on one tile, three corners for each triangle, in the world: beach balls, cheeses, targets. They lie on the ground and nothing touches them. */
	static void MakeHumps(const FEndlessLand& Land, FIntPoint K, TArray<FVector>& Points, TArray<FColor>& Paint);
	/** The water on one tile, the same way. Alpha says how deep it is there: 84 is the shore, and every 70 more is a metre. */
	static void MakeWater(const FEndlessLand& Land, FIntPoint K, TArray<FVector>& Points, TArray<FColor>& Paint);
	virtual ~FTripGround() = default;
	virtual void Follow(const FVector& Car) = 0;
	virtual void PrepareLanding(const FVector& Car) = 0;
	/** Swaps the whole land for another one: ground, water, scenery, sights and light. The tiles around its start are there right away, the rest comes within a second or two, see IsWhole.
	 * It takes a moment, so do it behind a picture. The car isn't moved: that is FEndlessLand::Start. */
	virtual void Change(TSharedPtr<const FEndlessLand> To) = 0;
	/** Everything that can be seen from the car is there. */
	virtual bool IsWhole() const = 0;
	virtual float Floor(const FVector2f& At) const = 0;
	virtual int32 Built() const = 0;
	virtual const FLandScenery& Scenery() const = 0;
	/** Moves a place out of the houses, rocks and sights near the car. True if it was in one. */
	virtual bool PushOut(FVector& At, float Body) const = 0;
	virtual const TArray<FLandFall>& Falling() const = 0;
	/** How many trees and signs the car has knocked over since the last time somebody asked. Corn doesn't count. */
	virtual int32 TakeKnocked() = 0;
	/** The nearest sight to a place. */
	virtual bool NearestSight(const FVector& At, FIntPoint& Patch, FLandThing& Thing, const TSet<FIntPoint>* Not = nullptr) const = 0;
	/** Everything that can be seen from here. */
	virtual void AllSights(TArray<TPair<FIntPoint, FLandThing>>& Out) const = 0;
	/** Nothing stands in these circles, whose Z is their radius in cm, until the next call or the next land. */
	virtual void MakeRoom(const TArray<FVector>& Circles) = 0;
	/** The models that move by themselves (1) or react to the car (2). Those don't topple when it touches them. One number for each of FLandScenery::Models. */
	virtual void SetToys(const TArray<uint8>& Models) = 0;
	/** All of those around a place. */
	virtual void ToysNear(const FVector& At, float Radius, TArray<FLandToy>& Out) const = 0;
	/** Moves one piece of a toy, or all of them with -1, away from where it stands: in its own metres and axes, about the piece's own origin. */
	virtual void Pose(const FLandToy& Toy, int32 Part, const FTransform& Move) = 0;
	/** Puts the scenery down again, after F1 changed how much of it there is. */
	virtual void Replant() = 0;
};
