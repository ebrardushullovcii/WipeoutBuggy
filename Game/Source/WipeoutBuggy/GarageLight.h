#pragma once

#include "CoreMinimal.h"

class UPointLightComponent;
class UWorld;

/**
 * Lamps inside the tank's garage, where the model's own ceiling lamps glow. Only on the moon: its sky is black, so the bay gets next to no
 * light from it and was nearly black inside. Every other map has none of this, not even switched off.
 *
 * Two small lights that cast no shadows and end inside the building, so nothing outside gets brighter. At 0 they are taken away again.
 */
struct FGarageLight
{
	/** F1: how much of it, where 1 is the light as it comes and 0 is none. */
	static inline float Share = 1.f;
	/** The maps that get it. */
	static bool IsFor(const UWorld* World);
	/** Makes, changes or takes away the lamps of this world's tank, whatever Share and the map say right now. */
	static void Fit(UWorld* World);
	/** The lamps this world has right now. */
	static TArray<UPointLightComponent*> Lamps(const UWorld* World);
};
