#pragma once

#include "CoreMinimal.h"

class AArtInstances;
class UInstancedStaticMeshComponent;

/**
 * Draws a map's trees and plants with little work for the processor.
 * The map keeps them in the kind of component that goes through all plants in every picture, once for the view and once for each shadow, to find what's
 * in sight and how much detail it needs. This swaps it for the plain kind, where the graphics card finds that out by itself, for each plant on its own.
 * What you see and what stops the car stays the same.
 */
struct FPlantDraw
{
	/** F1 "Trees and plants": off brings back what the map has, to compare. */
	static inline bool bQuick = true;
	/** F1: how far away plants keep their detail, 1 is what they were made for. */
	static inline float Detail = 1.f;
	/** F1: off takes their shadows away, to see what those cost. */
	static inline bool bShadows = true;

	/** F1: cuts every kind of plant into blocks this many metres wide, so whatever is out of sight can be left out at once. 0 keeps each kind in one group. */
	static inline float Block = 0.f;

	/** For a map that opens, before anything else looks for its plants. */
	static void Start(AArtInstances& Home);
	/** After one of the values above changed. */
	static void Apply(UWorld* World);
	/** How many plants there are, and in how many groups. */
	static FIntPoint Count(const UWorld* World);
};
