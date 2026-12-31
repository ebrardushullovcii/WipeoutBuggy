#pragma once

#include "CoreMinimal.h"

/**
 * Lighter simulation and query paths for iOS phones so the chip stays cooler at 60 Hz.
 * Off by default on PC (so PC stays identical step for step), on by default on iOS
 * (via PLATFORM_IOS or [WipeoutBuggy.Picture] LightCpu=True in IOSGame.ini), and
 * testable on PC or in the headless harness with -LightCpu.
 * Every switch starts on when active and can be toggled live in F1 > Phone CPU.
 */
struct FPhoneCpu
{
	/** -1 = platform default (on on iOS, off on PC unless -LightCpu), 0 = off, 1 = on. */
	static inline int32 Mode = -1;
	/** Step 1: fast ground-height lookup via WalkGrid + 1-ray fallback + breaking-wave lookahead. */
	static inline bool bQueries = true;

	/** True when this platform/command-line wants light CPU mode by default. */
	static bool PlatformDefault();
	/** Recomputes the fast inline flag after Mode, config, or command line changes. */
	static void Refresh();

	static FORCEINLINE bool On()
	{
		if (!bReady) Refresh();
		return bActive;
	}
	static FORCEINLINE bool Queries() { return On() && bQueries; }

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
};
