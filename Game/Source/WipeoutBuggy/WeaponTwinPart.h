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
