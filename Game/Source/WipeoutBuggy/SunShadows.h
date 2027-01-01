#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "SunShadows.generated.h"

class ADirectionalLight;
class UDirectionalLightComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UWorld;
struct FSpeedSwitch;

/** How the kept sun shadow system updates static and dynamic cascades. */
enum class EKeptShadowMethod : int32
{
	/** Tuned per-map CSM with UE 5.9 depth reuse (staggered static/far cascades, every-frame near dynamics). */
	Auto = 0,
	/** CSM depth reuse with SeparateDynamic=1 (static every N frames, near dynamic every frame). */
	InTurns = 1,
	/** CSM depth reuse with SeparateDynamic=0 (combined static+dynamic per cascade, water-safe). */
	CombinedTurns = 2,
	/** UE scrolling static CSM cache (r.Shadow.CSMCaching=1, dynamic every frame, water-safe). */
	CachedStatic = 3,
	/** Plain tuned CSM cascades without reuse or caching. */
	PlainCascades = 4
};

/** Optional near-only shadow reach cut (Step 5 switch, off by default). */
enum class EShadowNearMode : int32
{
	Full = 0,
	Near180 = 1,
	Close110 = 2
};

/** Per-map / per-race cascade geometry, bias, transition and cadence profile. */
struct FSunShadowMapProfile
{
	FName MapKey;
	bool bIsRace = false;
	bool bHasWater = false;
	float DynamicDistanceCm = 28000.f;
	int32 DynamicCascades = 4;
	float CascadeDistributionExponent = 2.05f;
	float CascadeTransitionFraction = 0.16f;
	float ShadowDistanceFadeoutFraction = 0.12f;
	float ShadowBias = 0.38f;
	float ShadowSlopeBias = 0.52f;
	float ShadowCascadeBiasDistribution = 1.0f;
	int32 FarCascades = 1;
	float FarDistanceCm = 95000.f;
	int32 ReuseInterval = 3;
	int32 FarInterval = 6;
	int32 DynamicCascadeMask = 1;
	float RadiusThreshold = 0.025f;
};

/**
 * Unified sun shadow system ("sun shadows that keep what stands still") plus independent next-step shadow cuts.
 * Off by default so today's Virtual Shadow Maps stay the baseline until the owner decides.
 */
class FSunShadows
{
public:
	// ---- Primary switch (OFF by default: 0 = Virtual shadow maps, 1 = Sun shadows that keep what stands still)
	static inline bool bKeepStill = false;

	// ---- Fine-tuning knobs exposed on F1 "Light & shadows" (all saved across versions & resettable)
	static inline EKeptShadowMethod Method = EKeptShadowMethod::Auto;
	/** 0 = auto per map, 1..8 = explicit static/far reuse interval in frames. */
	static inline int32 ReuseIntervalOverride = 0;
	/** -2 = auto per map, else bitmask: 1 (cascade 0), 3 (0-1), 7 (0-2), -1 (all). */
	static inline int32 FreshMaskOverride = -2;
	/** Per-cascade shadow map size: 1024, 2048, 3072, or 4096. */
	static inline int32 Resolution = 2048;
	/** 1 = things cast the shadow of the version the picture shows, with crisper edges. 2 = also at least 3072 dots per cascade. Without it, far shadows blur outwards and thin things like palms get wide. */
	static inline int32 FarDetail = 0;
	/** When on, adds 1 far shadow cascade for large static map landmarks (cliffs, houses, trees, dam, sea stacks). */
	static inline bool bUseFarCascade = true;
	/** Percentage multiplier on per-map cascade reach (50..150%). */
	static inline float DistancePct = 100.f;
	/** Percentage multiplier on per-map shadow bias & slope bias (50..200%). */
	static inline float BiasPct = 100.f;
	/** Cascade transition blend fraction in percent (0 = auto per map, else 5..30%). */
	static inline float TransitionPct = 0.f;
	/** World-space contact shadow length in cm (0 = off, 10..35 cm for grounded wheels & feet). */
	static inline float ContactShadowCm = 0.f;

	// ---- Step 5 independent shadow-cut switches (all OFF by default)
	/** Shadows only for what's near (Full / Near 180 m / Close 110 m). */
	static inline EShadowNearMode NearOnlyMode = EShadowNearMode::Full;
	/** Simple invisible shadow-only shapes for big multi-part objects (buggy, tank, towers, bosses). */
	static inline bool bBigProxies = false;
	/** Keep static map shadows frozen longer with aggressive shadow LODs. */
	static inline bool bKeepMapFrozen = false;

	/** Look 1 is on (LookOne.h). It keeps shadows too, with FarDetail 1 or what the player set above it, and casters for the scenery. */
	static inline bool bLookOne = false;
	/** The shadow quality look 1 draws them for, from 0, Low, to 3, Ultra. Below Ultra they reach less far, in fewer and smaller maps. Only look 1's: "sun shadows that keep what stands still" are the same at every quality. */
	static inline int32 LookLevel = 3;
	/** What counts, from the player's own lines, Fast mode and look 1. */
	static bool Keeps() { return bKeepStill || bLookOne; }
	static int32 Detail() { return bLookOne ? FMath::Max(FarDetail, 1) : FarDetail; }

	/** How many dots wide each shadow map is. A size chosen in F1 counts at every quality. */
	static int32 Dots();

	static void SetLookOne(bool bOn, int32 Level);
	static void SetKeepStill(bool bOn);
	static void SetMethod(EKeptShadowMethod InMethod);
	static void SetNearOnly(EShadowNearMode InMode);
	static void SetBigProxies(bool bOn);
	static void SetKeepMapFrozen(bool bOn);
	static void SetResolution(int32 InResolution);
	static void SetFarDetail(int32 InDetail);

	/** The five values Fast mode sets while it's on. */
	struct FLook
	{
		bool bKeepStill = false;
		EShadowNearMode NearOnlyMode = EShadowNearMode::Full;
		bool bKeepMapFrozen = false;
		bool bBigProxies = false;
		int32 Resolution = 2048;
	};
	/**
	 * Fast mode takes the five values over. The player's own are kept beside them, and what the player sets in F1 meanwhile
	 * goes there too, so that letting go brings back the player's choice as it is by then, not as Fast mode found it.
	 */
	static void HoldForFastMode(const FLook& Wish);
	static void LetGoForFastMode();
	static void RefreshAllWorlds(bool bInvalidateCache = false);

	/** Registers all SunShadows switches into FSpeedSwitches::All(). */
	static void AddSwitches(TArray<FSpeedSwitch>& OutSwitches);

	/** Computes the tuned per-map/race profile, also compensating for actual sun elevation angle. */
	static FSunShadowMapProfile ProfileFor(const UWorld* World, float SunElevationDeg = 45.f);

	/** Short human-readable status line for F1 "Light & shadows". */
	static FString ActiveSummary(const UWorld* World);
};

/**
 * Per-world runtime coordinator for FSunShadows:
 * - Captures exact original ADirectionalLight & component shadow state so toggling OFF restores VSM cleanly.
 * - Applies map/race-specific cascade distances, bias, transitions, far-shadow tagging, and big-object shadow proxies.
 * - Detects camera teleports (e.g. Moon edge wrap) and tower build/sell/merge to prevent stale shadow pops.
 */
UCLASS()
class USunShadowsSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return true; }

	void ApplyNow(bool bInvalidateCache = false);

private:
	struct FSavedSunState
	{
		bool bValid = false;
		float DynamicShadowDistanceMovableLight = 40000.f;
		int32 DynamicShadowCascades = 4;
		float CascadeDistributionExponent = 3.f;
		float CascadeTransitionFraction = 0.1f;
		float ShadowDistanceFadeoutFraction = 0.1f;
		float ShadowBias = 0.5f;
		float ShadowSharpen = 0.f;
		float ShadowSlopeBias = 0.5f;
		float ShadowCascadeBiasDistribution = 1.f;
		int32 FarShadowCascadeCount = 0;
		float FarShadowDistance = 300000.f;
		float ContactShadowLength = 0.f;
		bool bContactShadowLengthInWS = false;
	};

	struct FSavedCompShadow
	{
		bool bChangedFar = false;
		bool bOrigFar = false;
		bool bChangedCast = false;
		bool bOrigCast = true;
	};

	UDirectionalLightComponent* FindSunComponent() const;
	void CaptureOriginalSun(UDirectionalLightComponent* SunComp);
	void RestoreOriginalSun(UDirectionalLightComponent* SunComp);
	void ApplySunLightSettings(UDirectionalLightComponent* SunComp, bool bInvalidateCache);
	void SyncComponentTags(bool bForceFullScan, float DeltaTime = 0.f);
	/** Puts the parts of the next actor that has any on the waiting list. False once every actor had its turn. */
	bool NextActorsParts();
	void SyncPart(UStaticMeshComponent* CompPtr, bool bNeedFarTags, bool bNeedProxies);
	/** Forgets parts that are gone or have nothing changed. */
	void DropUntouched();
	void RestoreComponentTags();
	void EnsureProxyPools();
	void UpdateProxyPools(bool bForceStaticRebuild);
	void HideProxyPools();
	void InvalidateSunCache();

	TWeakObjectPtr<UDirectionalLightComponent> CachedSun;
	FSavedSunState SavedSun;
	TMap<TWeakObjectPtr<UStaticMeshComponent>, FSavedCompShadow> TouchedComps;

	// Single-draw-call invisible shadow-only proxy pools for Step 5 (ShadowBigProxies).
	UPROPERTY(Transient) TObjectPtr<AActor> ProxyHost;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> StaticCylinderProxy;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> MovableBoxProxy;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> MovableCylinderProxy;

	FVector LastCameraPos = FVector::ZeroVector;
	bool bHasLastCamera = false;
	int32 LastTowerCount = -1;
	int32 LastMergedCount = -1;
	/** Where the look at every part has got to: the parts still waiting, the next actor, and how many the map had last time. */
	TArray<TWeakObjectPtr<UStaticMeshComponent>> PartsWaiting;
	int32 NextLevel = 0;
	int32 NextActor = 0;
	int32 PartsThisTime = 0;
	int32 PartsLastTime = 2000;
	float PartsDue = 0.f;
	/** How many of the next pictures look at every part at once, because the map has only just begun. */
	int32 FullLooks = 3;
	/** Seconds until a level without a sun is looked through for one again. */
	float SunLookWait = 0.f, SleepAccum = 0.f;
	bool bAppliedKeepState = false;
	bool bAppliedProxyState = false;
};
