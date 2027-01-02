// The moving parts of the five cars that are at home somewhere. The same rules as in NewCarLooks.cpp: X is the driver's left, Y is ahead, Z is up, in cm.
// A turn about Aside lifts the front, about Ahead it tips to the left. All limits are from art/five-more-cars/source, inside them nothing touches.
#include "HomeCars.h"

#if defined(WB_NEW_CARS)
#include "BuggyPawn.h"
#include "NewCarLooks.h"

void FNewCarLooks::MoveHome(ABuggyPawn& Pawn, float Dt)
{
	const FVector Aside(1, 0, 0), Ahead(0, 1, 0), Upward(0, 0, 1);
	const auto Turn = [](const FVector& Axis, float Degrees) { return FQuat(Axis, FMath::DegreesToRadians(Degrees)); };
	const auto Within = [](float A, float Most) { return FMath::Clamp(A, -Most, Most); };
	// The F1 menu can change what it feels while it drives, and a suitcase feels a belt differently whichever way it points.
	Pawn.FeelHome();

	const FBuggyState& B = Pawn.GetState();
	const FHomeMoves& M = FHomeMoves::Get();
	const float Wild = FHomeMoves::Wild, Gas = FMath::Abs(Pawn.AppliedInput().Throttle), Speed = FMath::Min(FMath::Abs(B.ForwardSpeed) / 1500.f, 1.f);
	const bool bAir = B.GroundedWheels == 0;
	// Everything a trick opens goes up quickly and comes down slowly.
	const float Want = FMath::Max(M.Act, FHomeMoves::Hold);
	Beat = FMath::FInterpTo(Beat, Want, Dt, Want > Beat ? 14.f : 5.f);
	// A push from below, for whatever isn't screwed on.
	const float Rising = float(B.Velocity.Z), Push = Rising - WasRising;
	WasRising = Rising;
	if (Push > 60.f) HatSpeed = FMath::Max(HatSpeed, FMath::Min(Push * .35f, 160.f) * Wild);
	HatSpeed -= 700.f * Dt;
	Hat = FMath::Clamp(Hat + HatSpeed * Dt, 0.f, 14.f);
	if (Hat <= 0.f || Hat >= 14.f) HatSpeed = 0.f;

	if (Car == FHomeCars::Cat)
	{
		// ---- it looks where it goes, and at whatever is below when it flies. Coughing throws the head
		Look = FMath::FInterpTo(Look, B.SteerAngle * .7f, Dt, 7.f);
		const float Cough = Beat * 13.f * FMath::Sin(Clock * 23.f);
		Set("Head", Turn(Upward, Within(Look + 2.f * FMath::Sin(Clock * .7f) * Wild, 24.f)) * Turn(Aside, FMath::Clamp((bAir ? -9.f : 0.f) + 2.f * FMath::Sin(Clock * 1.9f) * Wild - 5.f * Sway.X * Wild + Cough, -14.f, 14.f)));
		// The tail says what it thinks: slow and wide when nothing happens, quick when it hunts, and up for balance in a drift.
		Pedal = FMath::Fmod(Pedal + Dt * (1.6f + 5.f * Speed + 6.f * Beat), 200.f * PI);
		Set("Tail", Turn(Ahead, Within((10.f + 6.f * Speed) * FMath::Sin(Pedal) * Wild - 14.f * Sway.Y * Wild, 20.f)) * Turn(Upward, Within(12.f * FMath::Sin(Pedal * .5f) * Wild, 14.f)));
	}
	else if (Car == FHomeCars::Harvester)
	{
		// ---- the reel turns with the road, a bit faster than the wheels, and races while it sprays
		Pedal = FMath::Fmod(Pedal + Dt * (.8f + float(B.ForwardSpeed) / 100.f * 1.1f + 16.f * Beat), 2.f * PI);
		Set("Reel", FQuat(Aside, -Pedal));
		// The heap hops with every bump, and boils over during the trick.
		const float Pops = (.6f + 1.2f * Gas + 5.f * Beat) * FMath::Abs(FMath::Sin(Clock * (13.f + 9.f * Beat))) * FMath::Min(Wild, 2.f);
		const float Up = FMath::Min(Hat * .6f + Pops, 12.f);
		Set("Popcorn", Turn(Ahead, Within(-3.f * Sway.Y * Wild, 4.f)) * Turn(Aside, Within(-3.f * Sway.X * Wild, 4.f)), FVector(0, 0, Up), FVector(1.f, 1.f, 1.f + Up * .012f));
	}
	else if (Car == FHomeCars::Piano)
	{
		// ---- the lid stands open at 56 degrees. It claps on bumps, and a high note blows it all the way up
		const float Open = FMath::Clamp(-Hat * 1.6f + 2.f * FMath::Sin(Clock * 9.f) * Gas * Wild - 5.f * Sway.Y * Wild + 26.f * Beat, -24.f, 28.f);
		Set("Lid", Turn(Ahead, -Open));
		// The metronome keeps time with the engine, and nobody keeps time with the metronome.
		Pedal = FMath::Fmod(Pedal + Dt * (3.4f + 7.f * Speed + 9.f * Beat), 2.f * PI);
		Set("Pendulum", Turn(Ahead, Within(24.f * FMath::Sin(Pedal) * FMath::Min(Wild, 1.2f), 28.f)));
	}
	else if (Car == FHomeCars::Luggage)
	{
		// ---- never quite shut. Bumps open it a bit, the trick all the way
		const float Open = FMath::Clamp(3.f + Hat * 1.1f + 3.f * Speed * FMath::Abs(FMath::Sin(Clock * 17.f)) * Wild + 92.f * Beat, 0.f, 96.f);
		Set("Lid", Turn(Aside, -Open));
		Set("Tag", Turn(Ahead, Within((10.f * Sway.Y + 9.f * Speed * FMath::Sin(Clock * 11.f)) * Wild, 34.f)) * Turn(Aside, -FMath::Clamp((26.f * Speed - 14.f * Sway.X) * Wild, 0.f, 48.f)));
	}
	else if (Car == FHomeCars::Saucer)
	{
		// ---- the spoon stirs by itself, wider when somebody is in a hurry
		Pedal = FMath::Fmod(Pedal + Dt * (2.f + 5.f * Speed + 12.f * Beat), 2.f * PI);
		const float Wide = (3.f + 4.f * Speed + 5.f * Beat) * FMath::Min(Wild, 1.5f);
		Set("Spoon", Turn(Aside, Within(Wide * FMath::Sin(Pedal), 12.f)) * Turn(Ahead, Within(Wide * FMath::Cos(Pedal), 12.f)));
		Set("TeaTag", Turn(Aside, Within((14.f * Sway.X + 8.f * Speed * FMath::Sin(Clock * 6.f)) * Wild, 26.f)));
	}
}
#endif
