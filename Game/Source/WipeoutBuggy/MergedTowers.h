#pragma once

#include "CoreMinimal.h"
#include "MergedArt.h"
#include "TowerAct.h"

struct FDataTableFile;
struct FTowerInfo;

/** One merged tower: its line in data/merged_towers.csv, which says what it does, and the one in data/merged_looks.csv, which says how it looks doing it. */
struct FMergeInfo
{
	FName Name, From[2];
	FString DisplayName, What;
	/** Seconds between attacks, reach in cm, damage, seconds they stand still, metres they fly back, and how much boost the car gets. */
	float Every = 8.f, Radius = 0.f, Damage = 0.f, HoldSeconds = 0.f, PushBack = 0.f, BoostFill = 0.f;
	/** Big Phony merged handbag twists from data/merged_towers.csv (metres, metres, seconds, damage). */
	float BagReach = 0.f, BagPush = 0.f, BagSlowSeconds = 0.f, BagShock = 0.f;
	bool bWholeRoad = false, bOnlyWet = false, bWet = false, bLures = false, bReady = false;

	/** Its sounds in SoundBoard.cpp start with this: SlushieAttack, SlushieKnocked, SlushieCaught and so on. */
	FString Sound;
	/** Where the two towers stand in the model and how wide the way through the middle is, in cm. */
	float Place[2] = { -900.f, 900.f }, Gate = 0.f;
	/** For merges with Kicker's ramp: how big it is next to her own. Her legs and tail grow with it. */
	float Ramp = 1.f;
	/** Seconds into the attack until it hits, how fast that runs through the crowd in cm/s (0 is everybody at once), and how far it turns to aim, in degrees. */
	float HitSecond = 1.f, Speed = 0.f, Turn = 0.f;
	/** Seconds they are stuck before it hurts, so the player sees them stuck. 0 hurts at once, like bosses always. */
	float HurtAfter = 0.f;
	bool bFrozen = false;
	/** What surfers do while they are caught, and what big ones do. Both are names from ESurferClip. */
	ESurferClip Clip = ESurferClip::Hit, BigClip = ESurferClip::Hit;
};

/** What the F1 menu can change about all merged towers. */
struct FMerged
{
	/** In percent of the numbers in data/merged_towers.csv. */
	static inline float Damage = 100.f, Pause = 100.f, Hold = 100.f;
	/** How fast the hit runs through the crowd, in percent. */
	static inline float Speed = 100.f;
	/** It waits until it can hit so many. */
	static inline int32 Least = 5;
	/** How many get the full show: a ride, a snowman, a cone. Everybody else is hit just as hard. */
	static inline int32 Show = 10;
	/** Merging in every round and as often as you like, and without paying. Usually that's only for endless mode. */
	static inline bool bAnyRound = false, bFree = false;
	/** In how many of 100 normal rounds one pair can merge. Below 0 the rule MergeChance counts. */
	static inline float RoundChance = -1.f;
	/** What a merge costs in a normal round, in XP. Below 0 the rule MergeRoundXp counts. */
	static inline float RoundXp = -1.f;
	/** No fast flashing: lamps glow evenly and there are fewer bolts. */
	static inline bool bCalm = false;
	/** Go With the Flow: how big the whirlpool is and how fast they drift to the middle, in percent, and whether they get rubber rings and cucumber. */
	static inline float Pool = 100.f, Inwards = 100.f;
	static inline bool bRings = true;
	/** Good Coach, Bad Coach: her score from 6 to 10, or 0 to let the jump decide, and how many seconds the crowd has no idea where to run. */
	static inline int32 Score = 0;
	static inline float Hesitate = 0.5f;
	/** Everybody does what art/merged-towers and art/big-enemy-moves made for them. Off, they do what the table says, as before. */
	static inline bool bOwnMoves = true;
	/** Whether a boss stops for its joke: 0 never, 1 once per tower, 2 every time it's hit. */
	static inline int32 Bosses = 1;
	/** How big their snow globes and foam hats are, in percent of what fits them. */
	static inline float Globe = 100.f, Foam = 100.f;
	/** Bad Hair Day: static arcs leaping out of each clump zap, and how far they reach in metres. */
	static inline int32 HairArcs = 8;
	static inline float HairArcReach = 18.f;
	/** Snow Globe: frost-shatter damage (percent of hit) and radius (metres) when globes pop or riders land. */
	static inline float GlobeShatter = 45.f, GlobeShatterRadius = 8.f;
	/** Slushie Machine: Brain Freeze max-health drain (% per second while wading in the blue slush) and armor wash-off. */
	static inline float SlushDrain = 10.f;
	static inline bool bSlushWash = true;
};

/** Two finished towers side by side become one. Follows merge() and runMerged() in sim/more-towers.mjs. */
namespace MergedTowers
{
	/** What these two would become, whichever way round. */
	TOptional<FMergeInfo> Of(FName One, FName Two);
	TOptional<FMergeInfo> Info(FName Merged);
	TArray<FName> Names();
	/** Called by FGameData::Load(), so a merged tower has a name, a price for repairs and health like any other. */
	void AddTo(const FDataTableFile& Table, TMap<FName, FTowerInfo>& Towers);

	bool IsMerged(const ATowerActor& Tower);
	/** The merged tower this one is a part of. */
	ATowerActor* Whole(const ARoundGame& Round, const ATowerActor& Part);
	/** The finished neighbour this one can merge with right now. Nothing about XP. */
	ATowerActor* Partner(const ARoundGame& Round, const ATowerActor& Tower, FMergeInfo* Becomes = nullptr);
	int32 Price(const ARoundGame& Round);
	/** In how many of 100 normal rounds one pair can merge: the F1 menu's number, or the rule's. */
	float Chance();
	/** What a merge costs in a normal round. Endless mode has its own price, MergeXp. */
	int32 RoundPrice();
	/** This normal round is one of those. It goes by the round's own seed, so it stays the same when the round is saved, and nobody else's dice change. */
	bool IsLucky(const ARoundGame& Round);
	bool AllowedThisRound(const ARoundGame& Round);
	/** Early connection on the building map. Buying still checks the finished pair. */
	bool GrowingPair(const ARoundGame& Round, const ATowerActor& One, const ATowerActor& Two, bool bAllLevels = false);
	const ATowerActor* PreviewPair(const ARoundGame& Round, const ATowerActor& Tower, FMergeInfo& Recipe);
	/** Whether the build screen should offer it: in endless mode, or once in a lucky normal round, and only when the merge is Ready in the data. */
	bool Offered(const ARoundGame& Round, const ATowerActor& Tower, ATowerActor*& Other, FMergeInfo& Becomes);
	/** A linked pair, even before either half reaches tier six. Empty when there's no recipe here. */
	FString Hint(const ARoundGame& Round, const ATowerActor& Tower);
	/** The player pays for it. */
	bool Buy(ARoundGame& Round, ATowerActor& Tower);
	/** Does it. The two towers stay in the round and keep their power, XP and upgrades. The new one stands on top of them. */
	ATowerActor* Merge(ARoundGame& Round, ATowerActor& One, ATowerActor& Two, bool bRestoring = false);
	/** Takes the merged tower away. If the two are still there, they show up again. */
	void Split(ARoundGame& Round, ATowerActor& Merged);
}

/**
 * What all merged towers share: one health for both, the big model, the attack, and what it does to a crowd. All the numbers come from the data, so a new merge is
 * a line in each of the two files, its model in MODELS in Tools/bake_merged.py, and its sounds. It gets a class of its own only when it does something nobody else does.
 * Then it needs a line in MakeMerged() too.
 */
class FMergedAct : public FTowerAct
{
public:
	FMergedAct(ATowerActor& InTower, const FMergeInfo& InMerge) : FTowerAct(InTower), Merge(InMerge) {}

	/** Once, right after it was built. */
	void Join(ATowerActor& One, ATowerActor& Two);
	bool HasPart(const ATowerActor& Tower) const { return Halves[0].Get() == &Tower || Halves[1].Get() == &Tower; }
	ATowerActor* Part(int32 i) const { return Halves[i].Get(); }
	/** Where this half stands when it isn't merged. */
	const FTransform& HomeOf(const ATowerActor& Half) const { return Home[Halves[1].Get() == &Half ? 1 : 0]; }
	/** Starts the attack now, even when nobody is there. */
	void Attack();
	bool IsAttacking() const { return AttackAt >= 0.f; }
	float AttackTime() const { return AttackAt; }
	int32 AttackCount() const { return Attacks; }
	int32 OwnHits() const { return Struck; }
	float OwnDamage() const { return Dealt; }
	/** World transform of the merged tower's "bag" spot, for Big Phony's merged handbag throws. */
	bool MergedBagSpot(FTransform& Out) const;
	FName CurrentClip() const { return Play.Clip; }
	void StartClip(FName Clip, float Rate = 1.f, float From = 0.f) { Play.Start(Clip, Rate, From); }
	ATowerActor& OwnerTower() const { return T; }
	ARoundGame& OwnerRound() const { return R; }
	/** Where the car starts to drive through the middle, for the F1 menu. False when there is no way through. */
	bool Way(FVector& Start, FVector& Heading) const;
	/** For the F1 menu: any of its movements, and what it does on the road, right here. Only the two with Max Volume do something there. */
	void TryClip(FName Clip);
	virtual void TryHere(const FVector& At) {}

	virtual void End() override;
	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override;
	virtual bool NeedsRange() const override { return false; }
	virtual void KnockedOut(bool bOut) override;
	virtual void SetSeen(float InSeen) override { TowerSeen = InSeen; }
	virtual bool InWay(const FVector& From, const FVector& To, float Thick) const override;
	virtual void MeetCar(float Dt, ABuggyPawn& Car) override;

	const FMergeInfo Merge;

protected:
	virtual void Shape(float Dt) override;
	virtual bool KeepShapeWhenOffscreen() const override { return HasActiveShow(); }
	virtual void OffscreenShape(float Dt) override;
	virtual double CullRadiusCm() const override { return 3200.0; }
	/** True while this merged tower has active road props (slush, snowmen, brush, globes, etc.) that may be visible even if the tower itself is off-screen. */
	virtual bool HasActiveShow() const { return false; }

	// ---- for the ones with a show of their own
	virtual TArray<FSurfer*> Targets();
	virtual void Started(const TArray<FSurfer*>& Them) {}
	/** Every step of the attack. Was and Is are seconds into it, so Passed(1.5f, Was, Is) is true once. */
	virtual void Step(float Was, float Is, float Dt) {}
	/** The moment it hits. The usual way: everybody gets it as soon as it reaches them. */
	virtual void Blow(const TArray<FSurfer*>& Them);
	/** It reaches one of them. */
	virtual void Strike(FSurfer& S);
	/** Every step, also between attacks. */
	virtual void Always(float Dt) {}
	/** Draws whatever belongs to it, with Art.Put(). */
	virtual void Show(float Dt) {}
	/** Knocked out or taken away: whatever it was doing ends here. */
	virtual void Stopped() {}

	static bool Passed(float At, float Was, float Is) { return Was < At && Is >= At; }
	FSurfer* Someone(int32 Id) const { return C->Find(Id); }
	/** One of its two towers did it, so both earn XP from it. */
	FDamageFrom Either();
	/** Everything the data says a hit does, for this share of the damage. */
	void Hit(FSurfer& S, float Share = 1.f);
	/** Only the damage. */
	void Harm(FSurfer& S, float Share = 1.f)
	{
		const float Done = C->Hurt(S, Merge.Damage * Share * FMerged::Damage / 100.f, Either());
		if (Done > 0.f) { Dealt += Done; ++Struck; }
	}
	/** The speed that takes them so many metres back towards the beach. Heavy ones fly less far, and Back is how far. */
	FVector BackSpeed(const FSurfer& S, float Metres, float& Back) const;
	void ThrowBack(FSurfer& S, float Metres);
	/** Later: this one is hit in so many seconds. */
	void HitLater(const FSurfer& S, float In) { double& At = Due.FindOrAdd(S.Id, C->Clock() + In); At = FMath::Min(At, C->Clock() + In); }
	virtual ESurferClip ClipFor(const FSurfer& S) const { return Light(S) ? Merge.Clip : Merge.BigClip; }
	/** What a boss stops for when it's hit. Num is nothing. */
	virtual ESurferClip BossClip() const { return ESurferClip::Num; }
	/** This one has a move of its own and may use it. */
	bool Own(const FSurfer& S, ESurferClip Clip) const { return FMerged::bOwnMoves && C->Has(S, Clip); }
	/** Somebody with a surfer's body, so with all the surfers' moves too. */
	bool Usual(const FSurfer& S) const { return C->Has(S, ESurferClip::SlushStuck); }
	/** On the own feet, or in the air by its own will. */
	static bool Stands(const FSurfer& S) { return ACrowd::IsWalking(S) || S.Mood == ESurferMood::Chase || S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower || S.Mood == ESurferMood::Gather; }
	/** Somebody who is stuck slides to exactly this place within a moment, and comes down if it flies. */
	void Place(FSurfer& S, const FVector2f& To, float Yaw);
	float HoldFor() const { return Merge.HoldSeconds * FMerged::Hold / 100.f; }

	/** Like the tornado of the weapons: somebody hangs on a named place of the model for a while, then flies off. */
	struct FRide { int32 Id = INDEX_NONE; FName Spot; float From = 0.f, Until = 0.f; bool bOn = false; FVector Start = FVector::ZeroVector; };
	/** Up to so many light ones, the closest first. Takes them out of Them. */
	void PickRiders(TArray<FSurfer*>& Them, const TCHAR* Spots, int32 Most, TFunctionRef<void(int32, FRide&)> When);
	virtual bool CanRide(const FSurfer& S) const { return Light(S) && !S.Info->bFlies; }
	virtual ESurferClip RideClip(const FSurfer& S) const { return Merge.Clip; }
	/** What they do in the air after a ride. */
	virtual ESurferClip FlyClip(const FSurfer& S) const { return ESurferClip::Dropped; }
	void MoveRides(float Is, float Dt);
	void DropRiders();
	virtual void RideEnds(FSurfer& S, const FVector& Speed);
	TArray<FRide> Rides;

	/** Makes them come closer while the attack winds up. With Own, some keep a distance of their own and do OwnClip there, see FAttraction. The others do There, and get there with Go, which is made for so many cm a second. */
	void Lure(const FVector& To, float Seconds, float Ring, TFunction<float(const FSurfer&)> Own = {}, ESurferClip OwnClip = ESurferClip::Cheer, ESurferClip There = ESurferClip::Cheer, ESurferClip Go = ESurferClip::Run, float GoStride = 400.f);
	/** Only these stop where they are and look at it. They do Clip until LureDoes() says something else. */
	void Enchant(const TArray<FSurfer*>& Them, const FVector& By, float Seconds, ESurferClip Clip);
	void LureDoes(ESurferClip OwnClip);

	void Say(const TCHAR* What, const FVector& From, float Volume = 1.f, float Pitch = 1.f);
	/** A sound that goes on as long as this is called every frame, for example from Show(). The same as what the weapons do. */
	void Hum(FName Sound, const FVector& From, float Volume = 1.f);
	/** Close enough to the car to be worth a sound or a detail. */
	bool Near(const FVector& That, float Within = 6000.f) const;
	void PlayClip(FName Clip, float Rate = 1.f, float From = 0.f) { Play.Start(Clip, Rate, From); }
	/** A place on the model in the world. Without the model it's somewhere on the tower. */
	FVector Where(FName Name) const;
	FVector OnGround(const FVector2f& P, float FromZ) const { return FVector(P.X, P.Y, C->Ground(P, FromZ)); }
	FVector2f Flat() const;

	FMergedArt Art;
	bool bArt = false;
	FMergedPlay Play;
	/** Seconds into the attack, or -1. */
	float AttackAt = -1.f;
	/** Where it aims, in degrees, and whether it may move right now. */
	float Aim = 0.f, WantAim = 0.f;
	bool bAimFree = true;
	/** The movement goes round and round until this is off again. */
	bool bGoesRound = false;
	/** The road it attacks, for the ones that take a whole road, and where that road passes it. */
	int32 Road = 0;
	float RoadAt = 0.f;

private:
	bool Together();
	void ShareHealth();
	void SyncMergedStatus();
	void Settle();
	void StrikeDue();
	void MovePlaced();
	void Hide(bool bOn);
	TWeakObjectPtr<ATowerActor> Halves[2];
	FTransform Home[2];
	TWeakObjectPtr<UStaticMeshComponent> Solid;
	FMergedMemo Memo;
	/** Who gets it when, and who is stuck already and gets hurt when. */
	TMap<int32, double> Due, Hurts;
	struct FPlaced { int32 Id; FVector2f From, To; float YawFrom, Yaw, Lift; double Began; };
	TArray<FPlaced> Placed;
	/** Bosses that have stopped for this tower already. */
	TSet<int32> Joined;
	int32 Attraction = 0;
	bool bLeaving = false, bFlushed = false, bHushed = false;
	/** The tiers of both when their shapes were last put in order. */
	int32 SettledAt = -1, Attacks = 0, Struck = 0;
	/** Of the tower alone. What it sends out stays solid. */
	float TowerSeen = 1.f;
	float IdleWas = 0.f, SyncedHealth = -1.f, Dealt = 0.f, PlayAdvanced = 0.f;
};

/** For FTowerAct::For(). None for every other tower. */
TSharedPtr<FTowerAct> MakeMerged(ATowerActor& Tower);
