#pragma once

#include "CoreMinimal.h"

/**
 * "Fast" picture mode (Performance Mode): bundles measured GPU & drawing-thread wins that keep
 * the bright painted toy look crisp while pushing GPU 1% lows below 6.94 ms (>= 144 fps) at 100% 1080p.
 *
 * Accessible in Settings > Picture > Picture quality ("Fast"), F1 > "Fast mode",
 * and via -SpeedCompare=FastMode / -SpeedOn=FastMode=100.
 * Disabling Fast mode restores every CVar and C++ toggle it modified cleanly so
 * Low / Medium / High / Ultra scalability levels never inherit leftover overrides.
 */
class FFastMode
{
public:
	static bool IsEnabled();
	/** Enables or disables Fast mode immediately, restoring all saved state when off. */
	static void SetEnabled(bool bEnable);
	/** Re-applies the active Fast mode mix if currently enabled (e.g. live F1 ingredient tweak). */
	static void Refresh();
	/** Applies Fast mode with a specific internal render scale override (100 = keep Settings > Render size). */
	static void SetEnabledWithScale(bool bEnable, int32 OverrideScalePct);
	/** Remembers the last non-Fast Settings quality (0..3) so toggling Fast off in F1 returns there. */
	static void NoteNonFastQuality(int32 Qual);
	static int32 LastNonFastQuality();

	// ---- Individual ingredients (all live, resettable, and saved in F1 > "Fast mode")
	/** 0 = Balanced Fast (100%, Near 180m shadows), 1 = Bolder Fast (75%, Close 110m / no small shadows, big proxies, steeper LOD). */
	static inline int32 StylePreset = 0;
	/** 0 = Kept sun shadows (SunShadows Near 180m), 1 = Kept sun shadows (Full map), 2 = Kept sun shadows (Close 110m), 3 = Kept + Frozen map, 4 = Tuned VSM, 5 = Off. */
	static inline int32 ShadowPreset = 0;
	/** When on, uses SunShadows simple invisible shadow-only shapes for big multi-part objects in Fast mode. */
	static inline bool bBigShadowProxies = false;
	/** 0 = Low TSR 100% (fast, clean clouds), 1 = Lean TSR 100%, 2 = TAA + sharpen, 3 = FXAA + sharpen, 4 = Keep Ultra TSR, 5 = FXAA + SGSR 1 (no TSR), 6 = FXAA + FSR 1 (no TSR). */
	static inline int32 SmoothPreset = 0;
	/** 0 = SSAO off (clean bright toy look), 1 = SSAO 1-level, 2 = Keep Ultra SSAO. */
	static inline int32 AoPreset = 0;
	/** 0 = Sky-only half-res (no SSR, bright tropical sea), 1 = Keep Ultra SSR, 2 = Off. */
	static inline int32 WaterPreset = 0;
	/** 0 = Clean Bloom 2 + no film grain, 1 = Bloom off + no film grain, 2 = Keep Ultra post. */
	static inline int32 PostPreset = 0;
	/** 0 = Fast effects (TransVol 24, 50% sep-trans, PuffFadeCut 2, SkipLowFade 0.22), 1 = Keep Ultra. */
	static inline int32 EffectsPreset = 0;
	/** 0 = Fast LODs & Nanite 2px (LOD 1.6x, ViewDist 0.75, Crowd 0.7, Merged 0.55, Foliage 0.6), 1 = Ultra, 2 = Bolder LODs & Nanite 3px (LOD 2.2x, ViewDist 0.6, Foliage 0.35). */
	static inline int32 LodPreset = 0;
	/** 0 = Smart occlusion (OccDist 200m + Downsampled queries + 2f buffer), 1 = No queries + GPU inst + GTSync 1, 2 = HZB 1, 3 = Keep default. */
	static inline int32 OccPreset = 0;
	/** Internal render scale override while Fast is on (100 = respect Settings > Render size slider). */
	static inline int32 FastScalePct = 100;
};
