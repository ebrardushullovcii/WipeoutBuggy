#pragma once

#include "CarModels.h"

class ABuggyPawn;
class ARoundGame;
class ATowerActor;
class FPropArt;
struct FBuggyLanding;
struct FDamageFrom;
struct FSurfer;

/**
 * What the lawnmower, the bumper car, the swan, the dragster and the limo do besides their trick: their tower bonus, their favorite ground, and the habit only
 * they have. The numbers come from data/car_extras.csv, and the F1 menu can change every one of them while playing.
 */
struct FNewCars
{
	static bool Is(FName Car);

	// ---- numbers. Set() lasts until the game closes, or for as long as the F1 menu remembers it
	static float Num(FName Car, FName Column);
	static float Usual(FName Car, FName Column);
	static void Set(FName Car, FName Column, float To);

	// ---- where the round calls them
	/** Another car, or a new round. For ARoundGame::ResetTrick. */
	static void Reset(ARoundGame& Round);
	/** Once per step of the fight, after the trick. */
	static void Advance(ARoundGame& Round, float Dt);
	/** The dragster's slipstream: whoever it passes closely at speed is sucked along behind it, hats first. Its ghost cars have one too. Nothing on other cars. */
	static void Slip(ARoundGame& Round, const FTransform& From, const FVector& Velocity, float Speed, bool bGhost);
	/** The swan's long neck. For the end of ARoundGame::LinkTowers. */
	static void Link(ARoundGame& Round);
	/** How many times its usual XP a beaten surfer is worth. The limo's VIP tower. */
	static float Worth(const ARoundGame& Round, const FDamageFrom& From);
	/** How many times its usual XP a tower's own fighting puts into its bar. The buggy is a good neighbor. */
	static float BarSpeed(const ARoundGame& Round, const ATowerActor& Tower);
	/** How much of its damage a tower really takes, as a share. The monster truck is a bodyguard. */
	static float Guarded(const ARoundGame& Round, const ATowerActor& Tower);
	static void Beaten(ARoundGame& Round, const FSurfer& S, const FDamageFrom& From);
	/** The extra boost for a landing on the favorite ground, already added. */
	static float Landed(ARoundGame& Round, const FBuggyLanding& L, float Earned);
	/** A wall sent the bumper car back. Which way it came from as the car sees it, X ahead and Y right. */
	static void Bounced(ABuggyPawn& Car, const FVector2f& From, float Speed);
	/** The car says that it bounced: the sound, and Ding Ding counts it. */
	static void Rang(ARoundGame& Round);
	/** Everything loose: bales, stripes, tire marks, the carpet, the rope. Every frame, also while paused. */
	static void Draw(ARoundGame& Round, FPropArt& Art);

	/** One plain shape for this frame: Cube, Cylinder, Cone or Sphere. Size in cm. Only while Draw runs. */
	static void Shape(const TCHAR* Which, const FLinearColor& Color, const FTransform& At, const FVector& Size, float Glow = 0.f);

	// ---- for the F1 menu
	/** Hay bales that repair, surfers a bag holds, sizes and times that are in no table. */
	static inline float BagHolds = 20.f, StripeStays = 8.f, BaleSpeed = 12.f;
	/** Speed the bumper car keeps, the slowest bump that still bounces in m/s, and how far it turns towards its new way. */
	static inline float BounceKeep = .9f, BounceFrom = 2.5f, BounceTurn = 1.f;
	/** In a race: how much of the difference in speed it keeps when it bounces off a rival. */
	static inline float RivalKeep = .3f;
	static inline float FlyHigh = 3.f, ParasolStop = .4f, SweepPower = 1.f;
	/** How much of the way the swan follows a road that drops away under it. 0 is as it was: it stayed behind by what the road drops in two thirds of a second. */
	static inline float FlyDownhill = 1.f;
	static inline bool bSweep = true, bNormalOnesToo = true;
	/** How hard the dragster's slipstream pulls. From which speed in m/s, how far to each side in m and which share of their health it costs are its Habit columns. */
	static inline float SlipPull = 1.f;
	/** How strong the slipstream of its ghost cars is, next to its own. */
	static inline float SlipGhosts = 3.f;
	/** The five original cars get their terrain bonuses by default, too. */
	static inline bool bOlderCars = true;
	static bool UsesGround(FName Car) { return bOlderCars || Is(Car); }
	static float GroundBonus(FName Car, FName Ground, bool bDrift);
	static FString GroundText(FName Car);
	/** For the F1 menu's lines: who has the rope, and what the ground is worth now. */
	static FString Say(const ARoundGame* Round);
	/** Beats the bag full, one bale rolls off to the right, and somebody bumps into the car from this side. */
	static void FillBag(float To);
	static bool DropBale(ARoundGame& Round);
	static void TryBump(ARoundGame& Round, const FVector2f& From);
};

/** A trick of one of the five. FCarTrick owns it, refills it and says when. It stays as long as the car does, so what lies around afterwards can finish. */
class FNewCarTrick
{
public:
	virtual ~FNewCarTrick() = default;
	static TSharedPtr<FNewCarTrick> Make(FName Kind);
	/** Empty when it is somebody else's trick. */
	static const TCHAR* TitleOf(FName Kind);
	static bool Knows(FName Kind) { return *TitleOf(Kind) != 0; }

	/** False when this is no place for it. */
	virtual bool CanStart(ARoundGame& Round) { return true; }
	virtual void Start(ARoundGame& Round) {}
	/** While it runs. */
	virtual void Advance(ARoundGame& Round, float Dt) {}
	/** Cut is true when the round ended in the middle of it. */
	virtual void Stop(ARoundGame& Round, bool bCut) {}
	/** Every step of the fight, also when it isn't running. */
	virtual void Always(ARoundGame& Round, float Dt) {}
	/** True when nobody should get rammed. Only while it runs. */
	virtual bool Meets(ARoundGame& Round, FSurfer& S) { return false; }
	virtual void Landed(ARoundGame& Round) {}
	/** The car ran into something hard. */
	virtual void Bumped(ABuggyPawn& Car) {}
	/** Art has the props, and Painted has what is painted in its points: the hay bale. */
	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) {}
	virtual bool DropBale(ARoundGame& Round) { return false; }
	/** How long it takes in all, from the seconds in the table. */
	virtual float Long(float Seconds) const { return Seconds; }

protected:
	explicit FNewCarTrick(FName Car) : Owner(Car) {}
	/** From the table, for the car it belongs to, whichever car is trying it out. */
	float Num(const TCHAR* Column) const { return FNewCars::Num(Owner, Column); }
	float Hits(const FSurfer& S) const;
	/** Hits everybody once per use. False when this one has had it. */
	static bool Once(const ARoundGame& Round, FSurfer& S);
	const FName Owner;
	/** Seconds since it started, and how long it takes this time. */
	float Since = 0.f, Whole = 1.f;
	friend class FCarTrick;
};
