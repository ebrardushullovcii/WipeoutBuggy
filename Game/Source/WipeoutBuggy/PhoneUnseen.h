#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Phone-only skipping of purely visual and inaudible work when things are outside the picture,
 * hidden behind hills/buildings, tiny in the distance, or covered by a menu.
 *
 * Strict invariant: gameplay simulation (hits, movement, damage, loot, spawning, RNG) never depends
 * on anything here. Off by default on PC (so PC stays step-for-step identical), on by default on iOS
 * (via PLATFORM_IOS or [WipeoutBuggy.Picture] PhoneUnseen=True in IOSGame.ini), and testable on PC
 * or in the headless harness with -PhoneUnseen.
 * Every switch works live in F1 > Phone Unseen.
 */
struct FPhoneUnseen
{
	/** -1 = platform default (on on iOS, off on PC unless -PhoneUnseen), 0 = off, 1 = on. */
	static inline int32 Mode = -1;

	/** Stop eye-only visual updates when a menu, chest, upgrade book, pause screen, or results covers the world. */
	static inline bool bMenuStop = true;
	/** Skip off-screen visual/pose work and compute or catch up from the clock when re-entering view. */
	static inline bool bOffscreenSkip = true;
	/** Skip figures hidden behind hills or buildings using the map's WalkGrid height data (amortized, 0.5 s TTL). */
	static inline bool bHeightOcclude = true;
	/** Step far/tiny visual poses, tower parts, and effects at 30/15/10 Hz in staggered turns. */
	static inline bool bDistantRate = true;
	/** Drop inaudible/masked sounds early and enforce a hard simultaneous voice cap on phone. */
	static inline bool bSoundCull = true;

	/** Hard cap on simultaneous active voices on phone (protected player/boss/alarm/UI sounds are never dropped or stolen). */
	static inline int32 MaxVoices = 16;
	/** Maximum spatial sound distance in metres on phone (PC is 120 m). */
	static inline float SoundMaxDistM = 90.f;
	/** Minimum estimated linear loudness at the ear after distance attenuation. */
	static inline float SoundMinGain = 0.03f;

	/** Number of surfers checked per frame against the WalkGrid height field in round-robin turns. */
	static inline int32 OccludeBudget = 24;
	/** How long a height-occlusion verdict stays valid before re-checking (seconds). */
	static inline float OccludeHoldSec = 0.5f;
	/** Conservative height clearance margin (cm) above terrain/buildings so nobody pops in late. */
	static inline float OccludeMarginCm = 140.f;

	/** Live diagnostics shown in F1 > Phone Unseen. */
	static inline int32 StatMenuStopped = 0;
	static inline int32 StatOffscreenSkipped = 0;
	static inline int32 StatHeightOccluded = 0;
	static inline int32 StatRateReused = 0;
	static inline int32 StatSoundsDropped = 0;

	/** True when this platform, config, or command line wants PhoneUnseen on by default. */
	static bool PlatformDefault();
	/** Recomputes the fast inline active flag after Mode, config, or command line changes. */
	static void Refresh();
	/** Human-readable live diagnostic summary for F1. */
	static FString Summary();

	static FORCEINLINE bool On()
	{
		if (!bReady) Refresh();
		return bActive;
	}
	static FORCEINLINE bool MenuStop() { return On() && bMenuStop; }
	static FORCEINLINE bool OffscreenSkip() { return On() && bOffscreenSkip; }
	static FORCEINLINE bool HeightOcclude() { return On() && bHeightOcclude; }
	static FORCEINLINE bool DistantRate() { return On() && bDistantRate; }
	static FORCEINLINE bool SoundCull() { return On() && bSoundCull; }

	/**
	 * True when a full-screen overlay (title, prep, upgrade book, chest pick, pause menu, settings, or results)
	 * covers the 3D world so purely visual work can stop completely. Cached once per frame.
	 * Automatically triggers a view-cull camera-cut wake when the covering menu closes.
	 */
	static bool IsWorldCovered(const UWorld* World);

	/**
	 * Maps an object's projected screen height fraction (RadiusCm / (DistCm * TanV)) to a frame stride:
	 * 1 = 60 Hz (close/prominent), 2 = 30 Hz (medium), 4 = 15 Hz (far), 6 = 10 Hz (tiny).
	 */
	static FORCEINLINE int32 RateStride(double DistCm, double RadiusCm, double TanV)
	{
		const double Denom = FMath::Max(DistCm * FMath::Max(TanV, 0.2), 1.0);
		const double Frac = RadiusCm / Denom;
		if (Frac >= 0.045) return 1;
		if (Frac >= 0.024) return 2;
		if (Frac >= 0.014) return 4;
		return 6;
	}

	/** Staggered turn test so reduced-rate updates spread evenly across frames with no synchronized spikes. */
	static FORCEINLINE bool IsTurn(uint32 Id, uint64 Frame, int32 Stride)
	{
		return Stride <= 1 || ((uint64(Id) + Frame) % uint64(Stride)) == 0;
	}

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
};
