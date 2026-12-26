#include "PutBack.h"
#include "Engine/World.h"
#include "TuneMenu.h"
#include "TunePanel.h"

bool PutBack::Floor(const UWorld& World, const FVector& Where, float Deep, float CarHigh, const FCollisionQueryParams& Q, FVector& Point, FVector& Up)
{
	// Every floor on the way down. The game's ground stops a ray only from above, so the next ray can start just below the last floor.
	struct FOne { FVector Point, Up; };
	FOne Floors[6];
	int32 Num = 0;
	const FVector End = Where - FVector(0, 0, Deep);
	FVector From = Where + FVector(0, 0, 250);
	for (int32 Try = 0; Try < 8 && Num < 6 && From.Z > End.Z + 1.; ++Try)
	{
		FHitResult Hit;
		if (!World.LineTraceSingleByChannel(Hit, From, End, ECC_Vehicle, Q)) break;
		if (Hit.bStartPenetrating) { From.Z -= 50.; continue; } // inside a solid block: look again farther down
		Floors[Num++] = { Hit.ImpactPoint, Hit.ImpactNormal };
		if (Hit.ImpactPoint.Z < Where.Z - 300.) break; // what lies deeper is no nearer
		From = Hit.ImpactPoint - FVector(0, 0, 2);
	}
	if (!Num) return false;
	int32 Best = 0;
	for (int32 i = 1; i < Num; ++i)
	{
		if (Floors[i - 1].Point.Z - Floors[i].Point.Z < CarHigh + Room) continue; // no car fits between these two
		if (FMath::Abs(Floors[i].Point.Z - Where.Z) < FMath::Abs(Floors[Best].Point.Z - Where.Z)) Best = i;
	}
	Point = Floors[Best].Point;
	Up = Floors[Best].Up;
	return true;
}

namespace
{
	// Rises of the floor in cm per metre that count as a wall, and how far under a car the floor is still looked for.
	constexpr float Step = 80.f, Under = 300.f;
	// What the body bumps into is looked for from this far above the ground, in cm, so a kerb or a bump of the ground itself is no wall.
	constexpr float Kerb = 40.f;

	/** The floor under a car at Where, and whether the car's body has room over it. Ground is the floor's point. */
	bool Stands(const UWorld& World, const FVector& Where, const FVector& Flat, const PutBack::FBody& Car, const FCollisionQueryParams& Q, FVector& Ground, FVector& Up, bool& bFloor)
	{
		bFloor = PutBack::Floor(World, Where, Under + Car.High, Car.High + Car.Half.Z, Q, Ground, Up);
		if (!bFloor) return false;
		if (Up.Z < .5) return false; // a face, not a floor
		// A box as wide as the body and a little shorter, from above the kerbs to the body's top. The places looked at are a metre apart, so nothing between them is left out.
		const float Top = Car.High + Car.Half.Z + 14.f;
		const FVector Half(Car.Half.X * .6, Car.Half.Y, (Top - Kerb) * .5);
		const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Flat).ToQuat();
		return !World.OverlapBlockingTestByChannel(Ground + Up * ((Top + Kerb) * .5), Turn, ECC_Vehicle, FCollisionShape::MakeBox(Half), Q);
	}
}

bool PutBack::Open(const UWorld& World, const FVector& Where, const FVector& Heading, float Metres, const FBody& Car, const FCollisionQueryParams& Q)
{
	const FVector Flat = Heading.GetSafeNormal2D();
	FVector Last, Up;
	bool bFloor = false;
	if (!Stands(World, Where, Flat, Car, Q, Last, Up, bFloor)) return false;
	for (float Done = 0.f; Done < Metres; Done += 1.f)
	{
		FVector Ground;
		if (!Stands(World, Last + Flat * 100. + FVector(0, 0, Car.High), Flat, Car, Q, Ground, Up, bFloor)) return !bFloor; // no floor is a drop, and that is open
		if (Ground.Z - Last.Z > Step) return false;
		Last = Ground;
	}
	return true;
}

bool PutBack::Behind(const UWorld& World, const FVector& Where, const FVector& Heading, float Metres, float Far, const FBody& Car, const FCollisionQueryParams& Q,
	TFunctionRef<bool(const FVector&)> Good, FVector& Spot)
{
	const FVector Flat = Heading.GetSafeNormal2D(), Lift(0, 0, Car.High);
	FVector Last, Up;
	if (!Floor(World, Where, Under + Car.High, Car.High + Car.Half.Z, Q, Last, Up)) return false;
	for (float Gone = 2.f; Gone <= Far; Gone += 2.f)
	{
		FVector Ground;
		if (!Floor(World, Last - Flat * 200. + Lift, Under + Car.High, Car.High + Car.Half.Z, Q, Ground, Up)) return false;
		// The car didn't come up a ledge or through a wall. Past either, a place can be open and still be the wrong side of a house.
		FHitResult Hit;
		if (FMath::Abs(Ground.Z - Last.Z) > 2. * Step || World.LineTraceSingleByChannel(Hit, Last + Lift, Ground + Lift, ECC_Vehicle, Q)) return false;
		Last = Ground;
		if (Up.Z > .88 && Good(Ground + Lift) && Open(World, Ground + Lift, Heading, Metres, Car, Q))
		{
			Spot = Ground + Lift;
			return true;
		}
	}
	return false;
}

float PutBack::FTroubles::Away(const FVector& Here, float Now)
{
	if (Further <= 0.f) return 0.f;
	int32 Oldest = 0;
	for (int32 i = 0; i < Num; ++i)
	{
		FOne& P = Places[i];
		if (Now - P.Time < 600.f && FVector::Dist(P.Where, Here) < SamePlace * 100.f)
		{
			// The place stays where it was first seen, so a car that gets stuck a little farther on each time doesn't walk away with it.
			P.Time = Now;
			++P.Times;
			return FMath::Min(P.Times, 3) * Further * 100.f;
		}
		if (P.Time < Places[Oldest].Time) Oldest = i;
	}
	FOne& New = Num < UE_ARRAY_COUNT(Places) ? Places[Num++] : Places[Oldest];
	New = { Here, Now, 0 };
	return 0.f;
}

namespace PutBackLines
{
	// On the page about driving, after its own lines.
	static FTunePageMaker Page(TEXT("Driving"), 16, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("Put back under a bridge only with this much room above the roof"), TEXT("cm"), "PutBackRoom", 10, 0, 200, 0, [] { return double(PutBack::Room); }, [](double V) { PutBack::Room = float(V); }).Starts(30).EveryCar();
		P.Number(TEXT("Stuck at the same place again: put the car back this much farther away each time, 0 for never"), TEXT("m"), "PutBackFurther", 5, 0, 100, 0, [] { return double(PutBack::Further); }, [](double V) { PutBack::Further = float(V); }).Starts(25).EveryCar();
		P.Number(TEXT("Stuck at a rail or a rock: put the car back where it has this much open ground ahead, 0 for the last good spot whatever is ahead"), TEXT("m"), "PutBackAhead", 1, 0, 20, 0, [] { return double(PutBack::Ahead); }, [](double V) { PutBack::Ahead = float(V); }).Starts(7).EveryCar();
		P.Number(TEXT("How near to the last time counts as stuck at the same place"), TEXT("m"), "PutBackSamePlace", 1, 2, 40, 0, [] { return double(PutBack::SamePlace); }, [](double V) { PutBack::SamePlace = float(V); }).Starts(10).EveryCar();
	});
}
