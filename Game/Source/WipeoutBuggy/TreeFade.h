#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Smoothly fades trees, big plants and flags that stand between the camera and the car in rounds.
 *
 * Driven entirely in the shader via /Game/Art/Materials/MPC_TreeFade (Tools/shaders/tree_fade.hlsl):
 * zero per-tree CPU work, zero instance-buffer updates, zero HISM/ISM rebuilds, and shadows stay solid via ShadowReplace.
 * Races keep their own lens clear (LensClear.h) and original near-lens dissolve; build mode holds the map solid.
 */
struct FTreeFade
{
	/** F1 Camera page: master switch, available on both phone and PC independently. */
	static inline bool bOn = true;
	/** F1 Camera page: how strongly blocking foliage/flags fade (0 = off, 1 = gone in the middle, default 0.85). */
	static inline float Strength = 0.85f;
	/** F1 Camera page: distance from the camera-to-car sightline where fading starts, in metres (default 2.6 m). */
	static inline float Reach = 2.6f;

	/** Called each frame right after the camera moves (ABuggyPawn::PlaceCamera). */
	static void Update(UWorld* World, const FVector& Eye, const FVector& Car, float Dt, bool bRoundMode, bool bCut);
	/** Called while paused in build mode so trees smoothly return solid while placing towers. */
	static void HoldSolid(UWorld* World, float Dt);
	/** Whether this copy of the game has the material for it (Tools/build_tree_fade.py). Without it nothing fades, and F1 doesn't offer it. */
	static bool IsThere();
	/** Clear cached pointers when changing levels. */
	static void Reset();
};
