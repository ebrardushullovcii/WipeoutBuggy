#pragma once

#include "CoreMinimal.h"

/**
 * Phone-only scalability CVar defaults and live F1 / command-line switches for measuring each
 * setting individually from a single build:
 *   -NoPhoneSettings         reverts r.GTSyncType=1 (and disables the phone picture trims below)
 *   -NoPhoneEyeAdaptation    reverts r.EyeAdaptationQuality=2 on phone
 *   -NoPhoneLutSize          reverts r.LUT.Size=32 on phone
 */
struct FPhoneSettings
{
	/** Skip auto-exposure histogram pass on phone (r.EyeAdaptationQuality=0 vs 2). Starts ON. */
	static inline bool bNoEyeAdaptation = true;
	/** Use compact 16x16x16 color LUT on phone (r.LUT.Size=16 vs 32). Starts ON. */
	static inline bool bSmallLut = true;

	static int32 WantedEyeAdaptation() { return bNoEyeAdaptation ? 0 : 2; }
	static int32 WantedLutSize() { return bSmallLut ? 16 : 32; }
	static void SetNoEyeAdaptation(bool bOn);
	static void SetSmallLut(bool bOn);
	static void ApplyAll();
};
