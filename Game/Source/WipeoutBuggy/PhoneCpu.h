#pragma once

#include "CoreMinimal.h"

/**
 * Lighter CPU paths for iOS phones so the chip stays cooler at 60 Hz.
 * Off by default on PC (so PC stays identical step for step), on by default on iOS
 * (via PLATFORM_IOS or [WipeoutBuggy.Picture] LightCpu=True in IOSGame.ini), and
 * testable on PC or in the headless harness with -LightCpu.
 * Every switch starts on when active and can be toggled live in F1 > Phone CPU.
 */
struct FPhoneCpu
{
	/** -1 = platform default (on on iOS, off on PC unless -LightCpu), 0 = off, 1 = on. */
	static inline int32 Mode = -1;
	/** Step 1: stop Chaos physics broadphase tree rebuilds from stationary/distant/water colliders. */
	static inline bool bPhysics = true;
	/** Step 2: update far surfers/birds/towers/stars/ripples less often and skip unchanged custom data uploads. */
	static inline bool bInstances = true;

	/** True when this platform/command-line wants light CPU mode by default. */
	static bool PlatformDefault();
	/** Recomputes the fast inline flag after Mode, config, or command line changes. */
	static void Refresh();

	static FORCEINLINE bool On()
	{
		if (!bReady) Refresh();
		return bActive;
	}
	static FORCEINLINE bool Physics() { return On() && bPhysics; }
	static FORCEINLINE bool Instances() { return On() && bInstances; }

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
};
