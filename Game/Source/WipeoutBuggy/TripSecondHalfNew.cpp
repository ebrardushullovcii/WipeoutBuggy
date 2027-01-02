// The second halves of Rigged Rita, Red Light Fred and Lefty. What they share with the others is in TripSecondHalf.cpp.
#include "TripSecondHalf.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripFoes.h"
#include "TripSettings.h"

namespace
{
	const FLinearColor Blue(.1f, .7f, 1.f), Gold(1.f, .8f, .1f);
	FVector2f Way2(const FVector& V) { return FVector2f(float(V.X), float(V.Y)); }
	FVector2f Across2(const FVector2f& V) { return FVector2f(-V.Y, V.X); }
	float Turn2(const FVector2f& V) { return FMath::Atan2(V.Y, V.X); }
	float WarnOf(const FTripSecondHalfInfo& Row) { return FMath::Max(Row.Warn * TripSettings::SecondHalfWarn, .55f); }
	float HitOf(const FTripSecondHalfInfo& Row) { return FMath::Max(Row.Damage * TripSettings::SecondHalfPower, 0.f); }
}

void FTripSecondHalf::BeginNew(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	const FVector2f Here = Foes.Soon(Trip, 0.f), To = Here - S.Flat(), Aim = To.IsNearlyZero() ? FVector2f(1.f, 0.f) : To.GetSafeNormal();
	H.Angle = 0.f;
	if (S.Info->Name == "RiggedRita")
	{
		// Everybody knows how to win at these machines. Once from the left, once from the right, and once more.
		for (int32 i = 0; i < 3; ++i) H.bAlive[i] = true;
		H.Dir[0] = Aim; H.Beat = 1.2f;
	}
	else if (S.Info->Name == "RedLightFred") H.Beat = 2.4f;
	else
	{
		// The end of the thread lies on the car's way.
		const FVector2f Motion = Way2(Trip.Car()->GetState().Velocity), Way = Motion.SizeSquared() > 350.f * 350.f ? Motion.GetSafeNormal() : -Aim;
		H.bAlive[0] = true; H.Spot[0] = Here + Way * 2200.f; H.Beat = 2.f;
	}
}

bool FTripSecondHalf::GoNew(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row, float Dt)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	ACrowd& C = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	const FName Boss = S.Info->Name;
	const FVector2f Here = Foes.Soon(Trip, 0.f), Motion = Way2(Trip.Car()->GetState().Velocity), To = Here - S.Flat();
	const float Speed = Motion.Size(), Far = To.Size(), Warn = WarnOf(Row), Scale = FMath::Max(TripSettings::Warning, .1f), Goal = FMath::Max(Row.Extra, .1f) * 100.f;
	const auto Ground = [&](const FVector2f& P, float Up) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); };
	const auto Won = [&](int32 Stars, const TCHAR* Line) { Finish(Trip, Foes, S, B, Row); RewardAnswer(Trip, Foes, S, B, Row, Stars, .35f, true, Line); };
	// How far it is, as a ring of lights around the boss that fills up.
	const auto Lights = [&](float Part, const FLinearColor& Now)
	{
		for (int32 i = 0; i < 16; ++i) { const float A = i * UE_TWO_PI / 16.f; const bool bDone = i < 16.f * Part; Fx.Disc(Ground(S.Flat() + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 620.f, 15.f), bDone ? 95.f : 60.f, bDone ? Gold : Now, bDone ? .95f : .5f); }
	};

	if (Boss == "RiggedRita")
	{
		// She stands still and doesn't turn, so her two sides stay where they are.
		Foes.Walk(Trip, S, H.Dir[0], 0.f, Dt); S.Yaw = FMath::RadiansToDegrees(Turn2(H.Dir[0]));
		C.Play(S, ESurferClip::SpecialLoop); C.Wear(S, .15f, .2f);
		const int32 Next = H.bAlive[0] ? 0 : H.bAlive[1] ? 1 : 2;
		const float Hand = Next % 2 ? 1.f : -1.f;
		for (int32 i = 0; i < 3; ++i) H.Spot[i] = S.Flat() + Across2(H.Dir[0]) * (Hand * 900.f);
		Fx.Disc(Ground(H.Spot[Next], 12.f), Row.Radius * 100.f, Blue, .5f);
		Fx.Beam(Ground(H.Spot[Next], 30.f), Ground(H.Spot[Next], 420.f), 50.f, Blue, .5f);
		Lights(Next / 3.f, FLinearColor(1.f, .35f, .8f));
		if (FVector2f::Distance(Here, H.Spot[Next]) < Row.Radius * 100.f + 120.f && Speed > 400.f)
		{
			H.bAlive[Next] = false; Trip.TakeStars(4, 0); Trip.Car()->Shake(.35f);
			Fx.Burst(S.Pos + FVector(0, 0, 500), 26, 1.3f, FLinearColor(1.f, .35f, .8f), Gold, .7f); Trip.Noise(Next == 2 ? "trip_rita_shaken#3" : Next ? "trip_rita_shaken#2" : "trip_rita_shaken#1", S.Pos);
			if (Next == 2) Won(7, TEXT("TILT!   /   Three prizes at once"));
			else Trip.Say(Next ? TEXT("Once more!") : TEXT("And now the other side!"), true);
			return true;
		}
		if (H.Beat <= 0.f)
		{
			// Meanwhile the claw tries its luck. It looks a bit ahead, so nobody has to fear it at her side.
			H.Beat = 2.9f;
			Foes.Mark(Trip, FTripDanger::EKind::Circle, Foes.Soon(Trip, Warn) + FVector2f(Trip.Dice.FRandRange(-300.f, 300.f), Trip.Dice.FRandRange(-300.f, 300.f)), 380.f, Warn / Scale, HitOf(Row), Boss, S.Id).Kick = 500.f;
		}
		return true;
	}

	if (Boss == "RedLightFred")
	{
		// The oldest game in the street: only at green you get anywhere. Red comes with a warning, and whoever is still driving then loses some of it.
		Foes.Walk(Trip, S, To.GetSafeNormal(), Far > 2600.f ? 800.f : 0.f, Dt);
		C.Play(S, ESurferClip::SpecialLoop); C.Wear(S, .15f, .2f);
		if (H.Fuse[0] > 0.f)
		{
			if ((H.Fuse[0] -= Dt) <= 0.f)
			{
				const bool bDrove = Speed > FTripDanger::Stands && Trip.Car()->GetState().GroundedWheels;
				H.Angle = bDrove ? H.Angle * .6f : H.Angle + Goal * .2f;
				H.Beat = 2.6f; Trip.Say(bDrove ? TEXT("That was red!") : TEXT("Green!   /   Go, go, go!"), true);
				if (!bDrove) Trip.Car()->AddBoost(.25f);
				else Trip.Noise("trip_fred_fail", S.Pos);
			}
		}
		else
		{
			if (Far < 4500.f) H.Angle += Speed * Dt;
			if (H.Beat <= 0.f)
			{
				FTripDanger& D = Foes.Mark(Trip, FTripDanger::EKind::Circle, Here, 560.f, Warn / Scale, HitOf(Row), Boss, S.Id);
				D.Kick = 400.f; D.bStill = true; H.Fuse[0] = float(D.Lands - D.Born) + .05f; Trip.Noise("trip_fred_red", S.Pos);
			}
		}
		const FLinearColor Now = H.Fuse[0] > 0.f ? FLinearColor(1.f, .12f, .08f) : FLinearColor(.25f, 1.f, .35f);
		Lights(FMath::Min(H.Angle / Goal, 1.f), Now);
		Fx.LightBeam(S.Pos + FVector(0, 0, 900), Ground(Here, 20.f), 130.f, Now, .5f, .25f);
		if (H.Angle >= Goal && H.Fuse[0] <= 0.f) Won(8, TEXT("Green wave!   /   He has never seen one"));
		return true;
	}

	if (Boss == "Lefty")
	{
		// A loose thread. Everybody knows that you shouldn't, and everybody does.
		Foes.Walk(Trip, S, To.GetSafeNormal(), 0.f, Dt);
		C.Play(S, H.bAlive[0] ? ESurferClip::SpecialLoop : ESurferClip::Cheer); C.Wear(S, .15f, .2f);
		const FVector Foot = Ground(S.Flat(), 120.f);
		const FLinearColor Wool(.25f, .85f, .75f);
		if (H.bAlive[0])
		{
			if (Speed > 350.f && FVector2f::DotProduct(H.Spot[0] - Here, Motion / Speed) < -1300.f) H.Spot[0] = Here + Motion / Speed * 2600.f;
			// It lies there in loops, and its end has to be seen from far away.
			FVector2f Was = S.Flat(); const FVector2f Line = H.Spot[0] - Was, Side = Across2(Line.GetSafeNormal());
			for (int32 i = 1; i <= 12; ++i) { const FVector2f P = S.Flat() + Line * (i / 12.f) + Side * (i < 12 ? 160.f * FMath::Sin(i * 1.9f) : 0.f); Fx.Beam(Ground(Was, 22.f), Ground(P, 22.f), 16.f, Wool, .9f); Was = P; }
			Fx.Disc(Ground(H.Spot[0], 12.f), Row.Radius * 100.f, Blue, .5f);
			Fx.Beam(Ground(H.Spot[0], 30.f), Ground(H.Spot[0], 420.f), 50.f, Blue, .5f);
			if (FVector2f::Distance(Here, H.Spot[0]) < Row.Radius * 100.f + 100.f)
			{
				H.bAlive[0] = false; H.ActiveLeft = FMath::Max(H.ActiveLeft, Row.Length * .7f); Trip.TakeStars(3, 0); Trip.Car()->AddBoost(.3f);
				Trip.Noise("trip_lefty_caught", Ground(Here, 0.f)); Trip.Say(TEXT("You've got the thread!   /   Keep driving, he comes undone"), true);
			}
		}
		else
		{
			H.Angle += Speed * Dt;
			const FVector Roof = Trip.Car()->GetActorLocation() + FVector(0, 0, 60), Mid = (Foot + Roof) * .5 + FVector(0, 0, 60.f + 30.f * FMath::Sin(H.Angle * .012f));
			Fx.Beam(Foot, Mid, 18.f, Wool, .95f); Fx.Beam(Mid, Roof, 18.f, Wool, .95f);
			if (FMath::Frac(H.Angle / 900.f) < Speed * Dt / 900.f) { Fx.Burst(S.Pos + FVector(0, 0, 300), 7, .8f, Wool, FLinearColor(1.f, .95f, .8f), .4f); Trip.Noise("trip_lefty_row", S.Pos); }
			Lights(FMath::Min(H.Angle / Goal, 1.f), Wool);
			if (H.Angle >= Goal) { Fx.Burst(S.Pos + FVector(0, 0, 300), 45, 1.6f, Wool, FLinearColor(1.f, .95f, .8f), .5f); Won(7, TEXT("Completely unravelled!")); return true; }
		}
		if (H.Beat <= 0.f && Far > 500.f)
		{
			H.Beat = 3.1f;
			const FVector2f Ahead = Foes.Soon(Trip, Warn * .7f) - S.Flat();
			Foes.Lane(Trip, S.Flat(), Ahead.GetSafeNormal(), FMath::Min(Ahead.Size() + 1500.f, 6000.f), 240.f, Warn / Scale, Boss, S.Id).Damage = HitOf(Row);
		}
		return true;
	}
	return false;
}
