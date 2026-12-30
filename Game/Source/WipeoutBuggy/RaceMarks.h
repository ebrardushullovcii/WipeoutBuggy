#pragma once

#include "CoreMinimal.h"

class AActor;
class ARaceTrack;
class UInstancedStaticMeshComponent;

/**
 * Marks on the road of a race: worn paint, tire tracks and bars across the road. Between the kerbs the ground had hardly anything on it, so nothing rushed by where the player looks.
 * They're flat and only a picture: nothing drives differently on them. They're laid once when a race loads, always the same ones, and not on wood, belts, gaps and loose ground.
 */
struct FRaceMarks
{
	/** F1: how many of them, as a share. */
	static inline float Many = 1.f;
	/** How many lie there now. */
	static inline int32 Now = 0;

	/** Lays them for this track, once. They belong to Owner. */
	static void Lay(AActor& Owner, const ARaceTrack& Track);
	/** Once a frame: gone when a race should feel as it did before, and laid again when F1 wants more or fewer. */
	static void Tick();

private:
	static void Fill();
	static inline TWeakObjectPtr<UInstancedStaticMeshComponent> Look;
	static inline TWeakObjectPtr<const ARaceTrack> Road;
	static inline float Laid = -1.f;
};
