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
	 *   cuts    [near, 25 m, 65 m, 120 m]: how many of the triangles stay where a part has no lighter version of its own
	 *   reach   a box around everything the tower does, as [x, y, z, x, y, z]
	 * Answers with the number of triangles per version, or nothing if it failed.
	 */
	UFUNCTION(BlueprintCallable, Category = "Art")
	static TArray<int32> Join(UStaticMesh* Into, const FString& Json);
};
