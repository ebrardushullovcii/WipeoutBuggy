#pragma once

#include "CoreMinimal.h"

namespace TripCurios
{
	/** F1: strength multiplier for the 20 souvenir moments in TripCurios.cpp. */
	inline float Power = 1.f;
	/** F1: show active souvenir callouts and timers on the HUD. */
	inline bool bShow = true;
	inline int32 PickIndex = 0;
	/** For tests: simulate a hard braking step. */
	inline bool bPretendBrake = false;
	/** For tests and F1: how often each souvenir went off in this trip. */
	inline TMap<FName, int32> Went;

	const TArray<FName>& Names();
}
