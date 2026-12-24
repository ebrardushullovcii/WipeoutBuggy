#pragma once

#include "BuggyPawn.h"

/**
 * What the driver needs to see: where the car is about to be, and the view from the camera to there.
 * Weapons ask it before they put something big somewhere, and fade what gets in between.
 */
class FDriversView
{
public:
	/** F1: how many seconds ahead of the car big things keep out of the way, and how much is left of whatever hides the road. */
	static inline float Ahead = 3.2f, Left = 0.22f;
	static inline bool bFade = true;

	explicit FDriversView(const ABuggyPawn& Car)
	{
		const FBuggyState& S = Car.GetState();
		At = Car.GetActorLocation(); Eye = Car.CameraSpot();
		const FVector Flat = S.Velocity * FVector(1, 1, 0);
		// Standing still, it might leave any moment.
		Pace = FMath::Max(Flat.Size(), 900.);
		Way = Flat.Size() > 300. ? Flat.GetSafeNormal() : Car.GetActorForwardVector().GetSafeNormal2D();
		Turn = S.GroundedWheels > 0 ? FMath::RadiansToDegrees(float(S.AngularVelocity.Z)) : 0.f;
		if (FMath::Abs(Turn) < 4.f) Turn = 0.f;
		Turn = FMath::Clamp(Turn, -110.f, 110.f);
	}

	/** Where the car will be. Share 1: it keeps turning like now, 0: it lets go of the wheel. Before 0 it's where the camera flies. */
	FVector Path(float Seconds, float Share = 1.f) const
	{
		if (Seconds <= 0.f) return At + Way * (Pace * Seconds);
		const double R = FMath::DegreesToRadians(double(Turn) * Share);
		if (FMath::Abs(R) < 0.02) return At + Way * (Pace * Seconds);
		const double A = FMath::Min(FMath::Abs(R) * Seconds, 2. * PI) * FMath::Sign(R), Round = Pace / R;
		return At + Way * (Round * FMath::Sin(A)) + FVector(-Way.Y, Way.X, 0) * (Round * (1. - FMath::Cos(A)));
	}

	/** Metres of free space between the car's way and something this big, in cm. Below 0 it's in the way. */
	double Room(const FVector& Mid, double Radius, FVector* Closest = nullptr) const
	{
		double Best = 1e30;
		for (int32 k = 0; k < 3; ++k)
			for (float T = -0.6f; T <= Ahead; T += 0.2f)
			{
				// Three ways: like now, straight on, and turning half as much.
				const FVector P = Path(T, k * 0.5f);
				if (const double D = FVector::Dist2D(P, Mid); D < Best) { Best = D; if (Closest) *Closest = P; }
			}
		return Best - Radius - CarHalf;
	}

	/** 0 straight ahead of the camera, 1 behind it. */
	double Behind(const FVector& Mid) const { return 0.5 - 0.5 * ((Mid - At).GetSafeNormal2D() | Way); }

	/** Whether something this big stands between the camera and the car, or the road the car is about to take. */
	bool Hides(const FVector& Mid, double Radius) const
	{
		if (FVector::Dist(Mid, Eye) < Radius + 250.) return true;
		for (const float T : { 0.f, 0.35f, 0.8f, 1.4f, 2.f })
		{
			const FVector To = Path(T) + FVector(0, 0, 60), Line = To - Eye;
			const double U = ((Mid - Eye) | Line) / FMath::Max(Line.SizeSquared(), 1.);
			if (U > 0. && U < 1. && FVector::Dist(Eye + Line * U, Mid) < Radius) return true;
		}
		return false;
	}

	/** Call it every frame for the Fade of Put(). Seen starts at 1. */
	float Soften(float& Seen, const FVector& Mid, double Radius, float Dt) const
	{
		const float To = bFade && Hides(Mid, Radius) ? Left : 1.f;
		Seen = FMath::FInterpTo(Seen, To, Dt, To < Seen ? 14.f : 5.f);
		return Seen;
	}

	FVector At, Eye, Way;
	double Pace = 0;
	/** Degrees a second, to the right. */
	float Turn = 0;

private:
	static constexpr double CarHalf = 250.;
};
