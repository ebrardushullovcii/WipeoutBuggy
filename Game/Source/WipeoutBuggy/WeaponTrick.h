#pragma once

#include "BuggyPawn.h"
#include "FxField.h"
#include "TuneMenu.h"
#include "WeaponAct.h"

/**
 * Mini evolutions in their own files. WeaponJoyride.h is the example.
 *
 * 1. Write what the weapon becomes as a class based on FTrickAct, with Fire(), Move(), Draw(), Clear() and Pieces() like any other weapon.
 * 2. Register both together where the weapon is registered now. The weapon itself doesn't change:
 *        static TWeaponAct<TEvolvingAct<FUfoAct, FJoyrideAct>> UfoWeapon(TEXT("UFO"), TEXT("Saucers"));
 *    A weapon that still lives in ArsenalWeapons.cpp keeps its code there. Once it's evolved it doesn't fire any more, and what it has in the air finishes the usual way.
 *    Register the evolution alone, with a plus behind the name, and see KeepsWeapon() and OwnPart():
 *        static TWeaponAct<TLateAct<FStickyBallAct>> StickyBall(TEXT("BeachBall+"), TEXT("Beach balls"));
 * 3. Put its numbers into FTrickNumbers and give them lines on the F1 page "Mini evolutions" with FTricks::Line().
 */

/** One number of an evolution. It comes from data/weapon_evolution_stats.csv, or from here as long as the table has none. Once somebody changes it in the F1 menu, the menu wins. */
struct FTrickNumber
{
	FTrickNumber(const TCHAR* InStat, float InStart) : Stat(InStat), Start(InStart), Value(InStart) {}
	const TCHAR* Stat;
	const float Start;
	float Value;
};

struct FTricks
{
	/** F1: every weapon on the car that has a mini evolution uses it right away, on any level. */
	static inline bool bTry = false;
	/** DamageShare from the planned data/weapon_evolutions.csv, for trying out. The real one comes with the shot. */
	static constexpr float DamageShare = 1.25f;
	/** Until when a surfer can't be caught by any evolution again, by Id. */
	static inline TMap<int32, double> Rests;

	/** What the evolved weapon fires while somebody is only trying it out: a bit more damage, like the table will give it. */
	static FShot Stronger(const FShot& W) { FShot Out = W; if (!W.bEvolved) Out.Damage *= DamageShare; Out.bEvolved = true; return Out; }

	/** The name an evolution without its weapon is registered under, see TLateAct. */
	static FName Late(FName OfWeapon);

	/** The page shows with a round. */
	static bool Shown(UWorld* W);
	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, const TCHAR* OfWeapon, FTrickNumber& N, double Step, double Least, double Most, int32 Digits);
};

/** What all evolutions share. */
class FTrickAct : public FWeaponAct
{
public:
	/** Only for weapons that still live in ArsenalWeapons.cpp. True: the weapon still fires as well, like the wave of Grabby Water. */
	virtual bool KeepsWeapon() const { return false; }
	/** True: Draw() draws the whole part on the car, so the old one is left out. OnPart() is its place. */
	virtual bool OwnPart() const { return false; }
	/** With KeepsWeapon(): something of the weapon has just come down here: a coconut or a duck burst, the car landed, or a new tile of the burning trail lies there. */
	virtual void LandedAt(const FVector& At, const FShot& W) {}
	/** For what sits on a part that turns by itself. Turned is that piece's place, and Since the seconds since the last shot. */
	virtual void DrawOn(const FTransform& Turned, float Since) {}

protected:
	/** Nobody is held longer than this, falling included. Then they have the same time off. */
	static constexpr float LongestHold = 6.f;

	bool IsOn() const { return Level() > 0 && (IsEvolved() || FTricks::bTry); }
	float Tuned(const FTrickNumber& N) const { return N.Value == N.Start ? Trick(FName(N.Stat), N.Start) : N.Value; }

	/** Bosses, surf vans and tower breakers only take damage. */
	static bool TooHeavy(const FSurfer& S) { return S.Info->bBoss || S.Info->PushTaken < 0.2f; }
	bool CanGrab(const FSurfer& S) const
	{
		const double* Until = FTricks::Rests.Find(S.Id);
		// A time far ahead is from a round that is over.
		return !S.bDead && !TooHeavy(S) && S.Mood != ESurferMood::Held && Crowd().CanStop(S) && !(Until && Now() < *Until && *Until < Now() + 2. * LongestHold + 1.);
	}
	/** Like Catch(), with the time off that evolutions owe. */
	bool Grab(FSurfer& S, float Seconds, ESurferClip Clip) const
	{
		const float Held = FMath::Min(Seconds, LongestHold);
		if (!CanGrab(S) || !Catch(S, Held, Clip)) return false;
		FTricks::Rests.Add(S.Id, Now() + Held + LongestHold);
		return true;
	}

	/** Where something that belongs to the part on the car goes: as big as the part itself. */
	FTransform OnPart() const { return FTransform(FQuat::Identity, FVector::ZeroVector, FVector(Car()->Model().PartSize * FMath::Lerp(0.7f, 1.f, FMath::Min(Arms->LookOf(Weapon), 1.f)))) * PartPlace(); }

	/** Somebody lands on the others. Fallen is the one who fell, or 0. */
	void Crash(const FVector& Where, const FShot& W, int32 Fallen, const FLinearColor& Color) const
	{
		if (FSurfer* S = Who(Fallen))
		{
			FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = Toward(Dice().FRandRange(0.f, 360.f)) * 160. + Skyward(420);
			Release(*S, Blow.Kick);
			Wound(*S, W.Damage, W, Blow);
			S->AngryUntil = 0; // too dizzy to blame the car
		}
		for (FSurfer* S : Near(Where, W.Radius, W))
		{
			if (S->Id == Fallen || S->Mood == ESurferMood::Held) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - Where).GetSafeNormal2D() * 450. + Skyward(Dice().FRandRange(550.f, 800.f));
			Strike(*S, W.Damage, W, Blow);
		}
		Fx().Foam(Where, 1.1f);
		Fx().Ring(Where, W.Radius, Color, 0.35f);
	}
};

/** A weapon and what it becomes. What the weapon still has in the air when it evolves finishes the usual way. */
template <class TBefore, class TAfter>
class TEvolvingAct : public TBefore
{
	TAfter Evolved;
	TAfter& Ready() { Evolved.Arms = this->Arms; Evolved.Weapon = this->Weapon; return Evolved; }

public:
	virtual bool Fire(const FShot& W) override { return FTricks::bTry ? Ready().Fire(FTricks::Stronger(W)) : TBefore::Fire(W); }
	virtual bool FireEvolved(const FShot& W) override { return Ready().Fire(W); }
	virtual void Move(float Dt) override { TBefore::Move(Dt); Ready().Move(Dt); }
	virtual void Draw() override { TBefore::Draw(); Ready().Draw(); }
	virtual void Landed(float AirTime) override { TBefore::Landed(AirTime); Ready().Landed(AirTime); }
	virtual void CarHit() override { TBefore::CarHit(); Ready().CarHit(); }
	virtual void Beaten(const FSurfer& S, bool bMine) override { TBefore::Beaten(S, bMine); Ready().Beaten(S, bMine); }
	virtual void Evolve() override { TBefore::Evolve(); Ready().Evolve(); }
	virtual void Clear() override { TBefore::Clear(); Ready().Clear(); FTricks::Rests.Reset(); }
	virtual TArray<FName> Pieces() const override { TArray<FName> All = TBefore::Pieces(); All.Append(Evolved.Pieces()); return All; }
};

/** The evolution of a weapon that still lives in ArsenalWeapons.cpp. AArsenal::Late() finds it. Whatever is registered with a plus behind the name has to be one of these. */
class FLateAct : public FWeaponAct
{
public:
	virtual bool KeepsWeapon() const = 0;
	virtual bool OwnPart() const = 0;
	virtual void LandedAt(const FVector& At, const FShot& W) = 0;
	virtual void DrawOn(const FTransform& Turned, float Since) = 0;
};

template <class TAfter>
class TLateAct : public FLateAct
{
	TAfter Evolved;
	TAfter& Ready()
	{
		if (Evolved.Weapon.IsNone()) Evolved.Weapon = FName(*Weapon.ToString().LeftChop(1)); // without the plus
		Evolved.Arms = Arms;
		return Evolved;
	}

public:
	virtual bool KeepsWeapon() const override { return Evolved.KeepsWeapon(); }
	virtual bool OwnPart() const override { return Evolved.OwnPart(); }
	virtual void LandedAt(const FVector& At, const FShot& W) override { Ready().LandedAt(At, W); }
	virtual void DrawOn(const FTransform& Turned, float Since) override { Ready().DrawOn(Turned, Since); }
	virtual bool Fire(const FShot& W) override { return Ready().Fire(W); }
	virtual void Move(float Dt) override { Ready().Move(Dt); }
	virtual void Draw() override { Ready().Draw(); }
	virtual void Clear() override { Ready().Clear(); FTricks::Rests.Reset(); }
	virtual TArray<FName> Pieces() const override { return Evolved.Pieces(); }
};
