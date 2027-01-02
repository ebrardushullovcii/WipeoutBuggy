#pragma once
#include "CoreMinimal.h"

class ABuggyPawn;
class FEndlessLand;
struct FLandMix;
struct FMapForces;

/** How each land of Road Trip drives, over what the maps bring along themselves: loose sand and powder beside the roads, firm roads that feed the boost, and a river that carries the car. Numbers in data/trip_roads.csv. */
namespace TripDrive
{
	/** Changes the forces on the car at a place of the land. */
	void Add(const FEndlessLand& Land, const FVector2D& At, const FLandMix& Mix, float Pool, ABuggyPawn& Car, float Dt, FMapForces& Forces);
	// ---- for the F1 menu
	/** How much of the lands' own grip the car feels, how fast rivers flow in m/s, and how much boost roads give. */
	inline float Ground = 1.f, River = 8.f, Roads = 1.f;
}
