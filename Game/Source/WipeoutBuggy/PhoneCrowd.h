#pragma once
#if WITH_EDITOR
#include "CoreMinimal.h"

struct FMeshDescription;

/**
 * Makes the farthest models of the crowd much lighter, for phones: on their screen such a surfer is 15 to 45 dots tall. Used by PhoneMeshes.cpp while cooking for iOS, only in memory.
 * Unreal's own way mixes the numbers of neighbouring points. Here every point says which bones move it, and a number between two bones is a third bone, so this one only ever leaves points out.
 */
struct FPhoneCrowd
{
	/** For kinds that have no farthest model, and for bosses that only have their full one: near, and from about 25 m. */
	static constexpr int32 Far = 110, Boss = 15000, FarBoss = 5000;
	static bool On();
	/** How many triangles this model should have, by its name. 0: leave it. -PhoneCrowd=80 tries another number for the surfers. */
	static int32 Wanted(const FString& Name, int32 Has);
	/** Returns how many triangles are left. */
	static int32 Lighten(FMeshDescription& Mesh, int32 Triangles);
};
#endif
