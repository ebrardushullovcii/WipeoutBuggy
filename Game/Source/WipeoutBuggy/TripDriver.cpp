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
	// A red light. Everybody brakes, even a test driver.
	for (const FTripDanger& D : Trip.Enemies().Dangers) if (D.bStill && !D.bDone && D.Lands - Trip.Crowd()->Clock() < 1.1) { Slow = 0.f; In.Throttle = Pace > 1.5f ? -1.f : 0.f; Car.LatchAutoInput(); return; }
	if ((Back -= Dt) > 0.f) { In.Throttle = -1.f; In.Steer = -Side; Car.LatchAutoInput(); return; }
	if ((Think -= Dt) <= 0.f)
	{
		Think = .12f;
		const FVector At = Car.GetActorLocation();
		const FVector2f P(At.X, At.Y);
		const double Yaw = FMath::DegreesToRadians(Car.GetActorRotation().Yaw), Clock = Trip.Crowd()->Clock();
		// The next hump that lies more or less ahead. Up there with a boost the car flies.
		if ((Look -= Think) <= 0.f)
		{
			Look = .6f; bHump = false;
			TArray<TPair<FVector2D, int32>> Humps;
			Trip.Land->HumpsIn(FVector2D(P) - FVector2D(9000., 9000.), 18000., Humps);
			double Nearest = 9000.;
			for (const TPair<FVector2D, int32>& Pair : Humps)
			{
				const FVector2D Way = Pair.Key - FVector2D(P);
				if (Way.Size() < Nearest && (Way.X * FMath::Cos(Yaw) + Way.Y * FMath::Sin(Yaw)) > .55 * Way.Size()) { Nearest = Way.Size(); Hump = Pair.Key; bHump = true; }
			}
		}
		const FVector2f Up = FVector2f(Hump) - P;
		bRunUp = bHump && !Trip.BossId && Up.Size() < 3000.f && FVector2f::DotProduct(Up.GetSafeNormal(), FVector2f(FMath::Cos(Yaw), FMath::Sin(Yaw))) > .8f;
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
				Trip.Crowd()->Near(P + F * (M * 100.f), 420.f, [&](const FSurfer& X) { if (!(X.Info->bBoss && Trip.Enemies().OpenBoss())) ++(X.Info->bBoss || X.MaxHealth > 150.f ? Big : Small); });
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
			if (Home != INDEX_NONE) for (const float M : { 30.f, 60.f, 100.f }) Worth += 6.f * (Trip.Land->MixAt(FVector2D(P + F * (M * 100.f))).Main == Home);
			if (bHump && !Trip.BossId && Up.Size() > 500.f) Worth += 3.5f * FVector2f::DotProduct(Up.GetSafeNormal(), F);
			// A boss is what everybody drives at, until he fills the bumper. Then around him.
			if (const FSurfer* Boss = Trip.Crowd()->Find(Trip.BossId))
			{
				const FVector2f To = Boss->Flat() - P;
				const float L = To.Size() * .01f, Toward = FVector2f::DotProduct(To.GetSafeNormal(), F);
				if (Trip.Enemies().OpenBoss()) Worth += 24.f * Toward;
				else Worth += L > 16.f ? 4.f * Toward : -5.f * FMath::Abs(Toward - .45f);
			}
			// Trees, huts and rocks, as high as the bonnet. What lies flat is a hill, and hills are fun.
			// The look follows the ground, so it also counts where the car comes down after a jump.
			FVector From(P.X, P.Y, Trip.FloorAt(P) + 90.);
			for (const float M : { 9.f, 18.f, 28.f, 38.f })
			{
				const FVector2f There = P + F * (M * 100.f);
				const FVector Ends(There.X, There.Y, Trip.FloorAt(There) + 90.);
				FHitResult Hit;
				if (Car.GetWorld()->LineTraceSingleByObjectType(Hit, From, Ends, FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(TripDriver), false, &Car)) && Hit.ImpactNormal.Z < .6)
				{
					Worth -= 15.f * (1.f - float(FVector::Dist2D(At, Hit.ImpactPoint)) / 4200.f) + 2.f;
					break;
				}
				From = Ends;
			}
			if (Worth > Best) { Best = Worth; Steer = k * .25f; }
		}
	}
	// A hand on a wheel takes a moment to get there.
	Hand = FMath::FInterpTo(Hand, FMath::Clamp(Steer, -1.f, 1.f), Dt, 9.f);
	if (FMath::Abs(Hand) > .2f) Side = FMath::Sign(Hand);
	Rest -= Dt;
	Next += Dt;
	const bool bAsks = FMath::Abs(Steer) >= .5f, bWants = DriftEvery > 0.f && Next > DriftEvery;
	if (Slide <= 0.f && Rest <= 0.f && Pace > 13.f && S.GroundedWheels > 2 && (bAsks || bWants) && !bRunUp) { Slide = bAsks ? .75f : 1.f; Rest = 2.6f; Next = 0.f; }
	In.Steer = Hand;
	if (Slide > 0.f)
	{
		Slide -= Dt;
		Slid += Dt;
		In.Steer = Side * FMath::Max(FMath::Abs(Hand), .8f);
		In.bDrift = true;
	}
	In.bBoost = Slide <= 0.f && !Trip.BossId && ((bRunUp ? S.Boost > .05f : S.Boost > (bHump ? .6f : .45f)) || (S.bBoosting && S.Boost > .08f));
	Car.LatchAutoInput();
}
