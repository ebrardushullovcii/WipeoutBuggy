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
		if (T.Kind == "BellyFlop" && FCarTrick::HopHigh <= 0.f) Jump(Game, Car, Player, Dt);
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
		// He knows a flop is coming when he jumps, so then his thumb is already on the button.
		Look = T.Kind == "BellyFlop" ? .05f : .15f + .5f * (1.f - Player.Skill) * Dice.FRandRange(.5f, 1.5f);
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

	/** A place where the truck once took off, which way, and how far on it comes down if he flops. In cm. */
	struct FJump { FVector At; FVector2f Way; float Far; int32 Misses = 0; };
	TArray<FJump> Jumps;
	FJump Off;
	int32 To = INDEX_NONE, Leg = 0;
	float AirBefore = 0.f, Trying = 0.f, NextJump = 0.f;

	static int32 People(const ARoundGame& Game, const FVector2f& At, float Reach)
	{
		int32 N = 0;
		for (const FSurfer& S : Game.Surfers->Surfers) if (!S.bDead && !S.bOurs && !S.bUnder && FVector2f::DistSquared(S.Flat(), At) < Reach * Reach) N += S.Info->bBoss ? 6 : 1;
		return N;
	}

	/** A flop needs a jump. So he remembers every bump and ramp that threw the truck up, and with a full button he takes a run at one when there are people to land on. */
	void Jump(ARoundGame& Game, ABuggyPawn& Car, ARoundTest& Player, float Dt)
	{
		const FBuggyState& B = Car.GetState();
		const FVector At = Car.GetActorLocation();
		const FVector2f Me(At.X, At.Y), V(B.Velocity.X, B.Velocity.Y);
		const float Air = B.GroundedWheels == 0 ? B.AirTime : 0.f;
		if (Air > 0.f && AirBefore <= 0.f) Off = { At, V.GetSafeNormal(), FMath::Clamp(V.Size() * .35f, 200.f, 900.f) };
		if (Air == 0.f && AirBefore > .3f && Off.Way.SizeSquared() > .5f && Jumps.Num() < 200
			&& !Jumps.ContainsByPredicate([this](const FJump& J) { return FVector::DistSquared(J.At, Off.At) < 400. * 400. && (J.Way.X * Off.Way.X + J.Way.Y * Off.Way.Y) > .8f; })) Jumps.Add(Off);
		AirBefore = Air;
		NextJump -= Dt;
		const auto Done = [&](float Wait) { To = INDEX_NONE; NextJump = Wait; Player.NextDecision = 0.f; };
		const bool bCan = Game.Phase == ERoundPhase::Fighting && Game.Trick.Charge() >= 1.f && !Game.Trick.IsOn() && Car.IsFree() && !Player.bRepair && Player.GoalChest < 0. && !FTow::Load() && Player.Now != TEXT("idle");
		if (To == INDEX_NONE)
		{
			if (!bCan || NextJump > 0.f || B.GroundedWheels < 3) return;
			NextJump = .5f + .5f * (1.f - Player.Skill);
			float Best = 0.f;
			for (int32 I = 0; I < Jumps.Num(); ++I)
			{
				const FJump& J = Jumps[I];
				const float Way = FVector2f::Distance(Me, RunUp(J));
				if (J.Misses > 4 || Way > 6500.f || FMath::Abs(J.At.Z - At.Z) > 1500.) continue;
				const int32 N = People(Game, Lands(J), Game.Trick.Radius * 100.f);
				const float Good = N < 4 ? 0.f : FMath::Min(N, 40) / (1500.f + Way);
				if (Good > Best) { Best = Good; To = I; }
			}
			if (To == INDEX_NONE) return;
			Leg = 0; Trying = 0.f;
		}
		FJump& J = Jumps[To];
		Trying += Dt;
		if (!bCan) return Done(1.f);
		if (Trying > 11.f) { ++J.Misses; return Done(2.f); }
		const FVector2f Spot(J.At.X, J.At.Y), D = Spot - Me;
		const float Ahead = D.X * J.Way.X + D.Y * J.Way.Y, Side = FMath::Abs(D.X * -J.Way.Y + D.Y * J.Way.X);
		const FVector Nose = Car.GetActorForwardVector();
		if (Leg == 0 && (FVector2f::Distance(Me, RunUp(J)) < 450.f || (Ahead > 900.f && Side < 250.f && Nose.X * J.Way.X + Nose.Y * J.Way.Y > .85f))) Leg = 1;
		if (Leg == 1 && Ahead < -700.f && B.GroundedWheels > 2) { ++J.Misses; return Done(1.5f); }
		Player.Goal = Leg ? Spot + J.Way * 2500.f : RunUp(J); Player.bGoal = true; Player.Orbit = 0.f; Player.NextDecision = Player.Clock + 1.f;
	}
	static FVector2f RunUp(const FJump& J) { return FVector2f(J.At.X, J.At.Y) - J.Way * 1600.f; }
	static FVector2f Lands(const FJump& J) { return FVector2f(J.At.X, J.At.Y) + J.Way * J.Far; }

	static bool DrivesThrough(FName Kind) { return Kind == "CrowdSurf" || Kind == "FreshCut" || Kind == "DingDing" || Kind == "UglyTakeoff"; }

	/** Enough people where this trick reaches. After six seconds with a full button he is happy with fewer. */
	bool Worth(const ARoundGame& Game, const ABuggyPawn& Car) const
	{
		const FName Kind = Game.Trick.Kind;
		const FBuggyState& B = Car.GetState();
		const float Radius = Game.Trick.Radius, Speed = B.Velocity.Size2D() / 100.f;
		const bool bAir = B.GroundedWheels == 0;
		if (Kind == "BellyFlop" ? bAir ? B.AirTime < .15f : FCarTrick::HopHigh <= 0.f : bAir) return false;
		if (Kind == "Wheelie" && B.ForwardSpeed < (FCarTrick::WheelieFrom + .5f) * 100.f) return false;
		// How far, how wide to each side, and whether only ahead. In metres.
		float Far = Radius, Wide = Radius; bool bAhead = false;
		if (Kind == "CrowdSurf" || Kind == "FreshCut" || Kind == "DingDing") { Far = 22.f; Wide = 8.f; bAhead = true; }
		else if (Kind == "UglyTakeoff") { Far = 22.f; Wide = Radius; bAhead = true; }
		else if (Kind == "ParasolBrake") bAhead = true;
		else if (Kind == "RedCarpet") { Wide = 2.5f; bAhead = true; }
		else if (Kind == "Hairball") { Far = 24.f; Wide = 3.5f; bAhead = true; }
		else if (Kind == "Wheelie") Far = Wide = 30.f;
		else if (Kind == "BellyFlop" && !bAir) { Far = 17.f; Wide = 12.f; bAhead = true; }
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
