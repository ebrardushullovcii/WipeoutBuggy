#pragma once

#include "CoreMinimal.h"
#include "Crowd.h"
#include "GameData.h"
#include "GhostReplay.h"
#include "GameFramework/Actor.h"
#include "Loadout.h"
#include "PropArt.h"
#include "WeaponCalm.h"
#include "Arsenal.generated.h"

class ABuggyPawn;
class AFxField;
class ARoundGame;
class FWeaponAct;

/** A weapon's numbers at the moment it fires, with every effect already in them. Lengths in cm. */
struct FShot
{
	const FWeaponInfo* Info = nullptr;
	const FWeaponLevelInfo* L = nullptr;
	int32 Count = 1, Bounces = 0;
	float Reach = 0, Radius = 0, Damage = 0, Seconds = 0;
	/** How big it looks. The radius says how far it hits. */
	float Look = 1;
	/** The weapon has learned its last trick. */
	bool bEvolved = false;
	FName Name() const { return Info ? Info->Name : NAME_None; }
};

/** How a hit throws somebody, and how they go down if it beats them. */
struct FBlow
{
	FVector Kick = FVector::ZeroVector;
	ESurferClip End = ESurferClip::Num;
	/** Pressed flat like a pancake instead of flying off. */
	bool bFlat = false;
	/** Doesn't jump to others with the Bounce effect. */
	bool bAlone = false;
	/** The most health this blow takes, after speed, effects and a critical hit. 0 is no limit. */
	float Most = 0.f;
};

/**
 * Everything the car fights with: fires the weapons by themselves, moves what they throw, and bolts their parts onto the car.
 * Numbers come from data/weapon_levels.csv. When more of something flies than data/README.md allows, the hits still count and only the picture is left out.
 */
UCLASS()
class AArsenal : public AActor
{
	GENERATED_BODY()

public:
	AArsenal();
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Setup(ARoundGame* InRound);
	/** Empties the car and starts over with this weapon alone. */
	void Start(FName StartingWeapon);
	static inline float BoostGainOverride = -1.f;
	static float RoundBoostGain() { return BoostGainOverride >= 0.f ? BoostGainOverride : FGameData::Get().Rule("RoundBoostGain"); }
	/** Seconds at good speed until an empty tank is full, 0 is never, and the share of a tank for each metre of a clean jump. Below 0 it's what the table says. */
	static inline float DriveRefillOverride = -1.f, JumpRefillOverride = -1.f;
	static float RoundDriveRefill() { return DriveRefillOverride >= 0.f ? DriveRefillOverride : FGameData::Get().Rule("RoundDriveRefill"); }
	static float RoundJumpRefill() { return JumpRefillOverride >= 0.f ? JumpRefillOverride : FGameData::Get().Rule("RoundJumpRefill"); }
	void RefreshBoost();
	/** Fires and moves everything. The round calls it, so pausing stops it. */
	void Advance(float Dt);
	/** Shows everything, also while paused. */
	void Draw(float Dt);
	/** Lightweight 120 Hz in-between smoothing for active weapon/prop pools. */
	void GlideBetween(float Share) { Props.GlideBetween(Share); }

	// ---- called by the round
	void CarLanded(float AirTime);
	void SurferBeaten(const FSurfer& S, const FDamageFrom& From);
	/** Wet socks, grudge, show-off, snacks, cactus hug, and the aerial with the charms. */
	class FCarEffects& Extras();
	/** All hits of the beach ball in this round, and how much bigger that made it. */
	int32 BallHits = 0;
	float BallSize() const { return 1.f + FMath::Min(BallGrowth * 0.01f * (BallHits / 50), 1.f); }
	/** Somebody hit the car. */
	void CarHurt();
	/** Every weapon is loaded right away, also those that wait for a boost or a drift. */
	void FireNow() { for (TPair<FName, FGun>& G : Guns) G.Value.Next = 0; bDrop = true; }
	void CountDamage(FName Weapon, float Real) { Dealt.FindOrAdd(Weapon) += Real; ++Hits.FindOrAdd(Weapon); }
	/** Flattens a small surfer in giant mode. False when this one can't be. */
	bool Crush(FSurfer& S);
	/** Call after anything in the loadout has changed. */
	void Refresh();
	/** The ground is another one now, so nothing that was measured counts any more. */
	void ForgetFloors() { Floors.Reset(); FloorsUnder.Reset(); LastFloorPtr = nullptr; LastFloorLevel = MIN_int32; }
	void ForgetTower(int32 Index);
	/** New things pop onto the car with a bit of show. */
	void Welcome(FName Weapon);
	/** Loads the models of a weapon while the loot screen is open, so nothing stutters later. */
	void Preload(FName Weapon);

	FGhostReplay Replay;
	FLoadout Load;
	const FPower& Power() const { return Load.Power; }
	/** Damage of every weapon this round, for the tests. */
	TMap<FName, float> Dealt;
	/** How often each weapon fired, and how many hits came of it. */
	TMap<FName, int32> Shots, Hits;
	/** When a weapon last fired, on the crowd's clock. */
	double FiredAt(FName Weapon) const { const FGun* G = Guns.Find(Weapon); return G ? G->Fired : -100.0; }
	/** Sound loops that should be heard now, and how loud. */
	TMap<FName, float> Loops;
	FPropArt& Art() { return Props; }
	/** Height of the ground below a place, looking down from there. Kept apart from the crowd's own memory: from inside the gorge the ground is the gorge, but for surfers it is still the bridge above. */
	/** bBed looks through the water of a storm tide or a flood. Without it, things land on the water. */
	float Floor(const FVector2f& At, float FromZ, bool bBed = false) const;
	/** Same height as Floor(), plus the local ground slope from the same 1 m cell without four extra Floor() queries. */
	float FloorAndSlope(const FVector2f& At, float FromZ, FQuat& OutSlope, bool bBed = false) const;
	/** Visual only. Rotate a whole flat-ground pose around its foot, including any offset from that foot. */
	static inline bool bRestOnSlopes = true;
	bool RestOnSlope(FTransform& Pose, const FVector& Foot, float MaxGap) const;
	/** The parts on the car with the numbers of their places, written like in the lists of places: "Cat 4". */
	TArray<FString> PartLabels() const;

	// ---- from the F1 menu
	/** Hits that hop on look for as many as they need, not for everybody close. The same ones get hit. */
	static inline bool bQuickHops = true;
	/** No more little balls fly from one surfer to the next than this at once. In a thick crowd there were up to 6,000, three balls each. The hits stay. */
	static inline int32 MostHopBalls = 250;
	/** Several tornadoes hit one after the other within their half second, not all in the same picture. */
	static inline bool bStormTurns = true;
	/** Seconds until the first hit of tornado i of Count. With one alone, or all together, that's half a portion. */
	static float FirstPortion(int32 i, int32 Count, float Portion) { return Portion * (bStormTurns ? (i + 0.5f) / FMath::Max(Count, 1) : 0.5f); }
	static inline float DamageScale = 1.f, ShakeScale = 1.f, RateScale = 1.f;
	/** Every weapon picks its targets its own way. Off: whoever happens to be in reach, as it used to be. */
	static inline bool bTastes = true;
	/** How big weapons look, all of them and one by one. 1 is what weapon_levels.csv says. */
	static inline float SizeAll = 1.f;
	static inline TMap<FName, float> SizeOf;
	/** How hard and how far each weapon hits, next to what weapon_levels.csv says. */
	static inline TMap<FName, float> DamageOf, AreaOf;
	/** How much of Bigger area also shows on models that are drawn as big as their hits. 0: they stay the same, 1: they grow just as much. The hits always grow fully. */
	static inline float AreaLook = 0.5f;
	/** No ball gets a bigger radius than this, in metres. Bigger area and an old ball together made one 23 m wide. */
	static inline float BallLargest = 5.5f;
	/** A smaller limit for this drive alone, in metres from the middle. Zero is none. */
	float BallCap = 0.f;
	/** How strong a tornado beyond those with a model is drawn. A mode where they all circle the car turns it down, or they hide everything. */
	float PlainStorms = 1.f;
	float BallMost() const { return BallCap > 0.f ? FMath::Min(BallCap, BallLargest) : BallLargest; }
	/** Small at level 1, full size at the last level. A super weapon grows with every wave after the merge. */
	float LookOf(FName Weapon) const;
	/** The wave a weapon came onto the car in, which a merged one grows from. -1 if it isn't there. */
	int32 BornIn(FName Weapon) const { const FGun* G = Guns.Find(Weapon); return G ? G->BornWave : -1; }
	void SetBornIn(FName Weapon, int32 Wave) { if (FGun* G = Guns.Find(Weapon)) G->BornWave = Wave; }
	/** How much show it may make right now, see WeaponShow.h. */
	float ShowOf(FName Weapon) const;
	/** 0: the personal wave as in weapon_levels.csv. 1: it comes less often and hits harder, to compare how that feels. */
	static inline int32 WaveBeat = 0;
	/** Whoever gets blown away takes others along. */
	static inline bool bBowling = true;
	/** Ducks also burst when somebody hits the car. */
	static inline bool bDucksHitBack = true;
	/** How much the beach ball grows for good with every 50 hits, in percent. */
	static inline float BallGrowth = 2.5f;
	/** Fires even with nobody around, to look at the weapons in peace. */
	static inline bool bAlways = false;
	/** Which of the car parts and effects are left out of the picture. */
	static inline bool bHideParts = false;
	/** First choice for the wave taps in F1, 1-based. Zero leaves the usual order alone. */
	static inline int32 TryTaps = 0;
	void PlaceParts();
	/** F1 "What costs speed": 0 real sun shadows as before, 1 soft round ground shadows under big weapons (default), 2 no weapon shadows. */
	static inline int32 WeaponShadowMode = 1;
	/** F1 "What costs speed": fill proven empty-air floor levels below a traced height and reuse the 1 m quad slope for soft weapon shadows. */
	static inline bool bFloorCache = true;
	/** F1 "What costs speed": skip empty weapon draw setups, off-screen shadow floor probes, and extra trig in weapon draw. */
	static inline bool bDrawFast = true;
	void SyncWeaponShadows() { Props.SetShadows(WeaponShadowMode == 0); }
	/** F1: an octopus arm gets thicker with its length up to this size. 1 is an arm of 9 m, and 2 is the longest there is, so 2 is how it was. */
	static inline float ArmFat = 1.f;
	/** In so many pictures, what the car carries asks for its pictures at full size. 0: it has. */
	int32 FirstLookIn = 2;

	/** Re-entrant RAII guard over AArsenal's pooled scratch buffers so weapon Near queries allocate zero heap memory per frame. */
	struct FNearList
	{
		TArray<FSurfer*> Fallback;
		TArray<FSurfer*>* Ptr = nullptr;
		uint8* MaskPtr = nullptr;
		uint8 Bit = 0;
		FNearList(TArray<FSurfer*>* InPool, uint8* InMask, uint8 InBit) : Ptr(InPool), MaskPtr(InMask), Bit(InBit) { if (MaskPtr) *MaskPtr |= Bit; }
		FNearList() : Ptr(&Fallback) {}
		FNearList(FNearList&& Other) noexcept : Fallback(MoveTemp(Other.Fallback)), Ptr(Other.MaskPtr ? Other.Ptr : &Fallback), MaskPtr(Other.MaskPtr), Bit(Other.Bit) { Other.MaskPtr = nullptr; Other.Bit = 0; Other.Ptr = &Other.Fallback; }
		FNearList(const FNearList&) = delete;
		FNearList& operator=(const FNearList&) = delete;
		~FNearList() { if (MaskPtr) *MaskPtr &= uint8(~Bit); }
		TArray<FSurfer*>& Arr() { return *Ptr; }
		const TArray<FSurfer*>& Arr() const { return *Ptr; }
		int32 Num() const { return Ptr->Num(); }
		bool IsEmpty() const { return Ptr->IsEmpty(); }
		FSurfer*& operator[](int32 i) { return (*Ptr)[i]; }
		FSurfer* const& operator[](int32 i) const { return (*Ptr)[i]; }
		auto begin() { return Ptr->begin(); }
		auto end() { return Ptr->end(); }
		auto begin() const { return Ptr->begin(); }
		auto end() const { return Ptr->end(); }
		template <class Pred> bool ContainsByPredicate(Pred&& P) const { return Ptr->ContainsByPredicate(Forward<Pred>(P)); }
		template <class Pred> auto FindByPredicate(Pred&& P) const { return Ptr->FindByPredicate(Forward<Pred>(P)); }
		template <class Pred> int32 IndexOfByPredicate(Pred&& P) const { return Ptr->IndexOfByPredicate(Forward<Pred>(P)); }
		template <class Pred> TArray<FSurfer*> FilterByPredicate(Pred&& P) const { return Ptr->FilterByPredicate(Forward<Pred>(P)); }
		operator TArray<FSurfer*>() const { return *Ptr; }
	};

private:
	friend class AItemThrower; // Lead
	friend class AGiftShow; // PartPlace
	void SampleFloorQuad(const FVector2f& At, float FromZ, float& OutH00, float& OutH10, float& OutH01, float& OutH11, float& OutFx, float& OutFy) const;
	/** What the first look down from the top of a level of about a house's height finds. That can be a bridge's deck or a roof above whoever asks. */
	void SampleLevelQuad(const FVector2f& At, float FromZ, float& OutH00, float& OutH10, float& OutH01, float& OutH11, float& OutFx, float& OutFy) const;
	/** The floor below a deck or a roof, where there's room for a car between the two. Without such a floor it's the deck itself. */
	float FloorUnder(int32 X, int32 Y, float Deck) const;
	/** Weapons in their own files, see WeaponAct.h. Made when they are first needed. */
	friend class FWeaponAct;
	friend class FCarEffects;
	friend class FRoundSave;
	TSharedPtr<class FCarEffects> Extra;
	TMap<FName, TSharedPtr<FWeaponAct>> Acts;
	FWeaponAct* Act(FName Weapon);
	/** The mini evolution of a weapon whose own code is in ArsenalWeapons.cpp, once it has it. See TLateAct in WeaponTrick.h. */
	class FLateAct* Late(FName Weapon);

	/** One carried weapon: when it may fire again, and its part on the car. */
	struct FGun
	{
		double Next = 0, Fired = -100, Born = -100;
		int32 BornWave = 0;
		float Every = 1.f;
		int32 Place = 0;
		FPropMemo Memo[2];
	};
	struct FPlace
	{
		FVector At = FVector::ZeroVector;
		float Turn = 0;
		FString Where;
		FName Bracket;
		TArray<FString> Blocked, Needs;
		/** Mirror across the local centre line before the fork turns or the vehicle leans. */
		FTransform On(const FTransform& Base, bool bRight) const
		{
			return FTransform(FRotator(0, bRight ? -Turn : Turn, 0), bRight ? FVector(-At.X, At.Y, At.Z) : At) * Base;
		}
	};
	struct FPartLook { FName Weapon, Part; TArray<FPlace> Places; };

	struct FRipple { FShot W; FVector At, Vel; float Yaw = 0, Arc = 130, Front = 150; int32 Riders = 0; bool bSeen = true; TSet<int32> Done; };
	struct FShark { FVector At = FVector::ZeroVector, From = FVector::ZeroVector, Aim = FVector::ZeroVector; float Yaw = 0, T = -1, Deep = 1, Size = 1; int32 Target = 0; bool bBit = true; FShot W; FPropMemo Memo, Water; FQuat SlopeTilt = FQuat::Identity; FVector2f SlopeAt = FVector2f(BIG_NUMBER, BIG_NUMBER); };
	struct FBall { FShot W; FVector From, To, At; int32 Target = 0, Hits = 0; float Radius = 100, T = 0, Flight = 0.3f, Arch = 200, Spin = 0, Out = -1; bool bSeen = true, bBonk = false, bSuper = false; FVector Zip = FVector::ZeroVector; FPropMemo Memo; };
	struct FBomb { FShot W; FVector From, To, At; int32 Target = 0; float T = 0, Flight = 1.2f, Arch = 1200, Damage = 0; bool bSeen = true, bMeteor = false; FPropMemo Memo; FQuat SlopeTilt = FQuat::Identity; FVector2f SlopeAt = FVector2f(BIG_NUMBER, BIG_NUMBER); };
	struct FDuck { int32 Mood = 0; double Ready = 0; float T = 0, Yaw = 0, Size = 1; int32 Target = 0; FVector At = FVector::ZeroVector, From = FVector::ZeroVector; FShot W; FPropMemo Memo; };
	struct FBoard { FShot W; FVector From, Dir, At, Far; float T = 0, Out = 0.8f, Bend = 0; bool bSeen = true; TSet<int32> Done[2]; FPropMemo Memo; };
	struct FStorm { FShot W; FVector2f At; double Born = 0, Until = 0, Next = 0; float Spin = 0; int32 Caught[3] = {}; bool bSeen = true, bSaidBye = false; FPropMemo Memo; };
	struct FBubble { FShot W; int32 Target = 0, Mood = 0; float T = 0, Yaw = 0; FVector From, At; bool bHeld = false; FPropMemo Memo; };
	struct FFire { FVector At; FQuat Turn; double Born = 0, Until = 0, Next = 0; float Radius = 200, Length = 3; FShot W; bool bBlue = false; int32 Seed = 0; bool bBackwards = false; };
	struct FFlat { FVector At; float Yaw = 0, T = 0, Life = 1; bool bGone = false; FPropMemo Memo; };
	struct FTide { FShot W; FVector At, Vel; float Front = 300, T = 0; bool bSeen = true; TSet<int32> Done; TArray<int32> Riders; FPropMemo Memo[10]; };
	struct FBeat { FShot W; FVector At; float T = 0; bool bSeen = true; TSet<int32> Done; FPropMemo Memo; };
	struct FParty { FShot W; bool bOn = false; float T = 0, Dance = 2; int32 Beats = 0; TSet<int32> Guests; FVector At = FVector::ZeroVector; FPropMemo Memo; };
	struct FDog { FShot W; int32 Target = 0, Mood = 0; float T = 0, Rope = 0, Yaw = 0; FVector At, From; bool bHeld = false, bSeen = true; FPropMemo Memo; };
	struct FBird { FVector At = FVector::ZeroVector; float Yaw = 0, Hop = 0, Out = 0; bool bNew = true; TMap<int32, double> Rest; FPropMemo Memo; };
	struct FArm { float Yaw = 0, Tip = 0, Size = 0.5f, T = -1; int32 Target = 0; FVector Aim = FVector::ZeroVector; bool bHit = true; FShot W; FPropMemo Memo; };
	/** Something that plays its clip once at a place and is gone. */
	struct FDecor { FName Piece, Clip, Of; FTransform At; float T = 0, Life = 1, Fade = 0.4f, Rate = 1; FVector Vel = FVector::ZeroVector; FRotator Turn = FRotator::ZeroRotator; FPropMemo Memo; };
	struct FLater { double At = 0; TFunction<void()> Do; FName Of; float Show = 1.f; };

	// ---- shared by all weapons
	FShot MakeShot(FName Weapon) const;
	float RateNow() const;
	/** The same for one weapon, which can be faster than the others in a trip. */
	float RateOf(FName Weapon) const;
	void FireElsewhere();
	void ShowTricks();
	bool bDrop = false;
	/** Set while weapons fire from another place than the car, see FSecondPlace. */
	TOptional<FTransform> Elsewhere;
	TMap<FName, double> NextElsewhere;
	double Now() const;
	FVector CarAt() const;
	FVector2f CarFlat() const;
	FQuat SlopeQuat(const FVector& At) const;
	FQuat OnSlope(const FVector& At, float Yaw) const;
	FSurfer* Who(int32 Id);
	FNearList Near(const FVector2f& At, float Radius, const FShot& W);
	bool AnyNear(const FVector2f& At, float Radius, const FShot& W) const;
	/** The one with the highest score, out of that many looked at. Without tastes simply anyone. */
	FSurfer* Choose(TConstArrayView<FSurfer*> List, int32 Tries, TFunctionRef<float(const FSurfer&)> Score);
	FSurfer* Choose(const FNearList& List, int32 Tries, TFunctionRef<float(const FSurfer&)> Score) { return Choose(TConstArrayView<FSurfer*>(List.Arr().GetData(), List.Num()), Tries, Score); }
	/** How many surfers stand around a point. */
	int32 Around(const FVector2f& At, float Radius) const;
	/** Road Trip: the boss, when he's in the list and it's his turn. */
	FSurfer* BossIn(TConstArrayView<FSurfer*> List);
	FSurfer* Any(TConstArrayView<FSurfer*> List) { if (FSurfer* Boss = BossIn(List)) return Boss; return List.Num() ? List[Dice.RandRange(0, List.Num() - 1)] : nullptr; }
	FSurfer* Any(const FNearList& List) { return Any(TConstArrayView<FSurfer*>(List.Arr().GetData(), List.Num())); }
	/** The surfer with the most others around, as far as a few tries can tell. */
	FSurfer* Thickest(const FVector2f& At, float Reach, float Blast, const FShot& W, int32 Tries = 8);
	/** Where a surfer will be after so many seconds. */
	FVector Lead(const FSurfer& S, float Seconds) const;
	/** One hit with everything that comes with it: push, stop, slow, damage. */
	void Strike(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow = FBlow());
	void Touch(FSurfer& S, const FShot& W, const FVector2f& Way);
	void Wound(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow = FBlow());
	void Flatten(FSurfer& S, float Seconds, bool bGone);
	float Boosted() const;
	bool Airborne() const;
	FTransform PartPlace(FName Weapon, bool bRight = false) const;
	FVector PartPoint(FName Weapon, FName Spot, const FVector& Or) const;
	void Show(FName Piece, FName Clip, const FTransform& At, float Life, float Fade = 0.4f, float Rate = 1.f);
	/** A faint line on the ground, for this frame, as wide as something hits. For what looks smaller than that. */
	void MarkReach(const FVector2f& At, float FromZ, float Radius, const FLinearColor& Color);
	void Shake(const FVector& From, float Power);
	void Say(FName Sound, const FVector& At, float Volume = 1.f, float Pitch = 1.f);
	void Hum(FName Loop, const FVector& At, float Volume = 1.f);
	void After(float Seconds, TFunction<void()> Do) { Waiting.Add({ Now() + Seconds, MoveTemp(Do), FWeaponShow::Of, FWeaponShow::Share }); }

	// ---- firing. Each returns whether there was anybody to fire at.
	bool Fire(FName Weapon, const FShot& W);
	bool FireRing(const FShot& W);
	bool FireSharks(const FShot& W);
	bool FireBalls(const FShot& W, bool bSuper);
	bool FireCoconuts(const FShot& W);
	bool FireDucks(const FShot& W);
	bool FireBoards(const FShot& W);
	bool FireStorms(const FShot& W);
	bool FireBubbles(const FShot& W);
	bool FireTide(const FShot& W);
	bool FireBeat(const FShot& W);
	bool FireParty(const FShot& W);
	bool FireDogs(const FShot& W);
	bool FireArms(const FShot& W);

	// ---- moving
	void MoveRipples(float Dt);
	void MoveSharks(float Dt);
	void BiteNow(FShark& S);
	void MoveBalls(float Dt);
	void MoveBombs(float Dt);
	void MoveDucks(float Dt);
	void DuckBoom(FDuck& D);
	void MoveBoards(float Dt);
	void MoveStorms(float Dt);
	void MoveBubbles(float Dt);
	void MoveFire(float Dt);
	void CloseCorner(FFire& F, float Yaw) const;
	void LayFire(const FVector& To, int32 Tiles);
	void PutTrail(const FFire& F, float Fade);
	/** How much of a burning tile is drawn. Below 1 it is smaller. */
	static float TrailShows(const FFire& F, double T);
	void MoveTides(float Dt);
	void MoveBeats(float Dt);
	void MoveParty(float Dt);
	void MoveDogs(float Dt);
	void MoveArms(float Dt);
	void SwatNow(FArm& SlapArm, const FVector& ArmOrigin);
	void MoveBirds(float Dt);
	void RememberWay();

	// ---- showing
	void DrawParts(float Dt);
	void DrawWeapons();
	void LoadPlaces();
	const FPartLook* FindLook(FName Weapon) const { const int32* Idx = LookIndex.Find(Weapon); return Idx ? &Looks[*Idx] : nullptr; }
	int32 Seen(FName Weapon) const;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ACrowd> Crowd;
	FPropArt Props;
	FCalmView Calm;
	TMap<FName, FGun> Guns;
	TArray<FPartLook> Looks;
	TMap<FName, int32> LookIndex;
	TArray<FCarried> ScratchMine;
	TArray<TSharedPtr<FWeaponAct>> ScratchActs;
	TArray<FBossInView> BossScratch;
	FRandomStream Dice;
	mutable TMap<int32, FGroundHeights> Floors;
	mutable int32 LastFloorLevel = MIN_int32;
	mutable FGroundHeights* LastFloorPtr = nullptr;
	/** Looked for once per square metre and deck: the floor below it, or far below zero where there is none. */
	mutable TMap<FIntVector, float> FloorsUnder;

	TArray<FRipple> Ripples;
	TArray<FShark> Sharks;
	TArray<FBall> Balls;
	TArray<FBomb> Bombs;
	TArray<FDuck> Ducks;
	TArray<FBoard> Boards;
	TArray<FStorm> Storms;
	TArray<FBubble> Bubbles;
	TArray<FFire> Fires;
	TArray<FFlat> Pancakes;
	TArray<FTide> Tides;
	TArray<FBeat> Beats;
	FParty Party;
	TArray<FDog> Dogs;
	TArray<FArm> Arms;
	TArray<FBird> Birds;
	float BirdTurn = 0;
	TArray<FDecor> Decor;
	TArray<FLater> Waiting;
	/** Where the car drove, one point every 40 cm, newest last. */
	TArray<FVector> Way;
	TMap<int32, double> BurnRest;
	struct FBlast { FVector At; float Radius, Damage; double When; };
	TArray<FBlast> Chain;
	/** Surfers on their way into others, after a hit that sent them flying. */
	struct FBowl { FVector At, Dir; float Damage = 0; double When = 0; };
	TArray<FBowl> Bowls;
	void MoveBowls();
	double DucksRest = 0;
	/** When the octopus looked around last, and whether his arms lie low because nobody is there. */
	double ArmsLook = 0;
	bool bArmsRest = false;

	float SharkTurn = 0, DriftTime = 0, AirWas = 0;
	double ArtClock = 0.0;
	double Landed = -100;
	FVector LastFire = FVector::ZeroVector;
	/** The way the last burning tile lies, and the piece between it and the wheels, which is only drawn. */
	float LastFireYaw = 0.f;
	bool bFireGoesOn = false, bFireBackwards = false;
	FFire FireHead;
	FVector FireTip = FVector::ZeroVector;
public:
	/** For tests: where the burning tiles lie, and how long each is drawn. */
	void TrailTiles(TFunctionRef<void(const FVector& At, float Length)> Each) const;
private:
	bool bBoostWas = false, bBraced = false;
	/** How high the flames at the rear wheels stand, 0 to 1. */
	float Blaze = 0.f;
	double BraceAt = -100;
	/** Re-entrant scratch buffers for Near() so weapon ticks allocate zero heap arrays. */
	TArray<FSurfer*> NearPool[8];
	uint8 NearInUse = 0;
};
