#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TowerActor.generated.h"

class ARoundGame;
class FTowerAct;
class FTowerPart;
class UStaticMeshComponent;
struct FSurfer;
struct FTowerInfo;
struct FTowerSite;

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
	void Animate(float Dt, bool bPaused);

	bool CanUpgrade(int32 Path) const;
	int32 Price(int32 Path) const;
	void Upgrade(int32 Path);
	/** XP from its own fighting. */
	void Feed(float Xp);
	/** A full bar becomes a free upgrade. What's left over, and what it earns while that one waits, counts for the next. */
	void FillBar();
	float BarSize() const;
	bool Every(FName Key, float Seconds);
	/** The foghorn: shoots again at once, and everything it does now and then comes so much earlier. */
	void Hurry(float Seconds) { Cooldown = 0.f; for (TPair<FName, double>& K : Timers) K.Value -= Seconds; }
	/** A bolt of lightning that lasts a moment. */
	void Zap(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Seconds);
	void HurtTower(float Damage);
	void Repair();
	bool IsKnockedOut() const { return bOut; }
	/** Loaded right away. After that shot it reloads as usual. */
	void FireNow() { Cooldown = 0.f; }
	/** Where its shots come from: the tower itself, or another one while the Storm grid lets it shoot from there. */
	FVector Stand() const { return (Exit ? Exit : this)->GetActorLocation(); }

	float Stat(FName Name, float Or = 0.f) const { const float* V = Stats.Find(Name); return V ? *V : Or; }
	float Range() const { return Stat("Range") * 100.f * Reach; }
	/** Help from towers nearby: how much farther this one reaches and how much faster it fires. */
	float Reach = 1.f, Rate = 1.f;
	/** True once per wave after the Mega Battery has let go. */
	bool bReleased = false;
	float Charge = 0.f;
	TMap<FName, float> StatsWith(int32 Path) const;

	/** Shows the finished shape of these tiers, for previews. */
	void ShowTiers(int32 A, int32 B);
	void SetGhost(bool bGhost, bool bAllowed);

	const FTowerInfo* Info = nullptr;
	const FTowerSite* Site = nullptr;
	int32 Index = INDEX_NONE;
	int32 Tier[2] = { 0, 0 };
	float Bar = 0.f, Earned = 0.f, EarnedAtWaveStart = 0.f, EarnedLastWave = 0.f;
	bool bFree = false;
	float Health = 100.f, MaxHealth = 100.f;
	float ParkTime = 0.f;

	// ---- for the towers with a character of their own, in TowerAct.h
	FTowerAct* Character() const { return Act.Get(); }
	ARoundGame* Game() const { return Round; }
	/** Keeps something a character made for as long as the tower stands. */
	void Keep(USceneComponent* C) { Parts.Add(C); }
	void Forget(USceneComponent* C) { Parts.Remove(C); }
	/** Around everything it has, also what doesn't show right now. */
	FBox ModelBox() const;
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
		TSharedPtr<FTowerPart> Part;
		/** Tiers this part shows at, as path A times ten plus path B. Empty for towers whose modules decide. */
		TArray<int32> When;
		/** Shows at the tower's tiers, or holds something that does. The others don't have to turn. */
		bool bSeen = true;
	};
	TArray<FPiece> Pieces;

private:
	void Pose(float Dt, bool bPaused);
	/** The same parts once more, in one list for FTowerPart::Draw(). */
	TArray<TSharedPtr<FTowerPart>> Drawn;
	void LoadPieces();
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
	/** Reused target lists so range and beam queries don't allocate a fresh array every step. */
	TArray<FSurfer*> Targets, BeamHits;
	FSurfer* Locked() const;
	void Line(const FSurfer& To, float Length, float Width, TArray<FSurfer*>& Out) const;
	void AimAt(const FVector& P);
	FVector Muzzle() const;
	bool Clear(float Dt);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
	UPROPERTY() TObjectPtr<class UCapsuleComponent> Block;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Under;
	/** Where it was built. The actor itself may lean, or stand inside a merged tower. */
	FTransform Foot;
	bool bBaseHidden = false;
	TSharedPtr<FTowerAct> Act;
	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Solids;
	int32 YawPiece = INDEX_NONE, PitchPiece = INDEX_NONE, HeavePiece = INDEX_NONE;
	TMap<FName, float> Stats;
	TMap<FName, double> Timers;
	float Ramp = 1.f, Kick = 0.f, Squash = 1.f, OutTime = 0.f;
	int32 LockId = INDEX_NONE;
	bool bOut = false;
	/** Only set while it shoots, see FPluggedIn. Lump is how long the shot has been in the wool, below 0 when there is none. */
	const ATowerActor* Exit = nullptr;
	float Lump = -1.f;
	FVector AimPoint = FVector::ZeroVector;
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f;
	bool bGhostLook = false;
};
