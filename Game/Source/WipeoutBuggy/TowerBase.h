#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
class UStaticMeshComponent;

/** What a tower stands on where the ground isn't level. Every map has its own, from art/tower-bases. Without the models it's the plain block, as before. */
class FTowerBase
{
public:
	/** Foot is where the tower stands and how it is turned, Drop is how far below that the lowest ground is, in cm. A merged tower gets a wide one. */
	static UStaticMeshComponent* Make(ATowerActor& Tower, const FTransform& Foot, float Drop, bool bMerged = false);
	/** Moves one that is there already, for the tower somebody is pointing with. */
	static void Settle(UStaticMeshComponent& Base, const ATowerActor& Tower, const FTransform& Foot, float Drop, bool bMerged = false);
	/** Whether this merged tower needs a wide one here, because the ground isn't level. Then Top is how high it stands, and Drop how far below that the lowest ground is. */
	static bool Needs(const ARoundGame& Round, FName Merged, const FVector2f& At, float Yaw, float& Top, float& Drop);
	/** Half extents about the centre of a pair, including any offset of the merged base. */
	static FVector2f MergedHalf(FName Merged);
	/** Whether this map's own model has been imported. */
	static bool IsHere(const UWorld* World);
	/** All standing towers get theirs again, after a change in the F1 menu. */
	static void Renew(const ARoundGame& Round);

	/** From the F1 menu: 0 is the map's own, then those of the coast, Redwater and the dam, and the last one is the plain block. */
	static inline int32 Shown = 0;
	/** How far the top stands above the highest ground under it, in cm, so no grass comes through. */
	static inline float Lift = 12.f;
	/** A merged tower stands on one wide base. Off is as before: it stands as low as the lower one of its two halves, and those keep their own. */
	static inline bool bWide = true;
};
