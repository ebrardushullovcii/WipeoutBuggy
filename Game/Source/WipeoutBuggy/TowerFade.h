#pragma once

#include "CoreMinimal.h"

class UMaterialInstanceDynamic;
class UMaterialInterface;

/**
 * Towers that stand between the camera and the car turn see-through with the same pattern of dots as trees, houses and race scenery.
 *
 * A pattern costs the graphics card more than solid paint, so towers keep their solid paints. Only one that is in the way changes over to twins of its groups that wear the paints from
 * /Game/Art/TowerFade, and goes back when the camera is past. Tools/build_tower_fade.py makes those paints. Merged towers have had the pattern in their own paint all along.
 * InTheWay.h decides who is in the way. FTowerArt and FTowerSkin hold the twins.
 */
struct FTowerFade
{
	/** Are the paints imported? Without them a tower in the way gets small, as before. */
	static bool IsHere();
	/** The same paint with the pattern: all pictures, colours and numbers of this one. None when there is no such kind. */
	static UMaterialInstanceDynamic* Thin(UMaterialInterface* Paint);
	/** The paints, to load them before the round. */
	static TArray<FString> Paints();
};
