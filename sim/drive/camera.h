// The player's camera, ABuggyPawn::MoveCamera without its shaking, so a picture shows what the player would see.
#pragma once
#include "car.h"

struct Camera {
	FVector dir, eye, look, focus; double pull = 1, air = 0, slope = 0, lift = 0, fov = 90, back = 0; bool cut = true;
	void move(const Body& c, double Dt) {
		const UBuggyTuning& T = c.T; const FBuggyState& S = c.S.State; const FVector Car = c.B.x, Vel = c.B.v; const double Speed = Vel.Size2D() * .01; const bool bAir = S.GroundedWheels == 0 && S.AirTime > .12;
		const FVector Nose = c.nose().GetSafeNormal2D(), Going = Vel.GetSafeNormal2D(); if (cut) dir = Speed > 4 && (Going | Nose) > 0 ? (Going * .62 + Nose * .38).GetSafeNormal2D() : Nose;
		back = S.ForwardSpeed < -150 && !bAir ? back + Dt : 0; FVector Want = dir;
		if (bAir) { if (Speed > 3 && (Going | dir) > -.3) Want = Going; } else if (back > 1.1) Want = -Nose; else if (Speed > 4 && (Going | Nose) > 0) Want = (Going * .62 + Nose * .38).GetSafeNormal2D(); else if (back <= 0) Want = Nose;
		const double Rate = T.CamTurn * (bAir ? .55 : FMath::Clamp(Speed / 9, .35, 1.)), Yaw = FMath::FindDeltaAngleDegrees(dir.Rotation().Yaw, Want.Rotation().Yaw); dir = dir.RotateAngleAxis(FMath::Clamp(Yaw * (1 - std::exp(-Rate * Dt)), -230 * Dt, 230 * Dt), FVector::UpVector);
		if (cut) { focus = Car; pull = 1; air = slope = 0; } focus.X = Car.X; focus.Y = Car.Y; focus.Z += (Car.Z - focus.Z) * (1 - std::exp(-(bAir ? 5.5 : 9) * Dt)); focus.Z = FMath::Clamp(focus.Z, Car.Z - 190, Car.Z + 190);
		const double Slope = bAir ? FMath::Clamp(Vel.Z / 1400, -1., 1.) * 10 : std::asin(FMath::Clamp(FVector::VectorPlaneProject(dir, S.GroundNormal).GetSafeNormal().Z, -1., 1.)) / RAD * .55; slope = cut ? Slope : FMath::FInterpTo(slope, Slope, Dt, 2.6); air = FMath::FInterpTo(air, bAir, Dt, bAir ? 2.2 : 3.5);
		const double Fast = FMath::Clamp(Speed / T.TopSpeed, 0., 1.), Dist = (T.CamDistance + .7 * Fast + 1.5 * air + (S.bBoosting ? .5 : 0)) * 100, Tilt = slope * RAD; const FVector Aim = focus + FVector(0, 0, 70), Back = -(dir * std::cos(Tilt) + FVector::UpVector * std::sin(Tilt)); FVector Eye = focus + Back * Dist + FVector(0, 0, T.CamHeight * 100);
		const double Closest = std::max(.2, .2 + .0035 * (c.C.Hull.X - 158)); FHitResult H; const auto Room = [&](const FVector& Shift, double Ball, double Least) { return c.W.sweep(H, Aim + Shift, Eye - Aim, Ball, true) ? std::max(H.Time, Least) : 1.; };
		const double Pull = Room({}, 35, Closest); double Soon = 1; const FVector Next = Vel * .25; if (!cut && !c.W.sweep(H, Aim, Next, 0, true)) Soon = Room(Next, 60, std::max(.3, Closest));
		pull = cut ? Pull : Pull < pull ? FMath::FInterpTo(pull, Pull, Dt, 18) : Soon < pull ? FMath::FInterpTo(pull, Soon, Dt, 6) : FMath::FInterpTo(pull, std::min(Pull, Soon), Dt, 2.5); Eye = Aim + (Eye - Aim) * pull;
		double Lift = 0; if (c.W.sweep(H, Eye + FVector(0, 0, 45), FVector(0, 0, -135), 0, true) && H.ImpactNormal.Z > .3) Lift = std::max(H.ImpactPoint.Z + 90 - Eye.Z, 0.); lift = cut ? Lift : FMath::FInterpTo(lift, Lift, Dt, Lift > lift ? 14 : 4); Eye.Z += lift;
		eye = Eye; look = Aim + dir * (180 + 160 * Fast) + FVector(0, 0, (Car.Z - focus.Z) * .55);
		const double Fov = S.bBoosting ? T.CamFov + (T.CamFovBoost - T.CamFov) * T.CamWiden : T.CamFov + (T.CamFovFast - T.CamFov) * T.CamWiden * std::pow(FMath::Clamp(Speed / T.BoostTopSpeed, 0., 1.), 1.3); fov = cut ? Fov : FMath::FInterpTo(fov, Fov, Dt, S.bBoosting ? 5 : 2.6); cut = false;
	}
};
