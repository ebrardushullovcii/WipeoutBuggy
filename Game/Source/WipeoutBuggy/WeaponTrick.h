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
	/** From the F1 menu, while bMine is on. */
	float Value;
	bool bMine = false;
};

struct FTricks
{
	/** F1: every weapon on the car that has a mini evolution uses it right away, on any level. */
	static inline bool bTry = false;
	static inline bool bCongaSolo = true, bWalkaboutAir = true, bWalkBehind = true, bMirrorExtras = true;
	static inline bool bPack = true, bExtraDogs = true, bLongWalk = true;
	// Use only the extra shots. The usual two tornadoes or four harpoons make one pet.
	static int32 Extras(const FShot& W) { return W.L ? FMath::Max(W.Count - W.L->Count, 0) : 0; }
	/** Two headlights share the first zigzag. Each extra shot adds a complete one. */
	static int32 MirrorShots(int32 Count) { return FMath::Max(bMirrorExtras ? Count - 1 : Count / 2, 1); }
	static float LeadAngle(float Heading, float Offset) { return Heading + (bWalkBehind ? 180.f : 0.f) + Offset; }

	/** F1: how long an evolution may hold somebody, and how long nobody may catch them after that. Below 0 is what rules.csv says. */
	static inline float HoldFor = -1.f, RestFor = -1.f;
	static float HoldSeconds() { return HoldFor >= 0.f ? HoldFor : FGameData::Get().Rule("EvolutionHoldSeconds"); }
	static float RestSeconds() { return RestFor >= 0.f ? RestFor : FGameData::Get().Rule("EvolutionRestSeconds"); }

	/** What the evolved weapon fires while somebody is only trying it out. A shot of a weapon that has really evolved is already that strong, see AArsenal::MakeShot. */
	static FShot Stronger(const FShot& W) { FShot Out = W; if (!W.bEvolved) Out.Damage *= FLoadout::EvolvedDamage(W.Name()); Out.bEvolved = true; return Out; }

	/** Reads data/weapon_evolution_stats.csv again, like all tables at the start of a round. */
	static void Read();
	/** A number from that table, or the other one if it has none. */
	static float Table(FName OfWeapon, FName Stat, float Otherwise);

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
	/** Nobody is held longer than this, falling included. Clips and flights are cut to fit into it, so a rule can only make it shorter. */
	static constexpr float LongestHold = 6.f;

	bool IsOn() const { return Level() > 0 && (IsEvolved() || FTricks::bTry); }
	float Tuned(const FTrickNumber& N) const { return N.bMine ? N.Value : Trick(FName(N.Stat), N.Start); }

	/** Bosses, surf vans and tower breakers only take damage. */
	static bool TooHeavy(const FSurfer& S) { return S.Info->bBoss || S.Info->PushTaken < 0.2f; }
	bool CanGrab(const FSurfer& S) const
	{
		return !TooHeavy(S) && Crowd().CanStop(S) && Crowd().CanFool(S); // that knows who is held and who is still resting
	}
	/** Like Catch(), with the time off that evolutions owe. */
	bool Grab(FSurfer& S, float Seconds, ESurferClip Clip) const
	{
		const float Held = FMath::Min3(Seconds, LongestHold, FTricks::HoldSeconds());
		return CanGrab(S) && Catch(S, Held, Clip, FTricks::RestSeconds());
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
	virtual void Clear() override { TBefore::Clear(); Ready().Clear(); }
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
	virtual void Evolve() override { Ready().Evolve(); }
	virtual void Clear() override { Ready().Clear(); }
	virtual TArray<FName> Pieces() const override { return Evolved.Pieces(); }
};
