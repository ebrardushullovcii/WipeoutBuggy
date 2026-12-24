#pragma once

#include "CoreMinimal.h"
#include "WeaponAct.h"

struct FDamageFrom;

/** Small things a surfer can wear, one bit each in FSurfer::Wears. The crowd draws them on the surfer's own bones, see ACrowd::Draw and Tools/bake_worn.py. */
namespace OnSurfer
{
	enum EBit : uint8 { Socks = 1, Note1 = 2, Note2 = 4, Note3 = 8, Spines = 16 };
	inline constexpr uint8 Notes = Note1 | Note2 | Note3;
}

/**
 * The five effects from docs/more-effects.md that do more than change a number: wet socks, grudge, show-off, snacks and cactus hug.
 * It also has the aerial on the car, where every effect hangs as a charm.
 *
 * How strong each level is comes from data/effects.csv, through FPower. AArsenal owns the one object there is, see AArsenal::Extras().
 * It uses the helpers of the weapons, but it isn't one: it never fires, and it isn't in the list of weapons.
 */
class FCarEffects : public FWeaponAct
{
public:
	virtual bool Fire(const FShot& W) override { return false; }
	virtual void Move(float Dt) override;
	virtual void Draw() override;
	virtual void Clear() override;
	virtual TArray<FName> Pieces() const override;

	// ---- called by the arsenal and the round
	/** Goes into the same sum as speed is power and air time: 0.5 is 50% more damage. */
	float Bonus(const FSurfer& S) const;
	/** A weapon of the car hits this one. Call it after Bonus(), or the first hit already gets the grudge of the second. */
	void HitByCar(FSurfer& S);
	void SurferDown(const FSurfer& S, const FDamageFrom& From);
	/** A clean landing that counts, or the end of a long drift. */
	void TrickDone(int32 Flips);
	/** This one has just hit the car. It gets hurt a moment later, so nobody is beaten in the middle of their own swing. */
	void HitTheCar(const FSurfer& S);

	// ---- for the F1 menu
	void DropHotDogs(int32 Count);
	int32 HotDogsLying() const { return HotDogs.Num(); }
	/** The nearest surfer runs into the cactus, whatever is on the car. */
	void PrickSomebody();
	/** Which charm hangs there right now while they all take turns. */
	FName TurnOf() const;
	/** For everybody with a grudge that the car still remembers: who, and how much more the next hit does. */
	void EachGrudge(TFunctionRef<void(const FSurfer&, float)> Do) const;
	static inline bool bNumbers = false, bAerial = true, bAllCharms = false;
	/** Only this many enemies closest to the car wear their socks, notes and spines. */
	static inline int32 MostSigns = 40;
	/** F1: the aerial with its charms, and only the charms, times their normal size. */
	static inline float AerialScale = 1.f, CharmScale = 1.f;

private:
	/** What the car remembers about one surfer. */
	struct FMark
	{
		int32 Steps = 0;
		double NextStep = 0, SocksUntil = 0, NextPrick = 0, PrickedAt = -100;
		FVector LastPrint = FVector::ZeroVector;
		bool bLeft = false;
		FPropMemo Memo[4];
	};
	struct FHotDog { FVector At, FlyFrom; float Age = 0, Fly = -1, Turn = 0; FPropMemo Memo; };
	struct FPrint { FVector At; FQuat Turn; double Born = 0; bool bDrops = false; };
	/** Where the aerial stands on this car, from Content/Data/aerial_places.json. */
	struct FAerialPlace { FVector Aerial = FVector::ZeroVector, Foot = FVector::ZeroVector; float Size = 1; bool bRod = false; };

	float GrudgeOf(const FMark& M) const;
	void Prick(FSurfer& S, float Share);
	void MoveHotDogs(float Dt);
	void MoveSigns();
	void MoveAerial(float Dt);
	void WatchDrift(float Dt);
	/** The weapons with the longest wait go off right now. */
	void Reload(int32 Count);
	void DrawAerial();
	void DrawSigns();
	void FindPlace();
	/** What hangs on this hook, or nothing. Level is 1 to 3. */
	FName CharmOn(int32 Hook, int32& CharmLevel) const;
	/** The clip of a charm right now: its own loop, or what it does when its effect has just worked. */
	FName ClipOf(FName Effect, float& Time) const;

	TMap<int32, FMark> Marks;
	/** The Ids of those whose signs are drawn in this frame. */
	TArray<int32> Closest;
	TArray<int32> Stabs;
	TArray<FHotDog> HotDogs;
	TArray<FPrint> Prints;
	int32 NextPrint = 0, SnackWave = -1, Dropped = 0;
	double NextTidy = 0;

	double ShowUntil = 0, ShowAt = -100, NextShow = 0;
	bool bSeven = false;
	float DriftOn = 0, DriftOff = 0;

	FName PlaceFor;
	FAerialPlace Place;
	double AteAt = -100, WroteAt = -100, HuggedAt = -100, CameDown = -100, NextScratch = 0, NextSquelch = 0;
	/** How far the aerial leans, in degrees, and how fast that changes. Forward and to the side. */
	FVector2f Lean = FVector2f::ZeroVector, LeanSpeed = FVector2f::ZeroVector;
	FVector LastVelocity = FVector::ZeroVector;
	float LastAir = 0;
	FPropMemo RodMemo, AerialMemo, CharmMemo[6], CardMemo;
};
