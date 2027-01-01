#pragma once
#if WITH_EDITOR
#include "CoreMinimal.h"

struct FMeshDescription;

/**
 * Makes lighter versions of models that move with bones on the graphics card, for phones. Used by PhoneMeshes.cpp while cooking for iOS, only in memory.
 * Unreal's own way mixes the numbers of neighbouring points. Here every point says which bones move it, and a number between two bones is a third bone, so this one only ever leaves points out.
 */
struct FPhoneCrowd
{
	/** Returns how many triangles are left. */
	static int32 Lighten(FMeshDescription& Mesh, int32 Triangles);
};
#endif
