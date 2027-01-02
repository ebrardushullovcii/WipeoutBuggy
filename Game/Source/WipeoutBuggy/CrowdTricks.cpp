// What towers talk surfers into: running back home, slipping on ice, being dizzy, freezing, and hurting more for a while.
// Part of ACrowd, like Bosses.cpp. Rules and numbers follow sim/more-towers.mjs and data/README.md.
#include "Crowd.h"
#include "EnemyDress.h"
#include "Nonstop.h"
#include "NorbertAct.h"
#include "PhoneRealCpu.h"
#include "RoundGame.h"
#include "TowerActor.h"

// ---------------------------------------------------------------- the way, in one place
// Everything here that has to know how surfers get to the tank asks these two, on the roads and away from them.

FVector2f ACrowd::BackFrom(const FSurfer& S, float Metres) const
{
	if (S.Info->bFlies) return S.Flat() + (S.Flat() - Map->Tank).GetSafeNormal() * Metres * 100.f; // straight away from the tank
	if (!IsOffRoad(S) && !S.Info->bHuntsCar && Map->Roads.IsValidIndex(S.Road)
		&& FVector2f::DistSquared(S.Flat(), Map->Roads[S.Road].At(S.Along, S.Off)) <= FMath::Square(1500.f))
		return Map->Roads[S.Road].At(FMath::Max(S.Along - Metres, 0.f), S.Off);
	// Uphill on the walking grid, step by step, and never into a wall or the sea.
	FVector2f At = S.Flat();
	for (float Left = Metres; Left > 0.f; Left -= 2.f)
	{
		const FVector2f Down = Grid.Way(S.Gate, At), Up = Down.IsNearlyZero() ? (At - Map->Tank).GetSafeNormal() : -Down, Next = At + Up * FMath::Min(Left, 2.f) * 100.f;
		if (!Grid.CanWalk(Next)) break;
		At = Next;
	}
	return At;
}

float ACrowd::LeftToTank(const FSurfer& S) const { return S.Info->bFlies ? FVector2f::Distance(S.Flat(), Map->Tank) / 100.f : IsOffRoad(S) ? S.Left : Map->Roads[S.Road].Length() - S.Along; }

// ---------------------------------------------------------------- what can happen to them

bool ACrowd::TurnBack(FSurfer& S, int32 ByTower)
{
	// Nobody runs forever: twice at most, and not when the wave is nearly over. Whoever already hits the tank stays there.
	if (!IsFoe(S) || S.Info->bBoss || S.BackLeft > 0.f || S.Turns >= FMath::RoundToInt(Round->Rule(WB_HOT_NAME("TurnMost"))) || Round->SurfersLeft() < Round->Rule(WB_HOT_NAME("TurnNotBelow"))) return false;
	if (S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Cheer) return false;
	++S.Turns;
	S.BackLeft = Round->Rule(WB_HOT_NAME("TurnBackMeters"));
	S.Lure = 0; S.bLureThere = false; S.Tower = INDEX_NONE; S.AngryUntil = 0;
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
	if (S.Mood == ESurferMood::Gather || S.Mood == ESurferMood::HitTower || S.Mood == ESurferMood::Chase) SetMood(S, OnTheWay(S));
	return true;
}

void ACrowd::WrongWay(FSurfer& S, float Seconds)
{
	if (!IsFoe(S) || S.Info->bBoss || S.Info->bFlies || S.Lure || S.Mood == ESurferMood::HitTank) return;
	S.WrongUntil = FMath::Max(S.WrongUntil, Now + Seconds);
}

bool ACrowd::Slip(FSurfer& S, float Seconds, int32 ByTower)
{
	if (!IsFoe(S) || S.Info->bBoss || S.Info->bFlies || !CanStop(S) || (S.Mood != ESurferMood::Walk && S.Mood != ESurferMood::GoHome && S.Mood != ESurferMood::Chase && S.Mood != ESurferMood::Roam)) return false;
	Stop(S, Seconds, false, ByTower);
	// Feet first, a little slide, and up again once the time is over.
	const float A = FMath::DegreesToRadians(S.Yaw);
	S.Vel = FVector(FMath::Cos(A), FMath::Sin(A), 0) * 420.f;
	SetMood(S, ESurferMood::Slide);
	Play(S, ESurferClip::Slide, 1.f, true);
	Round->Noise(WB_HOT_NAME("Slide"), S.Pos);
	return true;
}

void ACrowd::Wear(FSurfer& S, float Taken, float Seconds, bool bWash)
{
	if (!IsFoe(S)) return;
	if (Now >= S.WornUntil || Taken >= S.Worn) { S.Worn = Taken; S.WornUntil = Now + Seconds; }
	if (!bWash || S.bWashed) return;
	S.bWashed = true;
	// Pots and pans are gone at once, with a puff, so it shows who takes full hits from now on. Rubber rings go at the next hit, in FNewerEnemies::Takes.
	static const FName Kitchen("SurferKitchen");
	if (S.Info->Name == Kitchen && FEnemyDress::bWashOff) Round->FoamPuff(S.Pos + FVector(0, 0, 120), 1.f);
}

void ACrowd::Weaken(FSurfer& S, float Share, float Seconds)
{
	if (!IsFoe(S)) return;
	S.Weak = Share; S.WeakUntil = FMath::Max(S.WeakUntil, Now + Seconds);
}

void ACrowd::MakeDizzy(FSurfer& S, float Seconds, float DamagePerSecond, int32 ByTower)
{
	if (!IsFoe(S) || S.Info->bBoss) return;
	S.DizzyUntil = Now + Seconds; S.DizzyDamage = DamagePerSecond; S.DizzyBy = ByTower;
}

float ACrowd::Taken(const FSurfer& S) const
{
	// Cracked ice, washed-off helmets, the light: these don't add up, only the strongest one counts.
	return FMath::Max3(1.f, Now < S.FrozenUntil ? S.Brittle : 1.f, FMath::Max(Now < S.WornUntil ? S.Worn : 1.f, Now < S.LitUntil ? S.LitTaken : 1.f));
}

float ACrowd::Force(const FSurfer& S) const
{
	return S.Hits * (S.bRodeToCar ? FNonstop::Num(WB_HOT_NAME("SurfHitShare")) : 1.f) * (Now < S.WeakUntil ? S.Weak : 1.f);
}

bool ACrowd::IsTricked(const FSurfer& S) const { return S.BackLeft > 0.f || Now < S.WrongUntil || Now < S.DizzyUntil || S.Lure || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Slide; }

// ---------------------------------------------------------------- how they move meanwhile

bool ACrowd::MoveTricked(FSurfer& S, float Dt, float Pace, const FVector2f& Away)
{
	if (Now < S.DizzyUntil && S.DizzyDamage > 0.f && Now >= S.NextBonk)
	{
		// Boards go round and round, and somebody next to them always gets one.
		S.NextBonk = Now + 0.5;
		Gather(S.Flat(), 250.f, TrickCloseScratch);
		int32 Write = 0;
		for (FSurfer* O : TrickCloseScratch) if (O->Id != S.Id) TrickCloseScratch[Write++] = O;
		TrickCloseScratch.SetNum(Write, EAllowShrinking::No);
		if (TrickCloseScratch.Num())
		{
			FSurfer* O = TrickCloseScratch[Dice.RandHelper(TrickCloseScratch.Num())];
			Round->FoamPuff(O->Pos + FVector(0, 0, 120), 0.4f);
			Hurt(*O, S.DizzyDamage * 0.5f, { S.DizzyBy, NAME_None });
			if (S.bDead) return true;
		}
	}
	// One of Norbert's signs. They walk on by themselves, only somewhere else.
	if (FVector2f V; FNorbert::Leads(*Round, S, Dt, Pace, Away, V))
	{
		if (S.Mood == ESurferMood::Slide) return true; // the paint is still wet
		S.Pos.X += V.X * Dt; S.Pos.Y += V.Y * Dt;
		S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(S.Flat(), S.Pos.Z), Dt, 16.f);
		if (V.SizeSquared() > 100.f) S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X))) * FMath::Min(8.f * Dt, 1.f);
		Play(S, V.SizeSquared() > 400.f ? ESurferClip::Run : ESurferClip::Idle, V.SizeSquared() > 400.f ? FMath::Clamp(V.Size() / 400.f, 0.4f, 1.6f) : 1.f);
		if (!IsOffRoad(S)) S.Along = Nearest(S, 12.f);
		if (S.Mood != OnTheWay(S)) SetMood(S, OnTheWay(S));
		return true;
	}
	const bool bBack = S.BackLeft > 0.f, bWrong = Now < S.WrongUntil;
	if (!bBack && !bWrong) return false;

	const float Run = Pace * (bBack ? Round->Rule(WB_HOT_NAME("TurnSpeed")) : 1.f);
	const FVector2f To = BackFrom(S, 2.5f) - S.Flat();
	const FVector2f V = To.GetSafeNormal() * Run + Away;
	S.Pos.X += V.X * Dt; S.Pos.Y += V.Y * Dt;
	S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(S.Flat(), S.Pos.Z) + S.Lift, Dt, S.Info->bFlies ? 5.f : 16.f);
	S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))) * FMath::Min(9.f * Dt, 1.f);
	Play(S, ESurferClip::Run, 1.35f);
	if (bBack) S.BackLeft = FMath::Max(S.BackLeft - Run * Dt / 100.f, 0.f);
	if (IsOffRoad(S)) { if (To.Size() < 60.f) { S.BackLeft = 0.f; S.WrongUntil = 0; } } // a wall or the sea behind them
	else if (!S.Info->bFlies)
	{
		S.Along = Nearest(S, 12.f);
		// Back at the very start there is nowhere left to run.
		if (S.Along < 3.f) { S.BackLeft = 0.f; S.WrongUntil = 0; }
	}
	if (S.BackLeft <= 0.f && Now >= S.WrongUntil && S.Mood != OnTheWay(S)) SetMood(S, OnTheWay(S));
	return true;
}
