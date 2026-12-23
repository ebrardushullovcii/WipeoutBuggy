#pragma once

#include "WeaponCarPart.h"

/**
 * What the three steady weapons share: Popcorn cannon, Squirt gun and Flip-flop launcher. They shoot often, and always at whoever is closest.
 * Each part on the car has two halves. The foot stays on its place, and the top turns to whoever gets shot at.
 */
class FSteadyAct : public FCarPartAct
{
protected:
	/** Who gets it right now, and the way the top looks in the world. */
	int32 Target = 0;
	float Look = 0.f, Tilt = 0.f;
	/** When it last fired. */
	double Fired = -100;
	FPropMemo Foot, Top;

	void Forget() { Target = 0; Look = Tilt = 0.f; Fired = -100; }

	/** Everybody in reach, the closest first. */
	TArray<FSurfer*> Closest(float Far, const FShot& W) const
	{
		const FVector C = CarAt();
		TArray<FSurfer*> Out = Near(CarFlat(), Far, W);
		Out.Sort([&C](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared(A.Pos, C) < FVector::DistSquared(B.Pos, C); });
		return Out;
	}
	/** The middle of the body, where a shot goes. */
	static FVector Belly(const FSurfer& S) { return S.Pos + Skyward((S.Info->bBoss ? 220.f : 95.f) * S.Size); }

	/** False while it fires from the other place, see AArsenal::FireElsewhere. */
	bool FromCar() const { return Car() && FVector::DistSquared2D(CarAt(), Car()->GetActorLocation()) < FMath::Square(300.); }

	/** Turns the top towards its target, and back to the front when there has been nobody for a while. */
	void TurnTop(float Dt, float MostTilt = 0.f)
	{
		if (!Car()) return;
		const FSurfer* S = Who(Target);
		if (S && !S->bDead)
		{
			const FVector Way = Belly(*S) - PartPlace().GetLocation();
			TurnTo(YawAlong(Way), Dt * 18.f);
			Tilt = FMath::Lerp(Tilt, FMath::Clamp(FMath::RadiansToDegrees(float(FMath::Atan2(Way.Z - 60., Way.Size2D()))), -MostTilt, MostTilt), FMath::Min(Dt * 12.f, 1.f));
		}
		else if (Now() - Fired > 1.2)
		{
			TurnTo(YawAlong(Ahead()), Dt * 4.f);
			Tilt = FMath::Lerp(Tilt, 0.f, FMath::Min(Dt * 4.f, 1.f));
		}
	}
	void TurnTo(float Yaw, float Share) { Look = FMath::UnwindDegrees(Look + FMath::FindDeltaAngleDegrees(Look, Yaw) * FMath::Clamp(Share, 0.f, 1.f)); }

	/** Where the top stands, Up cm above the foot. */
	FTransform TopNow(float Up) const
	{
		const FTransform Part = PartNow();
		const FVector Way = Part.InverseTransformVectorNoScale(Toward(Look));
		return FTransform(FPropArt::Facing(YawAlong(Way)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Tilt)), Skyward(Up)) * Part;
	}
	/** Where a shot starts: this point on the top, or a bit above the other place. */
	FVector Muzzle(float Up, const FVector& OnTop) const { return FromCar() ? TopNow(Up).TransformPosition(OnTop) : CarAt() + Skyward(150); }
	static float Round01(float Time, float Long) { return FMath::Fmod(FMath::Max(Time, 0.f), FMath::Max(Long, 0.05f)); }
	/** Straight ahead of the car, where something big would hide the road. */
	bool OnTheRoad(const FVector& At) const
	{
		const FVector D = At - CarAt(), Way = Ahead().GetSafeNormal2D();
		const double Far = D | Way;
		return Far > 0. && Far < 4000. && FMath::Abs(D.X * Way.Y - D.Y * Way.X) < 450.;
	}
	/** Projectiles and splashes are small at level 1, too, but never so small that nobody sees them. */
	static float Grown(const FShot& W, float Small) { return FMath::Lerp(Small, 1.f, FMath::Clamp(W.Look, 0.f, 1.f)) * FMath::Max(W.Look, 1.f); }
};
