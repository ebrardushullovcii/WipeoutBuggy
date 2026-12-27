#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;

/**
 * How much room a tower takes up where it stands, and where the tower window's camera has to be to show all of it.
 *
 * The window used to look at every tower from 42 m, at a point 9 m above its foot. The Tsunami Machine is so big that this put the camera inside it.
 */
struct FTowerSize
{
	/** The middle of its foot. */
	FVector Foot = FVector::ZeroVector;
	/** How far it reaches sideways from there at most, and how high its top is above it, in cm. Both 0 when nothing of it can be measured. */
	double Reach = 0., Height = 0.;

	/** This tower as it looks right now. A tower inside a merged one gives the merged one, because that is what stands there. */
	static FTowerSize Of(const ARoundGame& Round, const ATowerActor& Tower);

	// ---- for the F1 menu
	/** Let the tower model, as well as the reach on the ground, set the minimum distance. */
	static inline bool bFit = true;
	/** How much of the space beside the panel the model may fill, in percent. */
	static inline float Fill = 85.f;
};
