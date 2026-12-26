// King Kelvin in the security line. The moments are those of his clips in art/map-airport/airport-king/build.py.
#include "AirportKing.h"

namespace AirportKing
{
	/** How long the line and the fall take, in seconds, and at which shares of the line the gate beeps. */
	constexpr float Line = 14.f, Fall = 1.8f;
	constexpr float BeepsAt[] = { .01f, .23f, .44f, .71f };
}

FAirportKing::ESound FAirportKing::Step(float Dt, const FVector& Eye, const FVector& Car, TFunctionRef<bool()> Free)
{
	using namespace AirportKing;
	bNear = bOn && bThere && FVector::DistSquared2D(Eye, At) < FMath::Square(Seen * 100.f) && Free();
	if (!bNear) { bKnock = false; return ESound::None; }
	Clock += Dt; Rest = FMath::Max(Rest - Dt, 0.f);
	const bool bHit = FVector::Dist2D(Car, At) < 330.f && FMath::Abs(Car.Z - At.Z) < 450.f;
	if (bDown && Clock >= Fall) { bDown = false; Clock = 0.f; Beeps = 0; }
	if (!bDown && Rest <= 0.f && (bKnock || bHit)) { bKnock = false; bDown = true; Clock = 0.f; Rest = Fall + 1.5f; return ESound::Bonk; }
	bKnock = false;
	// The gate doesn't like the car either.
	const bool bIn = FVector::Dist2D(Car, Beside(-3.6f, -.3f)) < 260.f && FMath::Abs(Car.Z - At.Z) < 400.f, bCar = bIn && !bWasIn;
	bWasIn = bIn;
	if (bCar) return ESound::Beep;
	if (bDown) return ESound::None;
	if (Clock >= Line) { Clock -= Line; Beeps = 0; }
	if (Beeps < UE_ARRAY_COUNT(BeepsAt) && Clock >= BeepsAt[Beeps] * Line) { ++Beeps; if (FVector::DistSquared2D(Car, At) < FMath::Square(Hear * 100.f)) return ESound::Beep; }
	return ESound::None;
}

void FAirportKing::Draw(FPropArt& Art)
{
	if (!bOn || !bNear) return;
	const FQuat Turn(FRotator(0, Yaw, 0));
	Art.Put("King", FTransform(Turn, At), bDown ? FName("King_Bonk") : FName("King_Line"), Clock, &Memo);
	Art.Put("Security_Gate", FTransform(Turn, Beside(-3.6f, -.3f)), NAME_None, 0.f, &GateMemo);
	Art.Put("Security_Table", FTransform(Turn, Beside(2.35f, .35f)), NAME_None, 0.f, &TableMemo);
}
