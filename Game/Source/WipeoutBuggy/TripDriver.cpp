#include "TripDriver.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "Engine/World.h"
#include "LootField.h"
#include "RoadTrip.h"

void FTripDriver::Drive(ARoadTrip& Trip, float Dt)
{
	ABuggyPawn& Car = *Trip.Car();
	FBuggyInput& In = Car.AutoInput;
	Car.bAutoDrive = true;
	In = FBuggyInput();
	In.Throttle = 1.f;
	const FBuggyState& S = Car.GetState();
	const float Pace = S.Velocity.Size2D() * .01f;
	// Wedged in a crowd or against something: back out, turning.
	Slow = Pace < 2.5f && S.GroundedWheels ? Slow + Dt : 0.f;
	if (Slow > .8f) { Back = .8f; Slow = 0.f; ++Backed; }
	if ((Back -= Dt) > 0.f) { In.Throttle = -1.f; In.Steer = -Side; Car.LatchAutoInput(); return; }
	if ((Think -= Dt) <= 0.f)
	{
		Think = .12f;
		const FVector At = Car.GetActorLocation();
		const FVector2f P(At.X, At.Y);
		const double Yaw = FMath::DegreesToRadians(Car.GetActorRotation().Yaw), Clock = Trip.Crowd()->Clock();
		float Best = -1e9f;
		for (int32 k = -4; k <= 4; ++k)
		{
			const double A = Yaw + k * .22;
			const FVector2f F(FMath::Cos(A), FMath::Sin(A));
			float Worth = -.35f * FMath::Abs(k) + .25f * (FMath::Sign(float(k)) == FMath::Sign(Steer));
			for (const float M : { 7.f, 14.f, 23.f })
			{
				const float Near = 10.f / (M + 3.f);
				int32 Small = 0, Big = 0;
				Trip.Crowd()->Near(P + F * (M * 100.f), 420.f, [&](const FSurfer& X) { ++(X.Info->bBoss || X.MaxHealth > 150.f ? Big : Small); });
				// A few are prey. A wall of them stops the car.
				Worth += Near * (.3f * FMath::Min(Small, 5) - .35f * FMath::Max(Small - 7, 0) - 3.f * Big);
			}
			for (const FTripDanger& D : Trip.Enemies().Dangers) for (const float M : { 0.f, 6.f, 12.f, 20.f, 30.f })
				if (D.Reaches(P + F * (M * 100.f), Clock + M / FMath::Max(Pace, 6.f) - .25, .5f, 180.f)) Worth -= 9.f;
			for (const FXpDrop& D : Trip.Stars())
			{
				const FVector2f To = FVector2f(D.At.X, D.At.Y) - P;
				const float L = To.Size();
				if (L < 3000.f && L > 100.f) Worth += 5600.f * FMath::Max(0.f, FVector2f::DotProduct(To / L, F) - .93f) / (L + 500.f);
			}
			if (Home != INDEX_NONE) for (const float M : { 40.f, 90.f }) Worth += 2.5f * (Trip.Land->MixAt(FVector2D(P + F * (M * 100.f))).Main == Home);
			// A boss is what everybody drives at, until he fills the bumper. Then around him.
			if (const FSurfer* Boss = Trip.Crowd()->Find(Trip.BossId))
			{
				const FVector2f To = Boss->Flat() - P;
				const float L = To.Size() * .01f, Toward = FVector2f::DotProduct(To.GetSafeNormal(), F);
				Worth += L > 16.f ? 4.f * Toward : -5.f * FMath::Abs(Toward - .45f);
			}
			// Trees, huts and rocks, as high as the bonnet. What lies flat is a hill, and hills are fun.
			FHitResult Hit;
			const FVector From = At + FVector(0, 0, 50), To = From + FVector(F.X, F.Y, .06) * 2600.;
			if (Car.GetWorld()->LineTraceSingleByObjectType(Hit, From, To, FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(TripDriver), false, &Car)) && Hit.ImpactNormal.Z < .6)
				Worth -= 12.f * (1.f - float(FVector::Dist2D(From, Hit.ImpactPoint)) / 2700.f) + 2.f;
			if (Worth > Best) { Best = Worth; Steer = k * .25f; }
		}
	}
	// A hand on a wheel takes a moment to get there.
	Hand = FMath::FInterpTo(Hand, FMath::Clamp(Steer, -1.f, 1.f), Dt, 9.f);
	if (FMath::Abs(Hand) > .2f) Side = FMath::Sign(Hand);
	Rest -= Dt;
	Next += Dt;
	const bool bAsks = FMath::Abs(Steer) >= .5f, bWants = DriftEvery > 0.f && Next > DriftEvery;
	if (Slide <= 0.f && Rest <= 0.f && Pace > 13.f && S.GroundedWheels > 2 && (bAsks || bWants)) { Slide = bAsks ? .75f : 1.f; Rest = 2.6f; Next = 0.f; }
	In.Steer = Hand;
	if (Slide > 0.f)
	{
		Slide -= Dt;
		Slid += Dt;
		In.Steer = Side * FMath::Max(FMath::Abs(Hand), .8f);
		In.bDrift = true;
	}
	In.bBoost = Slide <= 0.f && (S.Boost > .45f || (S.bBoosting && S.Boost > .08f));
	Car.LatchAutoInput();
}
