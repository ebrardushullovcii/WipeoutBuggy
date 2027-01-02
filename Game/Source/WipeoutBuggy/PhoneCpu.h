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
	/** Step 4: skip per-instance previous transforms (motion vectors) when FXAA is active and motion blur is off. */
	static inline bool bSkipPrevTransforms = true;
	/** Step 4: share standing tower ISMCs across the map instead of splitting into 100 m VSM cells when VSM is off. */
	static inline bool bShareTowerCells = true;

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
	/** True on phone when neither TAA (r.Mobile.AntiAliasing=2) nor motion blur needs per-instance previous transforms. */
	static bool SkipPrevTransforms();
	/** True on phone when VSM is off and standing tower ISMCs should merge across map cells to save draw calls. */
	static bool ShareTowerCells();
	/** True on phone when VSM is off so VSM-only shadow-cache invalidation/static promotion can be skipped. */
	static bool SkipVsmWork();

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
};
