#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Phone startup, transition, restart, garage and foreground-resume optimizations plus live on-device timing telemetry.
 * Enabled by default on iPhone (QuickStart=True in IOSGame.ini) and off by default on PC so the PC build stays step-for-step identical.
 * Toggleable from CLI (-PhoneQuickStart / -NoPhoneQuickStart / -NoQuickSettle / -NoQuickDefer / -NoQuickPrewarm / -NoQuickMemory / -NoQuickGarage / -NoQuickShaders)
 * and live in the F1 menu ("Quick start").
 */
struct FPhoneQuickStart
{
	/** -1 = platform/INI default, 0 = force off, 1 = force on. */
	static inline int32 Mode = -1;
	static inline bool bFastSettle = true;
	static inline bool bFastFirstLook = true;
	static inline bool bDeferTitle = true;
	static inline bool bPrewarmMaps = true;
	static inline bool bKeepMemory = true;
	static inline bool bFastGarage = true;
	static inline bool bFastShaders = true;

	/** Tunable phone budgets (seconds). */
	static inline float SettleSmoothSec = 0.25f;
	static inline float SettleMostSec = 0.90f;
	static inline float FirstLookMostSec = 0.35f;
	static inline float LeaveWashSec = 0.25f;
	static inline float RevealHoldSec = 0.08f;
	static inline float RevealFadeSec = 0.22f;
	static inline int32 MaxResidentMaps = 2;

	/** Live on-device timing numbers (ms), readable directly in F1 > "Quick start" on iPhone. */
	static inline double BootToModuleMs = 0.0;
	static inline double ModuleToMapMs = 0.0;
	static inline double MapToTitleMs = 0.0;
	static inline double ColdToTitleMs = 0.0;

	static inline FName LastPlayMap = NAME_None;
	static inline double PlayWashMs = 0.0;
	static inline double PlayMapLoadMs = 0.0;
	static inline double PlayPrepMs = 0.0;
	static inline double PlayFirstLookMs = 0.0;
	static inline double PlayShaderMs = 0.0;
	static inline double PlaySettleMs = 0.0;
	static inline double PlayTotalMs = 0.0;

	static inline double LastRestartMs = 0.0;
	static inline double GarageOpenMs = 0.0;
	static inline double GaragePortraitMs = 0.0;
	static inline double GarageBackMs = 0.0;
	static inline double LastResumeMs = 0.0;
	static inline int32 MemoryWarnings = 0;

	static bool PlatformDefault();
	static void Refresh();
	static void Begin();
	static void End();

	static FORCEINLINE bool On()
	{
		if (!bReady) Refresh();
		return bActive;
	}
	static FORCEINLINE bool FastSettle() { return On() && bFastSettle; }
	static FORCEINLINE bool FastFirstLook() { return On() && bFastFirstLook; }
	static FORCEINLINE bool DeferTitle() { return On() && bDeferTitle; }
	static FORCEINLINE bool PrewarmMaps() { return On() && bPrewarmMaps; }
	static FORCEINLINE bool KeepMemory() { return On() && bKeepMemory; }
	static FORCEINLINE bool FastGarage() { return On() && bFastGarage; }
	static FORCEINLINE bool FastShaders() { return On() && bFastShaders; }

	/** True when packaged read-only CSV tables do not need re-parsing on every BeginPlay/Restart. */
	static bool SkipRedundantTableReload();

	/** Speculatively preload a map's asset dependencies, crowd, and chosen towers as soon as the player touches it on the Map page. */
	static void PrewarmMap(FName MapName, FName CarName, const TArray<FName>& Towers);
	/** Keeps a visited map's loaded dependency bundle resident until memory pressure or eviction. */
	static void RememberMap(FName MapName);
	/** Release all non-essential resident caches immediately (called on iOS memory warning or F1 action). */
	static void ReleaseMemoryCache(const TCHAR* Reason);
	/** Register an external callback to flush optional caches (e.g. garage portraits, screen textures, extra crowds) on memory warning. */
	static void RegisterMemoryReleaser(TFunction<void()> Fn);

	/** Telemetry hooks for every user-visible transition. */
	static void NoteTitlePainted();
	static void NotePlayPressed(FName TargetMap, bool bSameMap);
	static void NoteRoundPrepDone(double PrepMs);
	static void NoteSettleDone(double FirstLookMs, double ShaderMs, double SettleMs);
	static void NoteDrivingVisible();
	static void NoteRestartBegin();
	static void NoteRestartEnd();
	static void NoteGarageOpenBegin();
	static void NoteGaragePainted();
	static void NoteGaragePortraitDone(double Ms);
	static void NoteGarageBackBegin();
	static void NoteGarageBackPainted();

	static FString SummaryLine();
	static FString PrewarmStatus();
	static int32 ResidentMapCount();

private:
	static inline bool bReady = false;
	static inline bool bActive = false;
};
