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

	/** What the tower window's camera looks at and from how far. All of the tower is in the picture, and the camera is well outside it. Never closer than it was. */
	void View(FVector& Focus, float& Distance) const;

	// ---- for the F1 menu
	/** Off: 9 m up and 42 m away for every tower, as it was. */
	static inline bool bFit = true;
	/** How much of the picture the tower may fill, in percent: of its height, and of the width between the tower and the picture's edge. */
	static inline float Fill = 85.f;
	/** What it was for every tower, in cm. */
	static constexpr double OldUp = 900., OldFar = 4200.;
};
