#pragma once

#include "CoreMinimal.h"
#include "SolidPaint.h"
#include "Components/InstancedStaticMeshComponent.h"

class UMaterialInterface;
class UPooledMeshComponent;

/** Surfers and towers don't think in every picture, see FightBeat.h. What they add to a pool while they think stays until they think again, and glides on the way it went. */
struct FPoolThinks
{
	uint32 Count = 1;
	bool bNow = false, bShown = false;
	/** Seconds of that step, since it, and since it in the picture before. */
	float Long = 0.f, Since = 0.f, Before = 0.f;
};

/** Fills an instanced mesh from scratch every frame. Slots are kept and hidden rather than removed, which is far cheaper. */
struct FInstancePool
{
	UInstancedStaticMeshComponent* Mesh = nullptr;

	void Begin();
	/** Before is where the same thing was last frame, so fast movers blur and sharpen correctly. */
	void Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom = {});
	void Add(const FTransform& At, TConstArrayView<float> Custom = {});
	void End();
	/** Lightweight transform-only smoothing for 120 Hz in-between frames (zero custom-data upload, zero allocs). */
	void GlideBetween(float Share);
	int32 Num() const { return Now.Num() + (KeptIn == Thinks.Count ? Kept.Num() : 0); }
	/** True when empty and already settled into its desired visibility state so sparse lists can skip polling it. */
	bool IsDormant() const;
	/** Optional sparse active-pool tracking so large pool sets (e.g. Crowd's ~471 pools) only Begin/End active pools. */
	void BindActiveList(TArray<FInstancePool*>* InList) { ActiveList = InList; bInActiveList = false; }
	void UnbindActiveList() { ActiveList = nullptr; bInActiveList = false; }
	void MarkActive() { if (ActiveList && !bInActiveList) { bInActiveList = true; ActiveList->Add(this); } }
	void MarkInactive() { bInActiveList = false; }
	bool IsInActiveList() const { return bInActiveList; }
	bool HasShownInstances() const { return Shown > 0; }
	/** Phone CPU: non-zero tags a far LOD crowd pool that updates at 20 Hz, staggered by phase (FarGroup % 3). */
	uint8 FarGroup = 0;
	/** Exclude from WildPicture per-object motion tracking (e.g. expanding/rotating ring water, thin translucent beams, ground footprints). */
	bool bWildIgnore = false;
	bool IsFarHeld(bool bHoldFar) const;
	/** Lazily upgrades a pool created without per-instance previous transforms to emit motion vectors on first move. */
	void EnablePrevTransforms();
	void DisablePrevTransforms();
	bool TracksPrevTransforms() const { return bTrackPrev; }

	static inline FPoolThinks Thinks;

	/**
	 * Unreal sends moved instances to the graphics card by itself. Asking it to mark the drawing data as changed on top throws the whole
	 * group away and makes a new one, every frame. This brings that back, only to compare (F1, "What costs speed").
	 */
	static inline bool bRebuild = false;
	/** O(1) tight bounds, editor Modify() skip, and unchanged small static pool upload skip (F1, "What costs speed"). */
	static inline bool bFastBounds = true;
	/** Skip uploads on stationary pools up to 512 instances (O(1) probe + non-gliding FightBeat) & sleep idle UPuffFields (F1, "What costs speed"). */
	static inline bool bPoolSleep = true;
	/** Unregisters empty pooled ISMCs instead of merely hiding them, and re-registers on first use (F1, "What costs speed"). */
	static inline bool bUnregEmpty = false;

	/** Which version of the weapons', bosses' and items' models is drawn: 0 lets the graphics card choose for each by its size on the screen, 1 is always the full one, 99 the lightest (F1, "What costs speed"). See Tools/lighten_models.py. */
	static inline int32 OnlyModel = 0;
	static void SetOnlyModel(int32 Which);

	static UInstancedStaticMeshComponent* Make(AActor* Owner, UStaticMesh* StaticMesh, int32 CustomFloats, bool bShadow, bool bPrevTransforms = true, int32 InitialCapacity = 1, UMaterialInterface* OverrideMaterial = nullptr);

	/** An empty pool, and an empty field of puffs, hides after this long. In seconds, because counted in pictures it was 8 s at 30 fps and 0.8 s at 300. */
	static constexpr double IdleSeconds = 4.0;

private:
	FSolidPaint PaintChoice;
	void SyncMesh();
	FORCEINLINE void TrackBounds(const FTransform& At)
	{
		const FVector Loc = At.GetLocation();
		MinP = MinP.ComponentMin(Loc);
		MaxP = MaxP.ComponentMax(Loc);
		const FVector AbsScale = At.GetScale3D().GetAbs();
		const double BigScale = FMath::Max3(AbsScale.X, AbsScale.Y, AbsScale.Z);
		if (BigScale > MaxScale) MaxScale = BigScale;
	}

	TArray<FTransform> Now, Before, LastNow, LastBefore, Kept, KeptWas, GlideNow;
	TArray<FVector> StepDelta;
	TArray<float> Data, LastData, KeptData;
	FTransform ProbeTransform = FTransform::Identity;
	FVector MinP = FVector(BIG_NUMBER), MaxP = FVector(-BIG_NUMBER);
	double MaxScale = 0.0;
	UInstancedStaticMeshComponent* CachedMesh = nullptr;
	UPooledMeshComponent* CachedPooled = nullptr;
	TArray<FInstancePool*>* ActiveList = nullptr;
	uint32 KeptIn = 0;
	int32 Shown = 0;
	/** When it last held something, in the app's seconds. Long ago at first, so a pool that is never used hides at once. */
	double LastUsed = -1.e9;
	int32 ProbeIdx = 0;
	bool bEnded = true;
	bool bTrackPrev = true;
	bool bHasLast = false;
	bool bHasLastData = false;
	bool bHasProbe = false;
	bool bInActiveList = false;
	bool bHasStepDelta = false;
};
