#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
class UStaticMeshComponent;

/** What a tower stands on where the ground isn't level. Every map has its own, from art/tower-bases. Without the models it's the plain block, as before. */
class FTowerBase
{
public:
	/** Foot is where the tower stands and how it is turned, Drop is how far below that the lowest ground is, in cm. */
	static UStaticMeshComponent* Make(ATowerActor& Tower, const FTransform& Foot, float Drop);
	/** Whether this map's own model has been imported. */
	static bool IsHere(const UWorld* World);
	/** All standing towers get theirs again, after a change in the F1 menu. */
	static void Renew(const ARoundGame& Round);

	/** From the F1 menu: 0 is the map's own, then those of the coast, Redwater and the dam, and the last one is the plain block. */
	static inline int32 Shown = 0;
	/** How far the top stands above the highest ground under it, in cm, so no grass comes through. */
	static inline float Lift = 12.f;
};
