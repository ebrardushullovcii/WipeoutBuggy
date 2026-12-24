#pragma once

#include "BuggyPawn.h"
#include "WeaponTrick.h"

/**
 * For weapons that show their part on the car themselves, because it turns, changes with the level or sits in the wheels.
 * Bake the part under other names than the one in places.json. Then AArsenal::DrawParts finds nothing to show, and PartPlace() still knows the place.
 *
 * It is also for weapons that turn into their mini evolution themselves, because the part on the car changes with it. It remembers when that happened.
 * Start their Fire() with "if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));". Then the switch on the F1 page works too.
 */
class FCarPartAct : public FTrickAct
{
protected:
	/** Call it at the start of Move(). It remembers when the part came onto the car, and when it evolved. True in the moment when it evolves. */
	bool WatchPart()
	{
		if (Level() == 0) Came = -1.0;
		else if (Came < 0.0 || Came > Now()) Came = Now();
		if (IsOn() == bGrown && Grew <= Now()) return false;
		bGrown = IsOn(); Grew = Now();
		return bGrown;
	}
	/** Seconds since it evolved, for the clip that shows it happen. */
	float SinceEvolved() const { return bGrown ? float(Now() - Grew) : 0.f; }
	bool PartShown() const { return Level() > 0 && Came >= 0.0 && Car() && !AArsenal::bHideParts; }
	/** From 0 to a little over 1 and back to 1: it pops up out of nothing when it is new. */
	float PartPop() const
	{
		const float U = FMath::Min(float(Now() - Came) / 0.45f, 1.f) - 1.f;
		return FMath::Max(1.f + 2.9f * U * U * U + 1.9f * U * U, 0.02f);
	}
	/** As big as AArsenal::DrawParts shows all other parts: small at level 1, and it grows along. */
	float PartScale() const { return PartPop() * Car()->Model().PartSize * FMath::Lerp(0.7f, 1.f, FMath::Min(Arms->LookOf(Weapon), 1.f)); }
	FTransform PartNow() const { return FTransform(FQuat::Identity, FVector::ZeroVector, FVector(PartScale())) * PartPlace(); }
	/** The car's body, with its origin on the ground, the way art sits on it: +Y is ahead and +X is left. */
	FTransform BodyNow() const { return Car()->GetBody()->GetComponentTransform(); }

	/** How far each wheel is above its place at rest, in cm. The same as in ABuggyPawn::MoveParts. */
	void WheelsUp(float (&Up)[4]) const
	{
		const UBuggyTuning& T = Car()->Tuning();
		for (int32 i = 0; i < 4; ++i) Up[i] = FMath::Clamp(Car()->GetState().Wheels[i].Lift, 0.f, (T.TravelDown + T.TravelUp) * 100.f + 4.f) - T.TravelDown * 100.f;
		if (!Car()->Model().bBike) return;
		Up[0] = Up[1] = (Up[0] + Up[1]) * 0.5f;
		Up[2] = Up[3] = (Up[2] + Up[3]) * 0.5f;
	}
	/** The middle of a wheel on the body. A bike has both of a pair in one place. */
	static FVector WheelAt(const FCarModel& C, int32 i, float Up) { return FVector(C.bBike ? 0. : -C.Wheels[i].Y, C.Wheels[i].X, C.Wheels[i].Z + Up); }

	/** Turns art so that its face looks along any direction, also up and down. */
	static FQuat Along(const FVector& Dir) { return FRotationMatrix::MakeFromYZ(Dir.IsNearlyZero() ? FVector::RightVector : Dir, FMath::Abs(Dir.GetSafeNormal().Z) > 0.99 ? FVector::ForwardVector : FVector::UpVector).ToQuat(); }

private:
	double Came = -1.0, Grew = 0.0;
	bool bGrown = false;
};

/**
 * The surfers' new clips for the evolutions. They need new names in ESurferClip, which other people work on, so this compiles with and without them.
 * Without them it gives Num, and the weapon shows the nearest thing there is.
 */
namespace WeaponClips
{
	template <class E> constexpr E ClingToe() { if constexpr (requires { E::ClingToe; }) return E::ClingToe; else return E::Num; }
	template <class E> constexpr E ClingShorts() { if constexpr (requires { E::ClingShorts; }) return E::ClingShorts; else return E::Num; }
	template <class E> constexpr E Plop() { if constexpr (requires { E::Plop; }) return E::Plop; else return E::Num; }
	template <class E> constexpr E SpareCatch() { if constexpr (requires { E::SpareCatch; }) return E::SpareCatch; else return E::Num; }
	template <class E> constexpr E SpareRun() { if constexpr (requires { E::SpareRun; }) return E::SpareRun; else return E::Num; }
	template <class E> constexpr E SpareBoo() { if constexpr (requires { E::SpareBoo; }) return E::SpareBoo; else return E::Num; }
	template <class E> constexpr E Gulped() { if constexpr (requires { E::Gulped; }) return E::Gulped; else return E::Num; }
	template <class E> constexpr E Burped() { if constexpr (requires { E::Burped; }) return E::Burped; else return E::Num; }
	template <class E> constexpr E Boing() { if constexpr (requires { E::Boing; }) return E::Boing; else return E::Num; }
	template <class E> constexpr E FlatOnWrap() { if constexpr (requires { E::FlatOnWrap; }) return E::FlatOnWrap; else return E::Num; }
	template <class E> constexpr E Conga() { if constexpr (requires { E::Conga; }) return E::Conga; else return E::Num; }
	template <class E> constexpr E CongaFirst() { if constexpr (requires { E::CongaFirst; }) return E::CongaFirst; else return E::Num; }
	template <class E> constexpr E Juggled() { if constexpr (requires { E::Juggled; }) return E::Juggled; else return E::Num; }
	template <class E> constexpr E Thrown() { if constexpr (requires { E::Thrown; }) return E::Thrown; else return E::Num; }
	template <class E> constexpr E Huddled() { if constexpr (requires { E::Huddled; }) return E::Huddled; else return E::Num; }
	template <class E> constexpr E Wrapped() { if constexpr (requires { E::Wrapped; }) return E::Wrapped; else return E::Num; }
	// The merged weapons Slip and slide, Flamingo blender and Crab bombers
	template <class E> constexpr E BobRide() { if constexpr (requires { E::BobRide; }) return E::BobRide; else return E::Num; }
	template <class E> constexpr E CamelSpin() { if constexpr (requires { E::CamelSpin; }) return E::CamelSpin; else return E::Num; }
	template <class E> constexpr E Pirouette() { if constexpr (requires { E::Pirouette; }) return E::Pirouette; else return E::Num; }
	template <class E> constexpr E Kart() { if constexpr (requires { E::Kart; }) return E::Kart; else return E::Num; }
	template <class E> constexpr E PitStop() { if constexpr (requires { E::PitStop; }) return E::PitStop; else return E::Num; }
}
