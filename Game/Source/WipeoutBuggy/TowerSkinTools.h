#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "TowerSkinTools.generated.h"

class UStaticMesh;

/** For Tools/build_tower_skins.py: joins the parts of a tower into the one mesh that FTowerSkin draws. Does nothing outside the editor. */
UCLASS()
class UTowerSkinTools : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * What to join comes as JSON:
	 *   parts   [{ mesh, index }]: the parts, and the number each has in the tower
	 *   paints  { material name: { slot, rough, metal, glow, tint, alpha, orm, flat } }: what was a material each becomes numbers in the points
	 *   slots   [{ name, material, shadow }]: the few materials that are left
	 *   steps   [{ keep, small, lift, simple, least }], one per version: how many of the triangles stay where a part has no lighter version of its own, how many cm a piece needs to stay at all,
	 *           how far flat labels come out, pieces with how many triangles stay as they are, and how many triangles a part keeps at least
	 *   reach   a box around everything the tower does, as [x, y, z, x, y, z]
	 * Answers with the number of triangles per version, or nothing if it failed.
	 */
	UFUNCTION(BlueprintCallable, Category = "Art")
	static TArray<int32> Join(UStaticMesh* Into, const FString& Json);

	/**
	 * For Tools/build_merged_one.py: a merged tower's piece with one paint, and thinned out for far away. As JSON:
	 *   mesh    the piece as it was imported
	 *   paints  { material name: { slot, paint } }: paint is the line in the material's table, or -1 for glass, which keeps its own material
	 *   slots   [{ name, material }]
	 *   keep    how many of the triangles stay
	 *   small   pieces smaller than this many cm are left out
	 *   simple  pieces with at most this many triangles stay as they are, and flat labels with three times as many
	 *   lift    how far flat labels come out when what's behind them is thinned, in cm
	 * Answers with the number of triangles, or 0 if it failed.
	 */
	UFUNCTION(BlueprintCallable, Category = "Art")
	static int32 JoinMerged(UStaticMesh* Into, const FString& Json);
};
