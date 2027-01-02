#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TowerActor.generated.h"

class ARoundGame;
class FTowerAct;
class UStaticMesh;
class UStaticMeshComponent;
struct FSurfer;
struct FTowerInfo;
struct FTowerSite;
struct FTowerView;

/** One built tower: its shots, its own XP bar, its health, and a model that changes with every upgrade. */
UCLASS()
class ATowerActor : public AActor
{
	GENERATED_BODY()

public:
	ATowerActor();

	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Build(ARoundGame* InRound, FName Type, const FTowerSite* InSite, int32 InIndex);
	/** One step of fighting. Follows sim/game.mjs, so balance results carry over. */
	void Think(float Dt);
	/** Aiming, spinning parts and squash. Runs while paused too. */
	void Animate(float Dt, bool bPaused, const FTowerView* View = nullptr);

	bool CanUpgrade(int32 Path) const { return CanReach(Path, Tier[Path] + 1); }
	/** Can this path still get that far, one step after the other? */
	bool CanReach(int32 Path, int32 Goal) const;
	/** What the next step on this path costs. Fixed for each tier, whoever pays it. */
	int32 Price(int32 Path) const;
	/** The part of that price the tower hasn't saved yet. The player pays it. */
	int32 Missing(int32 Path) const;
	/** For the F1 menu: another price for a tier, for all towers. Below 0 is the one from the table. */
	static inline float TierPrice[6] = { -1.f, -1.f, -1.f, -1.f, -1.f, -1.f };
	void Upgrade(int32 Path);
	/** Reads its numbers again, with the upgrades it has. */
	void TakeNumbers();
	/** XP from its own fighting. It saves all of it, for any upgrade. */
	void Feed(float Xp);
	/** The path of the next step: towards its goal, or else on the longer path as long as that one goes on. INDEX_NONE when nothing is left to buy. */
	int32 NextPath() const;
	/** Jumping sparks with One huge bolt changes only the flash, never the hit. */
	static inline bool bWideFlash = true;
	FString UpgradeText(int32 Path, int32 Level) const;
	/** The price of that step, so Bar / BarSize() is how far its savings are. 0 when nothing is left to buy. */
	float BarSize() const;
	/** The upgrade it works towards by itself, see ARoundGame::TowersBuy(). */
	bool HasGoal() const { return Goals[0] || Goals[1]; }
	/** Next reachable goal step, cheapest first. The two paths share a single bar. */
	int32 GoalPath() const;
	/** A new main path caps the other goal at the last reachable side tier. */
	void SetGoal(int32 Path, int32 Goal);
	void DropGoal() { Goals[0] = Goals[1] = 0; }
	void CheckGoals();
	/** Something waits here for the player: a free upgrade, or savings for the next step without a goal to spend them on. */
	bool IsReady() const;
	bool Every(FName Key, float Seconds);
	/** When it may do everything next, from the tower whose place it takes. So nothing is ready sooner because a tower was moved. */
	void KeepClocks(const ATowerActor& From) { Timers = From.Timers; Cooldown = From.Cooldown; Charge = From.Charge; bReleased = From.bReleased; }
	/** The foghorn: shoots again at once, and everything it does now and then comes so much earlier. */
	void Hurry(float Seconds) { Cooldown = 0.f; for (TPair<FName, double>& K : Timers) K.Value -= Seconds; }
	/** A bolt of lightning that lasts a moment. */
	void Zap(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Seconds);
	void HurtTower(float Damage);
	void Repair();
	/** It does nothing and nobody attacks it: knocked out, or on the tow truck's hook. */
	bool IsKnockedOut() const { return bOut || bTowed; }
	/** Really knocked out, so somebody can repair it. */
	bool IsBroken() const { return bOut; }
	/** On the tow truck's hook, see TowTower.h. Its square is still its own, but nothing of it stands there. For good: FTow puts a new one in its place. */
	bool bTowed = false;
	void Tow();
	/** Loaded right away. After that shot it reloads as usual. */
	void FireNow() { Cooldown = 0.f; bRangeSleeping = false; CachedTargetIds.Reset(); }
	/** Where its shots come from: the tower itself, or another one while the Storm grid lets it shoot from there. */
	FVector Stand() const { return (Exit ? Exit : this)->GetActorLocation(); }

	float Stat(FName Name, float Or = 0.f) const { const float* V = Stats.Find(Name); return V ? *V : Or; }
	float Range() const { return CachedRangeBase * Reach; }
	/** Help from towers nearby: how much farther this one reaches and how much faster it fires. */
	float Reach = 1.f, Rate = 1.f;
	/** True once per wave after the Mega Battery has let go. */
	bool bReleased = false;
	float Charge = 0.f;
	bool bBeamOn = false;
	float BeamTone() const { return 1.f + .25f * (Ramp - 1.f) / FMath::Max(.01f, Stat("BeamMostRamp") - 1.f); }
	FVector RainAt = FVector::ZeroVector;
	double RainUntil = 0.;
	TMap<FName, float> StatsWith(int32 Path) const;

	/** Shows the finished shape of these tiers, for previews. */
	void ShowTiers(int32 A, int32 B);
	void SetGhost(bool bGhost, bool bAllowed);

	const FTowerInfo* Info = nullptr;
	const FTowerSite* Site = nullptr;
	int32 Index = INDEX_NONE;
	/** The special squares it gets something from, one bit for each kind, see TowerSquares.h. LinkTowers() sets them. A merged pair can have two. */
	uint8 Squares = 0;
	int32 Tier[2] = { 0, 0 };
	/** Bar is what it has saved. */
	int32 PlacedIn = 0;
	float Bar = 0.f, Earned = 0.f, EarnedAtWaveStart = 0.f, EarnedLastWave = 0.f;
	/** One upgrade of any size for nothing: from the crown, from Clamantha, or from a round saved before towers had savings. */
	bool bFree = false;
	int32 Goals[2] = {};
	/** Is there still something to save for? And does the player know that it has saved enough? */
	bool bSaves = true, bToldReady = false;
	float Health = 100.f, MaxHealth = 100.f;
	float ParkTime = 0.f;

	// ---- for the towers with a character of their own, in TowerAct.h
	FTowerAct* Character() const { return Act.Get(); }
	ARoundGame* Game() const { return Round; }
	/** Keeps something a character made for as long as the tower stands. */
	void Keep(USceneComponent* C) { Parts.Add(C); }
	/** Puts something down to the ground under it on a slope, or changes what's there. See TowerBase.h. */
	void SetBase();
	/** Only for a preview: to another place, with its base. Yes when it got a new part that still needs the preview's color. */
	bool MoveTo(const FTransform& To);
	/** The halves of a merged tower that stands on a wide one don't show theirs. */
	void HideBase(bool bHide) { if (bBaseHidden != bHide) { bBaseHidden = bHide; SetBase(); } }
	/** Only for a merged tower on a slope, set before Build(): how far the ground falls under it, in cm. */
	float WideDrop = 0.f;
	/** Switches one of the shapes that stop the car. Up lifts it, in cm. */
	void SetSolid(FName Name, bool bOn, float Up = 0.f);
	/** How close attackers come to its middle, in cm. */
	float Girth() const;
	/** The simple round body, in cm. 0 lets cars through. */
	void SetBlock(float Radius);
	FSurfer* First(const TArray<FSurfer*>& From) const;
	FSurfer* Strongest(const TArray<FSurfer*>& From) const;
	int32 BusiestRoad(float Within) const;
	float Cooldown = 0.f;
	FRandomStream Dice;
	struct FPiece
	{
		FName Name, Module;
		int32 Parent = INDEX_NONE;
		FVector Pivot = FVector::ZeroVector;
		FVector SpinAxis = FVector::ZeroVector, Size = FVector::OneVector;
		FQuat Rest = FQuat::Identity;
		float SpinSpeed = 0.f;
		/** Loaded static mesh for this piece (null for empty pivot joints). */
		TObjectPtr<UStaticMesh> Mesh;
		/** Only created for ghost preview towers (Index == INDEX_NONE). Null for standing instanced towers. */
		TObjectPtr<USceneComponent> Part;
		/** Bitmask of visible tiers: bit (A * 7 + B) is set when shown at tier (A, B). */
		uint64 WhenMask = 0;
		bool bUsesWhen = false;
		/** Shows at the tower's current tiers (before dynamic move overrides). */
		bool bTierSeen = true;
		/** Currently visible on screen. */
		bool bSeen = true;
		/** Visible, or holds a visible descendant so its transform must be computed. */
		bool bNeeded = true;
		/** Whether this piece's WorldPose was computed on the previous Act pass. */
		bool bWasNeeded = false;
		/** Current local transform (parent space) and computed world transform. */
		FTransform LocalPose = FTransform::Identity;
		FTransform WorldPose = FTransform::Identity;
		/** Handle into ARoundGame's shared FTowerArt (INDEX_NONE when hidden, empty joint, or ghost). */
		int32 ArtHandle = INDEX_NONE;
	};
	TArray<FPiece> Pieces;

	// ---- instanced visual accessors for FTowerAct, MergedTowers, MaxAct, Endless, etc.
	FTransform PieceWorldTransform(int32 PieceIdx) const;
	FVector PieceLocalLocation(int32 PieceIdx) const;
	bool IsPieceVisible(int32 PieceIdx) const;
	/** Sets a piece's local offset/scale directly (also updates immediately while paused). */
	void SetPieceBase(int32 PieceIdx, const FVector& InLoc, const FVector& InScale = FVector::OneVector);
	/** Hides or shows this tower's pieces (used when merging/splitting towers). */
	void SetVisualHidden(bool bHide);
	bool IsVisualHidden() const { return bVisualHidden; }
	bool IsInstanced() const { return bInstanced; }
	bool IsMergedTower() const { return bIsMerged; }
	bool IsSquashing() const { return Squash < 1.f; }
	bool IsVisualDirty() const { return bVisualDirty; }
	bool IsVisualCulled() const;
	FTransform VisualRootTransform() const;
	/** 1, or smaller while the tower stands right in front of the camera, see InTheWay.h. Only what you see: it reaches and hits as always. */
	float ViewSize = 1.f;
	/** 1, or less while it is see-through because it stands between the camera and the car. */
	float ViewSeen = 1.f;
	/** Shows it like that, with all of its parts. False while some of them have to stay as they are, because the graphics card isn't ready. Ask in every picture, because an upgrade brings new parts. */
	bool CanFade() const;
	bool ShowSeen(float Seen);
	/** Gets a few of its parts ready for that. True once all are. */
	bool WarmSeen(int32& Next);
	/** The sum of its tiers when that was last begun. */
	int32 WarmedAt = 0;
	double VisibleTopZ() const;
	void SyncTierVisuals();
	void ApplyActPoses(const TArray<FTransform>& InPoses, const TArray<bool>& InShown, TArray<bool>& InOutNeeded, bool bEmitVelocity = true);
	void UpdateLodFromDistance(double DistCm, double LodDistScale = 1.0);
	/** Switches between shared instanced groups and per-piece components live (F1 > Speed test). */
	void SetGrouped(bool bGroup);
	/** Syncs standing tower base visuals between shared FTowerArt instancing and per-tower Under component. */
	void SyncBaseVisual();
	/** The models of every upgrade of one kind of tower. */
	static void ArtOf(FName Tower, TArray<FString>& Out);
	/** Looks again for a joined mesh, after they were switched on or off live. */
	void RefreshSkin() { if (bInstanced && !Pieces.IsEmpty()) { ReleaseArtHandles(); SyncTierVisuals(); } }
	bool IsUsingSkin() const { return SkinRow != INDEX_NONE; }

private:
	friend struct FBuildUndo;
	friend class FRoundSave;
	void LoadPieces();
	void CacheStats();
	bool TimerDue(FName Key) const;
	void PlugIn(float Dt, TArray<FSurfer*>& InRange);
	void ThinkCannon(float Dt, TArray<FSurfer*>& InRange);
	void ThinkFreezer(float Dt, TArray<FSurfer*>& InRange);
	// StormTowers.cpp
	void ThinkFan(float Dt, TArray<FSurfer*>& InRange);
	void ThinkLightning(float Dt, TArray<FSurfer*>& InRange);
	void DrawGusts(float Dt);
	struct FGust { FVector From, To; float Time; };
	struct FBolt { FVector From, To; float Width, Seconds, Time; int32 Seed; FLinearColor Color; };
	TArray<FGust> Gusts;
	TArray<FBolt> Bolts;
	friend struct FTowerFlight;
	/** Reused target lists so range, beam, lightning, and shot-landing queries don't allocate fresh arrays every step. */
	TArray<FSurfer*> Targets, BeamHits, ScratchSurfers, ScratchRoadSurfers;
	TArray<int32> ScratchIds, ScratchRoads;
	TArray<FVector2f> ScratchPts;
	mutable TArray<float> ScratchRoadSums;
	/** Phone sleep: cached in-range surfer IDs + array-index hints between staggered 10 Hz grid refreshes. */
	struct FCachedTarget { int32 Id = INDEX_NONE; int32 Hint = INDEX_NONE; };
	TArray<FCachedTarget> CachedTargetIds;
	FSurfer* Locked() const;
	void Line(const FSurfer& To, float Length, float Width, TArray<FSurfer*>& Out) const;
	void AimAt(const FVector& P);
	FVector Muzzle() const;
	bool Clear(float Dt);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
	UPROPERTY() TArray<TObjectPtr<UStaticMesh>> PieceMeshes;
	UPROPERTY() TObjectPtr<class UCapsuleComponent> Block;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Under;
	/** Where it was built. The actor itself may lean, or stand inside a merged tower. */
	FTransform Foot;
	bool bBaseHidden = false;
	TSharedPtr<FTowerAct> Act;
	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Solids;
	int32 YawPiece = INDEX_NONE, PitchPiece = INDEX_NONE, HeavePiece = INDEX_NONE;
	TArray<int32> AimBranch, SpinBranch, SpinOnlyBranch;
	TMap<FName, float> Stats;
	TMap<FName, double> Timers;
	float Ramp = 1.f, Kick = 0.f, Squash = 1.f, OutTime = 0.f;
	int32 LockId = INDEX_NONE;
	bool bOut = false;
	/** Only set while it shoots, see FPluggedIn. Lump is how long the shot has been in the wool, below 0 when there is none. */
	const ATowerActor* Exit = nullptr;
	float Lump = -1.f;
	FVector AimPoint = FVector::ZeroVector;
	FVector CurrentScale = FVector::OneVector;
	FTransform LastRootTf = FTransform::Identity;
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f;
	float LastAimYaw = 1e9f, LastAimPitch = 1e9f, LastKick = -1.f, CoreSkipped = 0.f, CachedRangeBase = 0.f;
	int32 CurrentLod = 0;
	int32 BaseArtHandle = INDEX_NONE;
	bool bGhostLook = false, bInstanced = false, bIsMerged = false, bVisualHidden = false, bVisualDirty = true, bWasOut = false, bWasCulled = false;
	bool bHasContinuousRange = false, bHasBossFreeze = false, bHasFlood = false, bHasSnowman = false, bHasTornado = false, bHasIceAge = false, bRangeSleeping = false;
	mutable double CachedTopZ = -1e12;
	mutable bool bTopZValid = false;
	/** The parts, not the base: that one only changes in SetBase and SyncBaseVisual. */
	void ReleaseArtHandles();
	void ReleaseBaseHandle();
	/** Its row in the joined tower meshes (FTowerSkin), or none while it's drawn part by part. */
	int32 SkinRow = INDEX_NONE, SkinLod = 0;
	/** There is a joined mesh for it, but the graphics card isn't ready for it yet. */
	const void* SkinWaits = nullptr;
	/** Takes the joined mesh that fits what shows now, or none. */
	void PickSkin(class FTowerArt& Art);
	int32 AddArt(class FTowerArt& Art, int32 PieceIdx, const FTransform& At);
};
