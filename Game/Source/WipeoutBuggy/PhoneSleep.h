#pragma once

#include "CoreMinimal.h"
#if !defined(WB_HARNESS)
#include "Tasks/Task.h"
#endif

class UWorld;

/**
 * Phone-only CPU sleep, slower rhythms, frugal-core routing, and menu/pause/build silencing.
 *
 * Off on PC by default so PC stays step-for-step identical. On by default on iOS (unless
 * -NoPhoneSleep is passed for A/B watt tests), and testable on PC or in the Linux harness
 * with -PhoneSleep. Every subsystem and rate is live-tunable in F1 > Phone sleep.
 */
struct FPhoneSleep
{
	/** -1 = platform default (on on iOS, off on PC unless -PhoneSleep), 0 = off, 1 = on. */
	static inline int32 Mode = -1;
	/** Step 1: E-core QoS for Unreal/game background workers & frugal task priority. */
	static inline bool bFrugalCores = true;
	/** Step 2: sleep idle towers, chests, birds, wildlife, leaves, geysers, gates, off-screen effects, slow tickers. */
	static inline bool bSleepIdle = true;
	/** Step 3: slower unnoticed rhythms (tower targets, sound decisions, distances/arrows, weather/light). */
	static inline bool bSlowRhythms = true;
	/** Step 4: near-zero world work in menus, pause, and building. */
	static inline bool bMenuSleep = true;

	/** Step 3 tunable rates (Hz). */
	static inline float TowerTargetHz = 10.f;
	static inline float SoundHz = 20.f;
	static inline float ArrowHz = 10.f;
	static inline float WeatherLightHz = 5.f;

	/** True when this platform/command-line wants phone sleep on by default. */
	static bool PlatformDefault();
	/** Recomputes cached activation flag after Mode, config, or command-line changes. */
	static void Refresh();

	static FORCEINLINE bool On()
	{
		if (!bReady) Refresh();
		return bActive;
	}
	static FORCEINLINE bool FrugalCores() { return On() && bFrugalCores; }
	static FORCEINLINE bool SleepIdle() { return On() && bSleepIdle; }
	static FORCEINLINE bool SlowRhythms() { return On() && bSlowRhythms; }
	static FORCEINLINE bool MenuSleep() { return On() && bMenuSleep; }

	/** Stride in FightBeat steps (60 Hz) for staggered tower target checks (e.g. 10 Hz -> 6). */
	static FORCEINLINE int32 TowerTargetStride()
	{
		if (!SlowRhythms() || TowerTargetHz <= 0.f || TowerTargetHz >= 59.f) return 1;
		return FMath::Max(1, FMath::RoundToInt(60.f / TowerTargetHz));
	}
	static FORCEINLINE float SoundStep() { return (SlowRhythms() && SoundHz > 0.f) ? (1.f / SoundHz) : 0.f; }
	static FORCEINLINE float ArrowStep() { return (SlowRhythms() && ArrowHz > 0.f) ? (1.f / ArrowHz) : 0.f; }
	static FORCEINLINE float WeatherLightStep() { return (SlowRhythms() && WeatherLightHz > 0.f) ? (1.f / WeatherLightHz) : 0.f; }

	/** True when the 3D world is covered by a full menu (bDisableWorldRendering), paused, or in building view. */
	static bool IsWorldQuiet(const UWorld* World);
	/** True only when a full-screen menu completely hides the 3D world. */
	static bool IsWorldCovered(const UWorld* World);

	/** Launch a background helper task on frugal E-core workers on iOS, or Normal on PC/harness. */
	template <typename BodyType>
	static auto LaunchFrugal(const TCHAR* Name, BodyType&& Body)
	{
#if defined(WB_HARNESS)
		return UE::Tasks::Launch(Name, Forward<BodyType>(Body));
#else
		return UE::Tasks::Launch(Name, Forward<BodyType>(Body),
			FrugalCores() ? UE::Tasks::ETaskPriority::BackgroundNormal : UE::Tasks::ETaskPriority::Normal);
#endif
	}

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
};
