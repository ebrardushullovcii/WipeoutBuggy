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

namespace PutBackLines
{
	// On the page about driving, after its own lines.
	static FTunePageMaker Page(TEXT("Driving"), 16, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("Put back under a bridge only with this much room above the roof"), TEXT("cm"), "PutBackRoom", 10, 0, 200, 0, [] { return double(PutBack::Room); }, [](double V) { PutBack::Room = float(V); }).Starts(30).EveryCar();
	});
}
