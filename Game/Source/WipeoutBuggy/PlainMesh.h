#pragma once

#include "CoreMinimal.h"
#include "StaticMeshResources.h"

class UStaticMesh;

/**
 * A model out of corners and triangles that are known already. Unreal's own way goes through FMeshDescription, which looks up every edge of every
 * triangle first. For an island's ground of 130,000 triangles that was most of the time it took to show the island. What comes out is the same.
 */
struct FPlainMesh
{
	TArray<FStaticMeshBuildVertex> Corners;
	/** Three corners per triangle, one list per material. An empty one is left out. */
	TArray<TArray<uint32>> Triangles;
	int32 UvSets = 1;
	bool bExactUvs = false, bColours = true;

	/** One or more levels of detail, the closest first. The materials' slots have to be there already, in the order of Triangles. */
	static bool Make(UStaticMesh& Made, TConstArrayView<const FPlainMesh*> Levels);
};
