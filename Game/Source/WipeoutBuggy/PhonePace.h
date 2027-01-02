#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineBaseTypes.h"

class UWorld;

/**
 * 120 fps frame pacer for phones (and -Pace tests): keeps gameplay rules, crowd, towers, weapons,
 * loot, effects, sound decisions, and world actors on an exact 60 Hz beat while smoothing car,
 * camera, and active visual positions on in-between frames so 120 fps stays under 8.3 ms/frame
 * and produces bit-for-bit identical 60 Hz gameplay checksums.
 *
 * At 60 fps and below (when r.Wild.BetweenFrame == 0), everything stays completely dormant and
 * identical to today.
 *
 * Shared contract with ios/wild (WildPicture plugin, r.Wild.BetweenFrame):
 * - IsReprojected(): true whenever r.Wild.BetweenFrame == 1 (at ANY frame rate), skipping only pure
 *   world drawing while preserving 60 Hz gameplay stepping at <= 60 fps.
 * - IsBetween(): true ONLY when frame pace > 65 Hz (e.g. 120 fps), skipping 60 Hz gameplay and
 *   heavy ticks while phase-locking to r.Wild.BetweenFrame when r.Wild.Double is active.
 */
struct FPhonePace
{
	/** -1 = platform default (on on iOS / PhonePace=True / -Pace), 0 = off, 1 = on. */
	static inline int32 Mode = -1;
	/** Smooth active moving instance pools (near surfers, props, shots) on native 120 Hz in-between frames. */
	static inline bool bSmoothBetween = true;
	/** Keep secondary world actors, sound decisions, and camera wall-fade traces on the 60 Hz beat. */
	static inline bool bSkipBetweenWorld = true;

	static bool PlatformDefault();
	static void Refresh();
	static void Reset();
	static void BeginWorldTick(UWorld* World, ELevelTick TickType, float Dt);
	static FString Summary();

	static FORCEINLINE bool On()
	{
		if (!bReady) Refresh();
		return bActive;
	}
	/** True when frame pace is above ~65 Hz and 60 Hz pacing is engaged. Always false at <= 60 fps. */
	static FORCEINLINE bool IsPacing() { return bFastPace && On(); }
	/** True on an in-between frame where 60 Hz gameplay & heavy ticks are skipped (> 65 Hz only). */
	static FORCEINLINE bool IsBetween() { return bBetween && bFastPace && On(); }
	/** True when WildPicture (r.Wild.BetweenFrame == 1) will reproject this frame instead of rendering the 3D world. */
	static FORCEINLINE bool IsReprojected() { return bReprojected; }
	/** True when pure 3D world drawing (Surfers->Draw, Towers->Animate, Weapons->Draw, Effects->Draw) should be skipped. */
	static FORCEINLINE bool SkipDraw() { return IsBetween() || IsReprojected(); }
	/** True on native > 65 Hz in-between frames that need lightweight transform smoothing. */
	static FORCEINLINE bool SmoothBetween() { return IsBetween() && !IsReprojected() && bSmoothBetween; }
	/** True when secondary world/sound/wall-fade ticks should skip this in-between frame. */
	static FORCEINLINE bool SkipBetweenWorld() { return IsBetween() && bSkipBetweenWorld; }
	/** True on frames where gameplay stepped (for WildMoving::bStepped). */
	static FORCEINLINE bool Stepped() { return !IsBetween(); }
	/** Exact 60 Hz simulation step delta on full frames, 0 on in-between frames. */
	static FORCEINLINE float StepDt() { return CurStepDt; }
	/** Undilated wall-clock duration of the current full 60 Hz step (for FightBeat under 120 Hz pacing). */
	static FORCEINLINE float StepRealDt() { return LastFullStepDt; }
	/** Raw frame delta for 120 Hz car/camera/visual smoothing. */
	static FORCEINLINE float FrameDt() { return CurFrameDt; }
	/** Fraction [0, 1) elapsed since the last full 60 Hz step (e.g. 0.5 at mid-frame of 120 fps). */
	static FORCEINLINE float Alpha() { return CurAlpha; }
	/** FrameDt / LastFullStepDt (about 0.5 at 120 fps), for WildMoving::Share. */
	static FORCEINLINE float StepShare() { return CurShare; }
	/** Allowed GFrameCounter gap for prev-frame motion memos (2 when pacing or reprojecting skips alternate draws). */
	static FORCEINLINE uint64 FrameGap() { return (IsPacing() || IsReprojected() || bWildRecent) ? 2ULL : 1ULL; }
	static FORCEINLINE uint64 FullFrameCount() { return FullSteps; }

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
	static inline bool bFastPace = false;
	static inline bool bBetween = false;
	static inline bool bReprojected = false;
	static inline bool bWildLocked = false;
	static inline bool bWildRecent = false;
	static inline int32 WildZeroStreak = 2;
	static inline float UsualDt = 1.f / 60.f;
	static inline float Accum = 0.f;
	static inline float CurStepDt = 1.f / 60.f;
	static inline float CurFrameDt = 1.f / 60.f;
	static inline float LastFullStepDt = 1.f / 60.f;
	static inline float CurAlpha = 1.f;
	static inline float CurShare = 1.f;
	static inline uint64 FullSteps = 0;
	static inline uint64 BetweenSteps = 0;
	static inline const UWorld* LastWorld = nullptr;
};
