#pragma once

#include "CoreMinimal.h"

/**
 * The two doors of the tank's drive-thru garage. They are only a picture and stop nobody, also not the camera. That follows 8 to 14 m behind the car, so a door that
 * shuts as soon as the car is inside comes down between the two and fills the whole screen. So each door waits until the camera is through as well.
 * One tank stands on every map, so this holds for all of them.
 */
struct FGarageDoors
{
	/** F1, page Camera. Off: both doors shut at once, as before. */
	static inline bool bWait = true;
	/** The doors hang 11 to 12 m from the middle. The camera has to be this far inside, in cm from the middle, and further out than Open a shut door opens again. */
	static constexpr double Shut = 920., Open = 960.;

	/** How far each is open, 0 to 1. The first one hangs on the +Y side, the second on the -Y side. */
	float Now[2] = { 1.f, 1.f };
	bool bWaits[2] = { false, false };

	/** EyeY: where the camera is along the garage, in cm from its middle. */
	void Step(float Dt, bool bWorking, double EyeY)
	{
		for (int32 i = 0; i < 2; ++i)
		{
			bWaits[i] = bWait && (i ? -EyeY : EyeY) > (bWaits[i] ? Shut : Open);
			const bool bShuts = bWorking && !bWaits[i];
			Now[i] = FMath::FInterpConstantTo(Now[i], bShuts ? 0.f : 1.f, Dt, bShuts ? 3.5f : 4.5f);
		}
	}
};
