// Shape and feel of the five newest cars. Their other numbers are in data/cars.csv, their tricks in NewCarTricks.cpp and their moving parts in NewCarLooks.cpp.
// The lawnmower and the bumper car have the places of their finished models, from art/lawnmower and art/bumper-car. The other three use the sizes from
// docs/new-cars.md, so look at them again once their models are done: wheels, Seat, Exhaust, Hull and Box.
#include "CarsNew.h"

#if defined(WB_NEW_CARS) // from CarModels.h, once docs/new-car-code/hooks.patch is in
#include "BuggyTuning.h"

namespace
{
	/** Wheels from the art's axes: half the track, how far along (minus is the front), radius. */
	void Wheels(FCarModel& C, float FrontX, float FrontY, float FrontR, float RearX, float RearY, float RearR)
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const bool bFront = i < 2;
			const float X = (bFront ? FrontX : RearX) * 100.f, R = (bFront ? FrontR : RearR) * 100.f;
			C.Wheels[i] = FVector(-(bFront ? FrontY : RearY) * 100.f, i % 2 ? X : -X, R);
			C.Radius[i] = R;
		}
	}
}

FCarModel MakeLawnmower()
{
	FCarModel C;
	C.Name = "Lawnmower";
	C.Folder = TEXT("/Game/Art/Cars/Lawnmower/");
	C.HullHeight = 74.f; C.Mass = 480.f; C.CentreOfMass = -26.f;
	C.Hull = FVector(150, 62, 26); C.Inertia = FVector(1.7f, 1.3f, 1.2f);
	C.Roof = FVector(-20, 0, 66); C.RoofSize = FVector2f(44, 62);
	Wheels(C, 0.62f, -0.95f, 0.30f, 0.72f, 0.85f, 0.48f);
	C.Seat = FVector(0, -30, 0);
	C.Exhaust = FVector(-168, 34, -20);
	C.FlameSize = 0.75f; C.DustSize = 0.8f; C.EnginePitch = 1.45f;
	C.Box = FVector2f(174, 101); C.WaveSize = 0.85f;
	C.PartsAt = FVector(0.75, 0.85, 0.9); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// Turns on a coin, which is what a mower is for. Short and stiff, so it hops over every molehill.
		T.SteerAngleSlow = 38.f; T.SteerAngleFast = FMath::Max(T.SteerAngleFast, 20.f);
		T.SteerResponse *= 1.2f; T.TurnIn *= 1.2f; T.LeanAmount *= 0.8f;
		T.TravelUp = 0.08f; T.TravelDown = 0.12f; T.SpringHz = 2.3f;
		T.DriftSwitchSeconds *= 0.75f; T.FlipRate *= 1.1f;
		T.CamDistance *= 0.88f; T.CamHeight *= 0.92f;
	};
	return C;
}

FCarModel MakeBumperCar()
{
	FCarModel C;
	C.Name = "BumperCar";
	C.Folder = TEXT("/Game/Art/Cars/BumperCar/");
	C.HullHeight = 64.f; C.Mass = 600.f; C.CentreOfMass = -26.f;
	// The rubber ring is the widest part all around, and it is what hits things.
	C.Hull = FVector(140, 112, 26); C.Inertia = FVector(1.5f, 1.3f, 1.4f);
	C.Roof = FVector(-10, 0, 68); C.RoofSize = FVector2f(46, 66);
	Wheels(C, 0.56f, -0.76f, 0.28f, 0.56f, 0.76f, 0.28f);
	C.Seat = FVector(0, 0, -16);
	C.Exhaust = FVector(-150, 45, -20);
	C.FlameSize = 0.8f; C.DustSize = 0.8f; C.EnginePitch = 1.6f;
	C.Box = FVector2f(150, 120); C.WaveSize = 0.95f;
	C.PartsAt = FVector(0.9, 0.8, 0.9); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// The wheels stand close together under the ring, so a small angle already turns it quickly.
		T.SteerAngleSlow = 24.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 9.f);
		T.SteerResponse *= 1.15f; T.TurnIn *= 1.15f; T.LeanAmount *= 0.7f;
		T.TravelUp = 0.09f; T.TravelDown = 0.13f; T.SpringHz = 2.2f;
		T.RollGuard = 1.5f; T.FreeLean = 11.f; // a narrow track under a wide ring
		T.CamDistance *= 0.92f;
	};
	return C;
}

FCarModel MakeSwanBoat()
{
	FCarModel C;
	C.Name = "SwanBoat";
	C.Folder = TEXT("/Game/Art/Cars/SwanBoat/");
	C.HullHeight = 80.f; C.Mass = 700.f; C.CentreOfMass = -24.f;
	C.Hull = FVector(195, 88, 32); C.Inertia = FVector(1.4f, 1.3f, 1.3f);
	C.Roof = FVector(-20, 0, 62); C.RoofSize = FVector2f(46, 74);
	Wheels(C, 0.85f, -1.35f, 0.32f, 0.85f, 1.35f, 0.32f);
	C.Exhaust = FVector(-215, 45, -20);
	C.FlameSize = 0.9f; C.EnginePitch = 1.7f;
	C.Box = FVector2f(220, 120);
	C.bFloats = true;
	C.Feel = [](UBuggyTuning& T)
	{
		// A boat on furniture wheels: it slides wide, and once it swings it keeps swinging. On water it finally drives the way it was meant to.
		T.SteerAngleSlow = 34.f; T.SteerResponse *= 0.8f; T.TurnIn *= 0.72f; T.GripStiffness *= 0.6f;
		T.DriftSnap *= 0.75f; T.DriftSwitchSeconds *= 1.2f; T.DriftBrake *= 0.7f;
		T.LeanAmount *= 1.2f; T.TravelUp = 0.12f; T.TravelDown = 0.14f; T.SpringHz = 1.5f; T.Bounciness = 1.25f;
		T.Water.TopSpeed = 1.15f; T.Water.Accel = 1.f; T.Water.Drag = FMath::Min(T.Water.Drag, T.Dirt.Drag);
	};
	return C;
}

FCarModel MakeDragster()
{
	FCarModel C;
	C.Name = "Dragster";
	C.Folder = TEXT("/Game/Art/Cars/Dragster/");
	C.HullHeight = 78.f; C.Mass = 900.f; C.CentreOfMass = -26.f;
	// Only the engine and the seat bump into things. With all of the nose in it, every hill would be a wall.
	C.Hull = FVector(225, 62, 26); C.Inertia = FVector(1.6f, 1.2f, 1.15f);
	C.Roof = FVector(-60, 0, 58); C.RoofSize = FVector2f(46, 66);
	Wheels(C, 0.80f, -2.55f, 0.38f, 1.00f, 1.55f, 0.85f);
	C.Seat = FVector(-30, 0, 0);
	C.Exhaust = FVector(-165, 70, 62); C.FlameWay = FVector(-0.5, 0, 0.87); // out of the pipes that point up
	C.FlameSize = 1.5f; C.DustSize = 1.3f; C.EnginePitch = 0.8f;
	C.Box = FVector2f(300, 135); C.WaveSize = 1.2f;
	C.Feel = [](UBuggyTuning& T)
	{
		// All of it is engine. It goes straight, and corners are something that happens to it.
		T.SteerAngleSlow = 27.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 11.f);
		T.SteerResponse *= 0.8f; T.TurnIn *= 0.75f;
		T.TravelUp = 0.16f; T.TravelDown = 0.16f; T.SpringHz = 1.9f;
		T.FlipRate *= 0.9f; T.FlipBuild *= 0.85f;
		T.CamDistance *= 1.15f; T.CamHeight *= 1.05f; T.CamShake *= 1.25f;
	};
	return C;
}

FCarModel MakeStretchLimo()
{
	FCarModel C;
	C.Name = "StretchLimo";
	C.Folder = TEXT("/Game/Art/Cars/StretchLimo/");
	C.HullHeight = 88.f; C.Mass = 1500.f; C.CentreOfMass = -34.f;
	C.Hull = FVector(285, 84, 26); C.Inertia = FVector(1.4f, 1.1f, 1.1f);
	C.Roof = FVector(0, 0, 58); C.RoofSize = FVector2f(44, 72);
	Wheels(C, 0.95f, -2.25f, 0.48f, 0.95f, 2.05f, 0.48f);
	C.Exhaust = FVector(-325, 60, -30);
	C.FlameSize = 1.2f; C.DustSize = 1.2f; C.EnginePitch = 0.85f;
	C.Box = FVector2f(330, 115); C.WaveSize = 1.3f;
	C.Feel = [](UBuggyTuning& T)
	{
		// Long and soft. It needs a wide turn, and in a drift the back end swings out much farther than anybody expects.
		T.SteerAngleSlow = 35.f; T.SteerResponse *= 0.75f; T.TurnIn *= 0.75f;
		T.DriftAngle *= 1.2f; T.DriftSnap *= 0.85f; T.DriftSwitchSeconds *= 1.2f;
		T.LeanAmount *= 1.25f; T.TravelUp = 0.20f; T.TravelDown = 0.22f; T.SpringHz = 1.35f;
		T.FlipRate *= 0.8f; T.FlipBuild *= 0.7f; T.HillHelp = FMath::Max(T.HillHelp, 0.7f);
		T.CamDistance *= 1.2f; T.CamHeight *= 1.08f; T.CamTurn *= 0.9f;
	};
	return C;
}
#endif
