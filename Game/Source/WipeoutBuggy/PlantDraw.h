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
	/** How far away grass, flowers and bushes are drawn at all, 1 is as on the PC. A phone's picture page turns it. Trees always stay. */
	static inline float Reach = 1.f;
	/** F1: off takes their shadows away, to see what those cost. */
	static inline bool bShadows = true;

	/** Only plants have lighter versions for the distance, see AArtInstances::AddBatch. With one paint (OnePaint.h) they wear a model without those, but it lies in a folder Plants like the one it replaces. */
	static bool IsPlant(const UInstancedStaticMeshComponent* Group);
	/** For a map that opens, before anything else looks for its plants. */
	static void Start(AArtInstances& Home);
	/** After one of the values above changed. */
	static void Apply(UWorld* World);
	/** How many plants there are, and in how many groups. */
	static FIntPoint Count(const UWorld* World);
};
