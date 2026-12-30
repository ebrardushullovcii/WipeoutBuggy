#include "PutBack.h"
#include "CarModels.h"
#include "Components/PrimitiveComponent.h"
#include "CreekGuards.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapGuards.h"
#include "TankGuards.h"
#include "TownGuards.h"
#include "TuneMenu.h"
#include "TunePanel.h"

bool PutBack::Floor(const UWorld& World, const FVector& Where, float Deep, float CarHigh, const FCollisionQueryParams& Q, FVector& Point, FVector& Up, int32* QueriesLeft)
{
	// Every floor on the way down. The game's ground stops a ray only from above, so the next ray can start just below the last floor.
	struct FOne { FVector Point, Up; };
	FOne Floors[6];
	int32 Num = 0;
	const FVector End = Where - FVector(0, 0, Deep);
	FVector From = Where + FVector(0, 0, 250);
	for (int32 Try = 0; Try < 8 && Num < 6 && From.Z > End.Z + 1.; ++Try)
	{
		if (QueriesLeft)
		{
			if (*QueriesLeft <= 0) return false; // never choose between floors on an incomplete trace
			--*QueriesLeft;
		}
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

#if !defined(WB_HARNESS)
namespace
{
	// Like the trap test, check physics-only walls directly. Limit the lookup to the four guard classes.
	template<class T>
	void GuardWalls(const UWorld& World, TArray<const UPrimitiveComponent*>& Walls)
	{
		for (TActorIterator<T> It(&World); It; ++It)
			for (UActorComponent* Part : It->GetComponents())
				if (const UPrimitiveComponent* C = Cast<UPrimitiveComponent>(Part))
					if (C->GetCollisionEnabled() == ECollisionEnabled::PhysicsOnly && C->GetCollisionResponseToChannel(ECC_Vehicle) == ECR_Block) Walls.Add(C);
	}
}
#endif

bool PutBack::FWedged::Tick(const FVector& At, float Dt, bool bHopped, bool bStands)
{
	// A hop starts at 5.2 m/s, which is 1.4 m up in the open. A car that slides, falls or is pushed along is farther away than this too. One that's wedged creeps along by a few
	// centimetres with every hop, so it needs more room to the side than up.
	constexpr float Higher = 50.f, Within = 150.f, Enough = 0.4f;
	if (WedgedSeconds <= 0.f) { Time = -1.f; return false; }
	if (Time < 0.f) { if (!bHopped) return false; From = At; Time = Stood = 0.f; return false; }
	// Back on its wheels: from here on it's an ordinary car, and the other clocks look after it.
	Stood = bStands ? Stood + Dt : 0.f;
	if (Stood > Enough || At.Z > From.Z + Higher || FVector::DistSquared(At, From) > Within * Within) { Time = -1.f; return false; }
	Time += Dt;
	if (Time < WedgedSeconds) return false;
	Time = -1.f;
	return true;
}

bool PutBack::FNowhere::Tick(const FVector& At, float Dt, bool bTries, float Speed)
{
	// A car that drives on at walking pace is 1.5 m away after the seconds are over, and a car that hops or is put back is faster or farther than this at once.
	// Rocking cars reach 3.7 m/s for a moment. A car that spins on the spot within 1.5 m at 4 m/s would have to turn round in a second.
	constexpr float Within = 150.f, Slow = 400.f;
	if (Time < 0.f || !bTries || NowhereSeconds <= 0.f || Speed > Slow || FVector::DistSquared(At, From) > Within * Within) { From = At; Time = 0.f; return false; }
	Time += Dt;
	if (Time < NowhereSeconds) return false;
	From = At;
	Time = 0.f;
	return true;
}

PutBack::FSearch::FSearch(const UWorld& InWorld, const FCarModel& InCar, const FCollisionQueryParams& Params)
	: World(InWorld), Car(InCar), Q(Params)
{
#if !defined(WB_HARNESS)
	GuardWalls<AMapGuards>(World, Walls);
	GuardWalls<ATownGuards>(World, Walls);
	GuardWalls<ACreekGuards>(World, Walls);
	GuardWalls<ATankGuards>(World, Walls);
#endif
}

PutBack::ERoom PutBack::FSearch::Find(FVector& Where, const FVector& Heading, float Metres, float Far, TFunctionRef<bool(const FVector&)> Good)
{
	const FVector Flat = Heading.GetSafeNormal2D(), Lift(0, 0, Car.HullHeight);
	if (Flat.IsZero() || Left <= 0) return ERoom::Unsafe;
	// Use PlaceAt's floor choice and cover the whole car above kerb height, including the roof.
	const float Height = Car.HullHeight + Car.Roof.Z + Car.RoofSize.X;
	constexpr float Kerb = 40.f;
	const float Top = Height + 14.f;
	const FVector Half(Car.Hull.X, Car.Hull.Y, (Top - Kerb) * .5);
	const auto Clear = [&](const FVector& At, FVector& Ground, FVector& Up)
	{
		if (!Floor(World, At, 20000.f, Height, Q, Ground, Up, &Left)) return false;
		if (Up.Z < .5 || FMath::Abs(Ground.Z + Car.HullHeight - At.Z) > 80. || !Good(Ground + Lift)) return false;
		const FVector Mid = Ground + Up * ((Top + Kerb) * .5);
		const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Flat).ToQuat();
		const FCollisionShape Box = FCollisionShape::MakeBox(Half);
		if (Left <= 0) return false;
		--Left;
		if (World.OverlapBlockingTestByChannel(Mid, Turn, ECC_Vehicle, Box, Q)) return false;
#if !defined(WB_HARNESS)
		for (const UPrimitiveComponent* Wall : Walls)
			if (Wall->Bounds.GetBox().ComputeSquaredDistanceToPoint(Mid) <= Half.SizeSquared())
			{
				if (Left <= 0) return false;
				--Left;
				if (Wall->OverlapComponent(Mid, Turn, Box)) return false;
			}
#endif
		return true;
	};
	// A centre ray can stand on the last inch of a cliff. Check the wheels on the same plane before landing.
	const auto Supported = [&](const FVector& Ground, const FVector& Up)
	{
		if (Up.Z <= .88) return false;
		const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Flat).ToQuat();
		for (const FVector& Wheel : Car.Wheels)
		{
			if (Left <= 0) return false;
			--Left;
			const FVector Foot = Ground + Turn.RotateVector(FVector(Wheel.X, Wheel.Y, 0));
			FHitResult Hit;
			if (!World.LineTraceSingleByChannel(Hit, Foot + Up * 40., Foot - Up * 60., ECC_Vehicle, Q) || Hit.bStartPenetrating || Hit.ImpactNormal.Z < .5) return false;
		}
		return true;
	};

	FVector Start, Up;
	if (!Clear(Where, Start, Up)) return ERoom::Unsafe;
	const bool bSafe = Supported(Start, Up);
	FVector Last = Start;
	int32 AheadFree = 0;
	while (AheadFree < Metres)
	{
		FVector Ground;
		if (!Clear(Last + Flat * 100. + Lift, Ground, Up)) break;
		Last = Ground;
		++AheadFree;
	}
	if (bSafe && AheadFree >= Metres) return ERoom::Open;

	// Each clear metre behind extends the same uninterrupted run. Never cross a blocked or missing metre.
	Last = Start;
	for (int32 Gone = 1; Gone <= Far && Left > 0; ++Gone)
	{
		FVector Ground;
		const FVector At = Last - Flat * 100. + Lift;
		if (!Clear(At, Ground, Up)) break;
		Last = Ground;
		if (Gone % 2 == 0 && Gone + AheadFree >= Metres && Supported(Ground, Up))
		{
			Where = At; // PlaceAt must repeat this exact floor query
			return ERoom::Open;
		}
	}
	return bSafe ? ERoom::Short : ERoom::Unsafe;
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
		P.Switch(TEXT("Changing car on the ground keeps the wheels down"), "SwapAtRest", [] { return PutBack::bSwapAtRest; }, [](bool b) { PutBack::bSwapAtRest = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Put back under a bridge only with this much room above the roof"), TEXT("cm"), "PutBackRoom", 10, 0, 200, 0, [] { return double(PutBack::Room); }, [](double V) { PutBack::Room = float(V); }).Starts(30).EveryCar();
		P.Number(TEXT("Stuck at the same place again: put the car back this much farther away each time, 0 for never"), TEXT("m"), "PutBackFurther", 5, 0, 100, 0, [] { return double(PutBack::Further); }, [](double V) { PutBack::Further = float(V); }).Starts(25).EveryCar();
		P.Number(TEXT("Stuck at a rail or a rock: put the car back where it has this much open ground ahead, 0 for the last good spot whatever is ahead"), TEXT("m"), "PutBackAhead", 1, 0, 20, 0, [] { return double(PutBack::Ahead); }, [](double V) { PutBack::Ahead = float(V); }).Starts(7).EveryCar();
		P.Number(TEXT("Going nowhere counts as stuck from this much gas, 50 is the game before a light press counted"), TEXT("%"), "StuckGas", 5, 5, 100, 0, [] { return double(PutBack::Gas * 100.f); }, [](double V) { PutBack::Gas = float(V / 100.); }).Starts(20).EveryCar();
		P.Number(TEXT("Gas pressed and getting nowhere, like a car that rocks against a wall: stuck after this many seconds, 0 for only a car that stands still"), TEXT("s"), "StuckNowhere", .5, 0, 10, 1, [] { return double(PutBack::NowhereSeconds); }, [](double V) { PutBack::NowhereSeconds = float(V); }).Starts(2.5).EveryCar();
		P.Number(TEXT("Wedged under something, so that its hops get it nowhere: put the car back after this many seconds, 0 for never"), TEXT("s"), "StuckWedged", .5, 0, 10, 1, [] { return double(PutBack::WedgedSeconds); }, [](double V) { PutBack::WedgedSeconds = float(V); }).Starts(2).EveryCar();
		P.Number(TEXT("How near to the last time counts as stuck at the same place"), TEXT("m"), "PutBackSamePlace", 1, 2, 40, 0, [] { return double(PutBack::SamePlace); }, [](double V) { PutBack::SamePlace = float(V); }).Starts(10).EveryCar();
	});
}
