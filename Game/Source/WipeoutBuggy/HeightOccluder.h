#pragma once

#include "CoreMinimal.h"

class ACrowd;
class FWalkGrid;
class UWorld;

/**
 * Cheap conservative terrain/building occlusion test using the map's 1 m WalkGrid height data.
 * Phone-only (gated by FPhoneUnseen::HeightOcclude()):
 * - Tests a small round-robin budget of surfers per frame on the game thread (no physics traces).
 * - Caches each surfer's verdict for FPhoneUnseen::OccludeHoldSec (~0.5 s) in a lock-free 32 KB flat table.
 * - Immediately invalidates cached hidden verdicts on camera cuts or fast camera movement (> 6 m or > 12 deg)
 *   and applies a conservative 3 m neighborhood minimum + height safety margin so nobody pops in late.
 */
class FHeightOccluder
{
public:
	static constexpr int32 TableSize = 2048;
	static constexpr int32 TableMask = TableSize - 1;

	/** Conservative sightline test against WalkGrid height cells (no Unreal traces). */
	static bool IsHiddenByTerrain(const FWalkGrid& Grid, const FVector& Eye, const FVector& TargetFeet, float TargetHeightCm, float MarginCm);

	/** Updates the amortized per-surfer occlusion cache on the game thread once per frame before crowd drawing. */
	static void BeginCrowdFrame(const UWorld* World, const ACrowd& Crowd, const FVector& Eye, const FVector& Forward, bool bCameraCut);

	/** Lock-free O(1) read for worker threads and ACrowd::Draw. Returns true only when freshly proven hidden. */
	static bool IsSurferHidden(const UWorld* World, int32 SurferId, double CrowdNow);

	/** Resets cached state (e.g. on map load). */
	static void Reset();
};
