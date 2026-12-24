#pragma once

#include "WeaponCarPart.h"

/** For weapons that sit on both sides of the car: two exhausts, two headlights. The list of places only names the left one. */
class FTwinPartAct : public FCarPartAct
{
protected:
	/** The same place on the other side of the car. */
	FTransform OtherSide(const FTransform& Side) const
	{
		const FTransform Body = BodyNow(), In = Side.GetRelativeTransform(Body);
		const FVector P = In.GetLocation();
		const FQuat Q = In.GetRotation();
		return FTransform(FQuat(Q.X, -Q.Y, -Q.Z, Q.W), FVector(-P.X, P.Y, P.Z), In.GetScale3D()) * Body;
	}
};

/** More of the surfers' clips for the evolutions, see WeaponCarPart.h. These are for the frost exhaust, the laser headlights and the seagulls. */
namespace WeaponClips
{
	template <class E> constexpr E Achoo() { if constexpr (requires { E::Achoo; }) return E::Achoo; else return E::Num; }
	template <class E> constexpr E Admire() { if constexpr (requires { E::Admire; }) return E::Admire; else return E::Num; }
	template <class E> constexpr E Dazzled() { if constexpr (requires { E::Dazzled; }) return E::Dazzled; else return E::Num; }
	template <class E> constexpr E Robbed() { if constexpr (requires { E::Robbed; }) return E::Robbed; else return E::Num; }
	template <class E> constexpr E ChaseBoard() { if constexpr (requires { E::ChaseBoard; }) return E::ChaseBoard; else return E::Num; }
	template <class E> constexpr E ChaseFist() { if constexpr (requires { E::ChaseFist; }) return E::ChaseFist; else return E::Num; }
}
