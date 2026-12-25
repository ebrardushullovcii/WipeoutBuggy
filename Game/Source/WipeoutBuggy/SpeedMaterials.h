#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * What every material in a speed scene asks of the graphics card: how big its shaders are, how many pictures it reads, whether it cuts holes,
 * moves points or is see-through, how many triangles are drawn with it, and how much of the screen it really covers.
 * Starts with -SpeedMaterials next to -SpeedTest=..., and writes into Saved/SpeedTests:
 *   <tag>-<scene>-materials.csv       one line per material, the most pixels first
 *   <tag>-<scene>-material-kinds.csv  the same summed up per parent material
 * The shader sizes need the editor's program (UnrealEditor -game), because a packaged game doesn't keep them. They are counted for the graphics
 * card the game runs on, so the PC gives Direct3D's numbers and the cloud Vulkan's.
 *
 * -SpeedMaterialPixels also measures the pixels: it stops the world, gives every solid piece a number that says which materials it has, takes
 * eight pictures that hold one bit of that number each, counts, and ends the game. It keeps the materials' own movement and holes, because
 * the pieces draw themselves. See-through materials leave no number, so their pixels stay the estimate. <tag>-<scene>-material-numbers.png
 * shows the numbers as colours.
 */
struct FSpeedMaterials
{
	static bool Wanted();
	/** Once per measured picture. */
	static void Sample(UWorld* World, const FString& Tag, const FString& Scene);
};
