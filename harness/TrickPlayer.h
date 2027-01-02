#pragma once

/**
 * Presses the trick button the way a sensible player would. The game's own robot never does, so without this every count leaves out the tricks of all sixteen cars.
 * Rounds.cpp asks it once per step. It has dice of its own, so a round in which it never presses plays exactly as one without it.
 */
struct FTrickPlayer
{
	bool bOn = false;
	/** How often it was used and how often the game said no, and for how long the button was full and the trick was running. */
	int32 Pressed = 0, Refused = 0;
	double ReadySeconds = 0, OnSeconds = 0;

	void Start(int32 Seed) { Dice.Initialize(Seed * 7919 + 17); }

	void Step(ARoundGame& Game, ABuggyPawn& Car, ARoundTest& Player, float Dt)
	{
		if (!bOn) return;
		FCarTrick& T = Game.Trick;
		if (bThrough && !T.IsOn()) { Player.Style.KeepAway = KeepsAway; Player.NextDecision = 0.f; bThrough = false; }
		if (Game.Phase != ERoundPhase::Fighting || !T.Exists() || !Car.IsFree() || Player.Now == TEXT("idle")) return;
		if (T.IsOn())
		{
			OnSeconds += Dt;
			// Nobody who knows the motorcycle falls on his back.
			if (T.Kind == "Wheelie" && T.Charge() < .15f) T.Press(Game);
			return;
		}
		if (T.Charge() < 1.f) { Waits = 0.f; return; }
		ReadySeconds += Dt; Waits += Dt;
		if ((Look -= Dt) > 0.f) return;
		Look = .15f + .5f * (1.f - Player.Skill) * Dice.FRandRange(.5f, 1.5f);
		if (FTow::Load() || Player.bRepair || !Worth(Game, Car)) return;
		if (!T.Press(Game)) { ++Refused; return; }
		++Pressed;
		if (!DrivesThrough(T.Kind)) return;
		// It only pays off in the middle of them, so that's where he steers until it's over.
		KeepsAway = Player.Style.KeepAway; Player.Style.KeepAway = 0.f; Player.NextDecision = 0.f; bThrough = true;
	}

private:
	FRandomStream Dice;
	float Look = 0.f, Waits = 0.f, KeepsAway = 7.f;
	bool bThrough = false;

	static bool DrivesThrough(FName Kind) { return Kind == "CrowdSurf" || Kind == "FreshCut" || Kind == "DingDing" || Kind == "UglyTakeoff"; }

	/** Enough people where this trick reaches. After six seconds with a full button he is happy with fewer. */
	bool Worth(const ARoundGame& Game, const ABuggyPawn& Car) const
	{
		const FName Kind = Game.Trick.Kind;
		const FBuggyState& B = Car.GetState();
		const float Radius = Game.Trick.Radius, Speed = B.Velocity.Size2D() / 100.f;
		const bool bAir = B.GroundedWheels == 0;
		if (Kind == "BellyFlop" ? !bAir || B.AirTime < .15f : bAir) return false;
		if (Kind == "Wheelie" && B.ForwardSpeed < (FCarTrick::WheelieFrom + .5f) * 100.f) return false;
		// How far, how wide to each side, and whether only ahead. In metres.
		float Far = Radius, Wide = Radius; bool bAhead = false;
		if (Kind == "CrowdSurf" || Kind == "FreshCut" || Kind == "DingDing") { Far = 22.f; Wide = 8.f; bAhead = true; }
		else if (Kind == "UglyTakeoff") { Far = 22.f; Wide = Radius; bAhead = true; }
		else if (Kind == "ParasolBrake") bAhead = true;
		else if (Kind == "RedCarpet") { Wide = 2.5f; bAhead = true; }
		else if (Kind == "Hairball") { Far = 24.f; Wide = 3.5f; bAhead = true; }
		else if (Kind == "Wheelie") Far = Wide = 30.f;
		const FVector At = Car.GetActorLocation(), Fwd = Car.GetActorForwardVector();
		FVector2f Nose = FVector2f(Fwd.X, Fwd.Y).GetSafeNormal();
		if (Kind == "ParasolBrake" && Speed > 3.f) Nose = FVector2f(B.Velocity.X, B.Velocity.Y).GetSafeNormal();
		const int32 Least = Waits > 6.f ? 4 : 8;
		int32 N = 0;
		for (const FSurfer& S : Game.Surfers->Surfers)
		{
			if (S.bDead || S.bOurs || S.bUnder || (!S.Info->bBoss && Game.Surfers->InAir(S))) continue;
			const FVector2f D = (S.Flat() - FVector2f(At.X, At.Y)) / 100.f;
			if (D.SizeSquared() > Far * Far) continue;
			if (bAhead && ((D.X * Nose.X + D.Y * Nose.Y) < -.5f || FMath::Abs(D.X * -Nose.Y + D.Y * Nose.X) > Wide)) continue;
			// From high up a flop comes down on whoever is under the truck. Everything else needs them on about the same level.
			if (FMath::Abs(S.Pos.Z - At.Z) > (Kind == "BellyFlop" ? 1500.f : 500.f)) continue;
			N += S.Info->bBoss ? Least : 1;
			if (N >= Least) return true;
		}
		return false;
	}
};
