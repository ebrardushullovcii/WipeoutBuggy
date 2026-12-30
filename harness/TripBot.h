#pragma once
// Drives Road Trip like somebody at the keyboard would: looks some metres ahead, picks a way, and takes a card now and then. For the runs in TripRuns.cpp and for the page in web/.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "RoadTrip.h"

struct FTripBot
{
	/** still: hands off. straight: full gas and nothing else. shy: keeps away from everybody. ram: only crowds count. player: stars, chests and crowds, and away from what's big. */
	FName Who = "player";
	float Steer = 0.f, Think = 0.f, Hold = 0.f, Wait = 0.f, Back = 0.f, Slow = 0.f;
	FRandomStream Dice = FRandomStream(1);

	void Drive(ARoadTrip& Trip, float Dt)
	{
		ABuggyPawn& Car = *Trip.Buggy; FBuggyInput& In = Car.AutoInput; Car.bAutoDrive = true; In = FBuggyInput();
		if (Trip.bAtFinish) { Trip.Press(EKeys::Enter); return; }
		if (Trip.Loot()->IsPicking()) { if ((Wait += FApp::GetDeltaTime()) > 1.f) { Wait = 0.f; const int32 N = Trip.Loot()->Offers().Num(); Trip.Choose(Trip.Loot()->Asks().Num() ? 0 : Trip.Loot()->IsFullChest() ? 0 : N ? Dice.RandRange(0, N - 1) : 0); } return; }
		if (Who == "still") return;
		const FBuggyState& S = Car.GetState(); In.Throttle = 1.f;
		if (Who == "straight") { In.bBoost = S.Boost > .3f; return; }
		const float Pace = S.Velocity.Size2D() * .01f;
		// Wedged in a crowd: back out, turning.
		Slow = Pace < 2.5f && S.GroundedWheels ? Slow + Dt : 0.f; if (Slow > 1.2f) { Back = .9f; Slow = 0.f; } if ((Back -= Dt) > 0.f) { In.Throttle = -1.f; In.Steer = -1.f; return; }
		if ((Think -= Dt) <= 0.f)
		{
			Think = .15f; const FVector At = Car.GetActorLocation(); const double Yaw = FMath::DegreesToRadians(Car.GetActorRotation().Yaw); float Best = -1e9f;
			for (int32 k = -4; k <= 4; ++k)
			{
				const double A = Yaw + k * .22; const FVector2f F(std::cos(A), std::sin(A)), P(At.X, At.Y); float Worth = -.35f * FMath::Abs(k) + .25f * (FMath::Sign(k) == FMath::Sign(Steer));
				for (const float M : { 7.f, 14.f, 23.f })
				{
					const FVector2f Q = P + F * (M * 100.f); const float Near = 10.f / (M + 3.f); int32 Small = 0, Big = 0;
					Trip.Crowd()->Near(Q, 420.f, [&](const FSurfer& X) { (X.Info->bBoss || X.MaxHealth > 150.f ? Big : Small)++; });
					// A few are prey. A wall of them stops the car.
					if (Who == "shy") Worth -= Near * (Small + 6 * Big); else Worth += Near * ((Who == "ram" ? .6f : .3f) * FMath::Min(Small, 5) - .35f * FMath::Max(Small - 7, 0) - 3.f * Big);
				}
				if (Who != "ram") for (const FXpDrop& D : Trip.Stars()) { const FVector2f To = FVector2f(D.At.X, D.At.Y) - P; const float L = To.Size(); if (L < 3000.f && L > 100.f) Worth += .5f * FMath::Max(0.f, FVector2f::DotProduct(To / L, F) - .93f) * 14.f * 800.f / (L + 500.f); }
				if (Who == "player") for (const FChest& B : Trip.Loot()->Chests()) { const FVector2f To = FVector2f(B.At.X, B.At.Y) - P; const float L = To.Size(); if (L < 9000.f && L > 100.f) Worth += 3.f * FMath::Max(0.f, FVector2f::DotProduct(To / L, F) - .8f) * 5.f; }
				if (Worth > Best) { Best = Worth; Steer = k * .25f; }
			}
		}
		In.Steer = FMath::Clamp(Steer, -1.f, 1.f); In.bBoost = S.Boost > .45f || (S.bBoosting && S.Boost > .08f);
	}
};
