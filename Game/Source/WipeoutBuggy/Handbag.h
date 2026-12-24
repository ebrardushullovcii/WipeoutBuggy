#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
class FJsonObject;
class FPropArt;
struct FSurfer;

/** Extra twist a merged tower gives to the big handbag it throws. */
enum class EBagTwist : uint8 { None, Wet, Push, Slow, Shock };

/** Everything needed to launch one handbag into the crowd. */
struct FBagSpec
{
	ATowerActor* Owner = nullptr;
	FName SizeName = "Purse";
	FVector From = FVector::ZeroVector;
	FVector To = FVector::ZeroVector;
	float PullRadius = 20.f;
	float MaxSeconds = 12.f;
	float StartScale = 1.f;
	int32 FlyStartFrame = 0;
	bool bHunters = false;
	bool bFromMerged = false;
	EBagTwist Twist = EBagTwist::None;
	float TwistValue = 0.f;
	/** Called when the bag is completely finished (final burst or timeout) so its owner starts the next cooldown. */
	TFunction<void()> OnDone;
};

/**
 * All active handbags, held-bag previews, burst animations, and snapping false teeth for the current round.
 * Lives outside individual towers so a bag already on the ground survives if its owner is knocked out,
 * and cleans up completely on restart, sell, move, or merge.
 */
struct FHandbags
{
	/** One step of the fight: advances flying bags, ground timers, bursts, and teeth. */
	static void Advance(ARoundGame& Round, float Dt);
	/** Draws held bags, flying/ground/bursting bags, and false teeth between Props.Begin() and Props.End(). */
	static void Draw(ARoundGame& Round, FPropArt& Art, float Dt);
	/** Clears everything on round restart. */
	static void Clear(ARoundGame& Round);
	/** Cleans up held preview (and optionally active bags) when a tower is destroyed, sold, moved, or merged. */
	static void ForgetOwner(ARoundGame& Round, const ATowerActor* Owner, bool bRemoveBags);

	/** Launches a thrown handbag. Returns its positive bag id, or 0 on failure. */
	static int32 Launch(ARoundGame& Round, FBagSpec Spec);
	/** True while Owner has a flying or ground bag still in play. */
	static bool HasActiveBag(const ARoundGame& Round, const ATowerActor* Owner);
	/** True while any bag is flying or lying on the map. */
	static bool AnyBag(const ARoundGame& Round);
	/** True when Spot is within MinDistanceCm of any active bag's landing spot. */
	static bool TooCloseToBag(const ARoundGame& Round, const FVector2f& Spot, float MinDistanceCm = 4000.f);

	/**
	 * Finds a valid landing spot for a bag near Want: walkable ground, dry (above sea, flood, storm tide, and dam lake),
	 * not on a roof, >= 25 m from tank, >= 10 m from tower, >= 40 m from any other bag.
	 * Searches outward up to 6 m if Want itself is bad.
	 */
	static bool FindLandingSpot(ARoundGame& Round, const FVector2f& FromTower, const FVector2f& Want, float NearZ, FVector& OutSpot);

	/** If Owner has a bag currently lying on the ground, fills its ground age, position, and id. */
	static bool GroundBagOf(const ARoundGame& Round, const ATowerActor* Owner, float& OutAge, FVector& OutAt, int32& OutBagId);
	/** Bursts every remaining layer of BagId at once (used by Blockbuster rocket landing) and lets the teeth fly out. */
	static bool BurstAllAtOnce(ARoundGame& Round, int32 BagId);

	/** Spawns cosmetic snapping false teeth that chase fleeing surfers (used by World Premiere). */
	static void SpawnShowTeeth(ARoundGame& Round, const FVector& At, const FVector2f& Dir, float Seconds);

	/** Registers a bag currently held in Big Phony's hand or a merged tower's bag spot for this frame. */
	static void RegisterHeld(ARoundGame& Round, const ATowerActor* Owner, FName BagName, const FTransform& WorldAt, float ClipTime, FName ClipOverride = NAME_None);
	static void ClearHeld(ARoundGame& Round, const ATowerActor* Owner);

	/** Picks Purse (0-2), HandbagSmall (3-4), or HandbagBig (5-6) from data/handbags.csv, respecting FPhony::WhichBag. */
	static FName BagForTier(int32 TopTier, bool bForceBig = false);

	/** RoundSave support: saves/restores active bags and which surfers are fighting over them (by surfer Id, never raw pointers). */
	static void Save(const ARoundGame& Round, FJsonObject& Out, const TMap<const ATowerActor*, int32>& TowerIds, const TMap<int32, int32>& SurferIds);
	static void Load(ARoundGame& Round, const FJsonObject& In, const TArray<ATowerActor*>& TowersById, const TArray<int32>& SurferIdsBySlot);
};
