#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Zero-overhead runtime switches and per-frame counters used by the Cost Map (-SpeedCompare=),
 * the F1 page "What costs speed", and the frame black box.
 * Everything defaults to false / off so normal gameplay pays nothing beyond a static bool test.
 */
struct FSpeedLab
{
	// ---- Surfers
	static inline bool bNoSurferThink = false;
	static inline bool bNoSurferWalk = false;
	static inline bool bNoSurferDraw = false;
	static inline bool bNoSurferAnim = false;

	// ---- Towers
	static inline bool bNoTowerAim = false;
	static inline bool bNoTowerParts = false;
	static inline bool bNoTowerFx = false;

	// ---- Weapons, shots, splashes, sparks, numbers
	static inline bool bNoWeaponsThink = false;
	static inline bool bNoWeaponsDraw = false;
	static inline bool bNoShots = false;
	static inline bool bNoSplashes = false;
	static inline bool bNoSparks = false;
	static inline bool bNoNumbers = false;

	// ---- Every sign on the screen
	static inline bool bNoHud = false;
	static inline bool bForceAllSigns = false;
	static inline bool bHideHudWave = false;
	static inline bool bHideHudTank = false;
	static inline bool bHideHudBoss = false;
	static inline bool bHideHudMinimap = false;
	static inline bool bHideHudCar = false;
	static inline bool bHideHudBoost = false;
	static inline bool bHideHudBuild = false;
	static inline bool bHideHudWeapons = false;
	static inline bool bHideHudItems = false;
	static inline bool bHideHudEdges = false;
	static inline bool bHideHudChests = false;
	static inline bool bHideHudEndless = false;

	// ---- Sounds, world, physics
	static inline bool bNoSounds = false;
	static inline bool bNoWater = false;
	static inline bool bNoAnimals = false;
	static inline bool bNoCarPhysics = false;
	static inline bool bNoWorldPhysics = false;

	// ---- Behind camera, far away, hidden, proxy rebuilds
	static inline bool bCullBehindCam = false;
	static inline bool bCullFarAway = false;
	static inline float FarCutoffCm = 8000.f;
	static inline bool bSkipHiddenWork = false;
	static inline bool bNoProxyRebuild = false;

	// ---- Per-frame telemetry counters (snapshotted on BeginFrame)
	static inline int32 CurInstancesUploaded = 0;
	static inline int32 CurProxiesRebuilt = 0;
	static inline int32 CurSurfersSeen = 0;
	static inline int32 LastInstancesUploaded = 0;
	static inline int32 LastProxiesRebuilt = 0;
	static inline int32 LastSurfersSeen = 0;

	static void NextFrame()
	{
		LastInstancesUploaded = CurInstancesUploaded;
		LastProxiesRebuilt = CurProxiesRebuilt;
		LastSurfersSeen = CurSurfersSeen;
		CurInstancesUploaded = 0;
		CurProxiesRebuilt = 0;
		CurSurfersSeen = 0;
	}

	/** Quick frustum cone + behind-camera check used by CullBehindCam and SurfersSeen. */
	static bool IsInFrontOfCamera(const FVector& EyeLoc, const FVector& EyeFwd, const FVector& Point, float MarginCm = 350.f, float CosHalfAngle = 0.25f)
	{
		const FVector Delta = Point - EyeLoc;
		const double ForwardDist = FVector::DotProduct(Delta, EyeFwd);
		if (ForwardDist < -double(MarginCm)) return false;
		const double DistSq = Delta.SizeSquared();
		if (DistSq < double(MarginCm) * double(MarginCm) * 4.0) return true;
		return ForwardDist >= FMath::Sqrt(DistSq) * double(CosHalfAngle);
	}
};

/** One thing that costs speed, and what it can be set to. Choice 0 is always how the game comes. */
struct FSpeedSwitch
{
	struct FChoice
	{
		FString Text;
		float Value = 0.f;
	};
	FName Key;
	const TCHAR* Category;
	const TCHAR* Title;
	/** Console variables divided by |. Supports "var=val" or bare "var" taking Choice.Value. Empty when handled in C++. */
	const TCHAR* Vars;
	TArray<FChoice> Choices;
	/** Diagnostic/isolation switch (removes something from the scene), never saved to DrivingTune.json. */
	bool bPrice = false;
	/** Included in the default "-SpeedCompare=costmap" one-run sweep (using choice 1). */
	bool bInCostMap = false;
	/** Forces all HUD signs visible across the entire A1-B1-B2-A2 block when comparing an individual sign. */
	bool bNeedsAllSigns = false;
	/** For C++ switches: takes Choice.Value. */
	TFunction<void(float)> Apply;
	int32 Now = 0;
};

/**
 * Full ABBA cost map and live F1 "What costs speed" page.
 *
 *   -SpeedTest=crowd_700 -SpeedCompare=costmap               full 1-run cost map + groups
 *   -SpeedTest=crowd_700 -SpeedCompare=all                   every choice of every switch
 *   -SpeedTest=crowd_700 -SpeedCompare=hud|render|groups|offscreen
 *   -SpeedTest=crowd_700 -SpeedCompare=SurferWalk+BehindCam+ProxyRebuild
 *   -SpeedCompareSeconds=2.5                                 seconds per A/B/B/A block (default 2.0)
 *
 * Each choice runs A1 -> B1 -> B2 -> A2 so slow scene drift cancels out and paired half-blocks give a real uncertainty estimate.
 * Saved/SpeedTests/<tag>-<scene>-compare.json contains Frame/Game/Draw/GPU/RHI/Unnamed/DrawCalls/Tris savings and 95% CIs.
 */
class FSpeedSwitches
{
public:
	static TArray<FSpeedSwitch>& All();
	static void Set(FSpeedSwitch& Switch, int32 Choice);
	static void ResetAll();
	/** Applies world/component visibility, shadow, WPO and physics toggles whenever changed or new actors spawn. */
	static void Tick(UWorld* World, float Dt);

	/** Read -SpeedCompare= from command line. False when nothing is to be compared. */
	static bool StartCompare(const FString& Scene);
	static bool IsComparing() { return Steps.Num() > 0; }
	static float CompareSeconds();
	/** Once per measured frame, with seconds since measurement began. */
	static void CompareFrame(float Clock, float FrameMs, float GameMs, float DrawMs, float GpuMs, float RhiMs, float UnnamedMs, int32 DrawCalls, int32 Primitives);
	static void EndCompare(const FString& Tag);

	/** How far away the surfers' lighter models take over, as a share of the usual distance. */
	static inline float CrowdNear = 1.f;
	/** The same for merged towers. */
	static inline float MergedNear = 1.f;

private:
	enum EMetricIdx : int32 { MFrame = 0, MGame, MDraw, MGpu, MRhi, MUnnamed, MDrawCalls, MTris, MNum };
	struct FHalfBlock
	{
		double Sum[MNum] = {};
		double SumSq[4] = {}; // Frame, Game, Draw, Gpu for within-block variance
		TArray<float> FrameSamples;
		int32 Count = 0;
	};
	struct FStep
	{
		int32 Switch = 0;
		int32 Choice = 0;
		/** 0=A1 (usual), 1=B1 (changed), 2=B2 (changed), 3=A2 (usual). */
		FHalfBlock Blocks[4];
	};
	static inline TArray<FStep> Steps;
	static inline int32 ActiveBlock = INDEX_NONE;
	static inline int32 ActiveStep = INDEX_NONE;
	static inline float BlockSeconds = 2.0f;
	static inline FString SceneName;
};
