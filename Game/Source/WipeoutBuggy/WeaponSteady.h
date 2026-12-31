#pragma once

#include "WeaponMerge.h"
#include "MapKeep.h"

/**
 * What the three steady weapons share: Popcorn cannon, Squirt gun and Flip-flop launcher. They shoot often, and always at whoever is closest.
 * Each part on the car has two halves. The foot stays on its place, and the top turns to whoever gets shot at.
 * The two merges made of them, Drive-in and Fire brigade, do all that as well. That's why this knows about merge effects.
 */
class FSteadyAct : public FMergeAct
{
protected:
	/** Who gets it right now, and the way the top looks in the world. */
	int32 Target = 0;
	float Look = 0.f, Tilt = 0.f;
	/** When it last fired. */
	double Fired = -100;
	FPropMemo Foot, Top;

	virtual void KeepAttack(FMapKeep& K) override
	{
		// The nozzle position determines who is hit and the direction of the knockback.
		K(TEXT("target"), Target, 0, 100000000);
		K(TEXT("look"), Look, -360.f, 360.f); K(TEXT("tilt"), Tilt, -90.f, 90.f);
		K(TEXT("fired"), Fired, -100., 1e8);
	}

	void Forget() { Target = 0; Look = Tilt = 0.f; Fired = -100; }

	/** Everybody in reach, the closest first. */
	TArray<FSurfer*> Closest(float Range, const FShot& W) const
	{
		const FVector C = CarAt();
		TArray<FSurfer*> Out = Near(CarFlat(), Range, W);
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
		const FTransform Base = PartNow();
		const FVector Way = Base.InverseTransformVectorNoScale(Toward(Look));
		return FTransform(FPropArt::Facing(YawAlong(Way)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Tilt)), Skyward(Up)) * Base;
	}
	/** Where a shot starts: this point on the top, or a bit above the other place. */
	FVector Muzzle(float Up, const FVector& OnTop) const { return FromCar() ? TopNow(Up).TransformPosition(OnTop) : CarAt() + Skyward(150); }
	static float Round01(float Time, float Long) { return FMath::Fmod(FMath::Max(Time, 0.f), FMath::Max(Long, 0.05f)); }
	/** Straight ahead of the car, where something big would hide the road. */
	bool OnTheRoad(const FVector& At) const
	{
		const FVector D = At - CarAt(), Way = Ahead().GetSafeNormal2D();
		const double Dist = D | Way;
		return Dist > 0. && Dist < 4000. && FMath::Abs(D.X * Way.Y - D.Y * Way.X) < 450.;
	}
	/** Where a jet ends that goes from here through somebody: at the end of its reach, and never through the ground. */
	FVector JetEnd(const FVector& From, const FVector& Through, float Range) const
	{
		const FVector D = Through - From;
		const FVector Way = D.GetSafeNormal2D().IsNearlyZero() ? Ahead() : D.GetSafeNormal2D();
		double Rise = FMath::Clamp(D.Z / FMath::Max(D.Size2D(), 50.), -0.6, 1.5);
		for (int32 k = 2; k <= 6; ++k)
		{
			const double At = Range * k / 6.;
			const FVector P = From + Way * At;
			Rise = FMath::Max(Rise, (Floor(FVector2f(P.X, P.Y), From.Z) + 45. - From.Z) / At);
		}
		return From + (Way + Skyward(float(FMath::Min(Rise, 1.5)))) * Range;
	}
	static bool AtJetHeight(const FSurfer& S, const FVector& From, const FVector& To)
	{
		const FVector2f A(From.X, From.Y), Way = FVector2f(To.X, To.Y) - A;
		const float U = FMath::Clamp(((S.Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f), 0.f, 1.f);
		const double JetZ = FMath::Lerp(From.Z, To.Z, (double)U);
		return FMath::Abs(Belly(S).Z - JetZ) < 450. || FMath::Abs(S.Pos.Z - S.Lift - JetZ) < 450.;
	}
	/** True if a jet from From aimed at S reaches S's height (not blocked by a bridge deck or a cliff). */
	bool JetReaches(const FSurfer& S, const FVector& From, float Range, int32* Budget = nullptr) const
	{
		const FVector D = Belly(S) - From;
		const double Across = FMath::Max(D.Size2D(), 50.);
		const double Low = From.Z - 0.6 * Across, HighZ = From.Z + 1.5 * Across;
		const double MidZ = Belly(S).Z, BaseZ = S.Pos.Z - S.Lift;
		if ((MidZ < Low - 450. && BaseZ < Low - 450.) || (MidZ > HighZ + 450. && BaseZ > HighZ + 450.)) return false;
		if (Budget && --(*Budget) < 0) return false;
		return AtJetHeight(S, From, JetEnd(From, Belly(S), Range));
	}
	static bool InJet(const FSurfer& S, const FVector& From, const FVector& To, float Radius)
	{
		const FVector2f A(From.X, From.Y), Way = FVector2f(To.X, To.Y) - A;
		const float U = ((S.Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f);
		if (U < 0.f || U > 1.f || FVector2f::Distance(S.Flat(), A + Way * U) > Radius) return false;
		// Through a kite and through the crowd below it, but not to the bridge above or the gorge below.
		const double JetZ = FMath::Lerp(From.Z, To.Z, (double)U);
		return FMath::Abs(Belly(S).Z - JetZ) < 450. || FMath::Abs(S.Pos.Z - S.Lift - JetZ) < 450.;
	}
	/** Draws ten metres of water or fire from here to there, or as far as it has come. */
	void DrawJet(FName Piece, FName Runs, const FVector& From, const FVector& To, float Long, float Wide, FPropMemo& Memo) const
	{
		const FVector D = To - From;
		const double L = FMath::Clamp(double(Long), 40., FMath::Max(D.Size(), 40.));
		Put(Piece, FTransform(Along(D), From, FVector(Wide, L / 1000., Wide)), Runs, Round01(Clock(), ClipSeconds(Piece, Runs)), &Memo);
	}
	/** Projectiles and splashes are small at level 1, too, but never so small that nobody sees them. */
	static float Grown(const FShot& W, float Small) { return FMath::Lerp(Small, 1.f, FMath::Clamp(W.Look, 0.f, 1.f)) * FMath::Max(W.Look, 1.f); }
};
