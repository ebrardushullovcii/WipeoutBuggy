#pragma once

#include "CoreMinimal.h"
#include "SpeedTest.h"

class ABuggyPawn;
class ARoundGame;

/**
 * The hard moment late in a round, once on every map, as scenes of the speed test: late_coast, late_redwater, late_dam, late_ship, late_corn, late_airport, late_ski, late_moon.
 * -SpeedTest=late plays them all. docs/speed-check.md says how the speed check limits them.
 *
 * Every one of them is the map's last wave with what a strong player has by then, and with everything only that map does:
 *   about 600 surfers in the mix and with the health of that wave, about 200 of them packed around the car,
 *   35 finished towers of every kind on the squares closest to the fight,
 *   six merged weapons with six effects,
 *   the map's last boss beside the car, with its own moves,
 *   and the map's big event, started again whenever it ends: the ice cube and the leaning deck, the harvest, flight 9, WHY, the snowman's head, the storm tide, the drop.
 * The car drives up and down the first road through the crowd, and the picture is the player's own driving camera.
 * So the scene changes from moment to moment like a race does, and its limits are for its heavy places.
 *
 * FSpeedCount hands its scenes of the group "late" over to these.
 */
struct FSpeedLate
{
	/** How many surfers the scene keeps alive, and how many of them close to the car. */
	static constexpr int32 Surfers = 600, Packed = 200, Towers = 35;
	/** Within so many metres of the car a surfer counts as packed around it. */
	static constexpr float PackedWithin = 30.f;
	/** What the group is called, in -SpeedTest= and in the scenes' lines. */
	static const FName Group;

	/** One scene per row of data/maps.csv, in that order. */
	struct FScene { FString Name, Text; FName Map, Boss; };
	static TArray<FScene> Scenes();

	static void Build(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round);
	static void Place(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, ABuggyPawn& Car, FVector& Eye, FVector& Focus);
	/** Every frame: keeps the crowd full and packed, the boss alive and the big event on, and hands the picture to the driving camera. */
	static void TopUp(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, FRandomStream& Dice, int32& Spawned, float Clock);

	/** For the count's line of the scene: how many surfers were close to the car on average, and whether the big event ran. */
	static FString Notes();
};
