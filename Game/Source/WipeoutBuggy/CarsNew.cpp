// Shape and feel of the five newest cars. Their other numbers are in data/cars.csv, their tricks in NewCarTricks.cpp and their moving parts in NewCarLooks.cpp.
// All places are those of the finished models, from the README of each in art.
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
	/** The axle between two wheels, by the name every car's art gives it. */
	void Axles(FCarModel& C)
	{
		for (int32 A = 0; A < 2; ++A) C.Parts.Add({ A ? TEXT("Axle_R") : TEXT("Axle_F"), ECarPart::Axle, FVector(0, C.Wheels[A * 2].X * -.01, C.Wheels[A * 2].Z * .01), FVector::ZeroVector, A });
	}
	/** Where a spring and a link hang on the body and on the axle, on the driver's left. In the art's axes, in metres. */
	struct FHung { FVector Top, Low, LinkTop, LinkLow; };
	/** Springs, shocks and links on all four corners, by the names every car's art gives them. L is at -X. */
	void HangSprings(FCarModel& C, const FHung& Front, const FHung& Rear)
	{
		static const TCHAR* Names[4][4] = { { TEXT("Spring_FL"), TEXT("ShockTop_FL"), TEXT("ShockRod_FL"), TEXT("Link_FL") }, { TEXT("Spring_FR"), TEXT("ShockTop_FR"), TEXT("ShockRod_FR"), TEXT("Link_FR") },
			{ TEXT("Spring_RL"), TEXT("ShockTop_RL"), TEXT("ShockRod_RL"), TEXT("Link_RL") }, { TEXT("Spring_RR"), TEXT("ShockTop_RR"), TEXT("ShockRod_RR"), TEXT("Link_RR") } };
		for (int32 i = 0; i < 4; ++i)
		{
			const int32 A = i / 2;
			const FHung& At = A ? Rear : Front;
			const FVector Side(i % 2 ? 1 : -1, 1, 1);
			C.Parts.Add({ Names[i][0], ECarPart::Stretch, At.Top * Side, At.Low * Side, A });
			C.Parts.Add({ Names[i][1], ECarPart::Aim, At.Top * Side, At.Low * Side, A });
			C.Parts.Add({ Names[i][2], ECarPart::AimLow, At.Top * Side, At.Low * Side, A });
			C.Parts.Add({ Names[i][3], ECarPart::Stretch, At.LinkTop * Side, At.LinkLow * Side, A });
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
	Axles(C);
	C.Seat = FVector(0, -30, 0);
	C.Exhaust = FVector(57, 26.5, 98); C.FlameWay = FVector(-0.73, 0, 0.68); C.bOnePipe = true; // out of the gnome's hat
	C.FlameSize = 1.f; C.DustSize = 0.8f; C.EnginePitch = 1.45f;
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
	// The two red tail lamps become little rockets. The lenses project 6.2 cm from their gold rings.
	C.Exhaust = FVector(-127.5, 44.3, 28.8); C.FlameWay = FVector(-1, .22, .05);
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
	Wheels(C, 0.72f, -1.32f, 0.26f, 0.72f, 1.32f, 0.26f);
	C.Seat = FVector(-22, 0, 24);
	// One hot feather. The centre plume runs 53 cm up and back from the tail hinge.
	C.Exhaust = FVector(-194.86, 0, 86.605); C.FlameWay = FVector(-1, 0, .2); C.bOnePipe = true; C.ExhaustPart = "Tail";
	C.FlameSize = 0.9f; C.EnginePitch = 1.7f;
	C.Box = FVector2f(236, 128);
	C.PartSize = 0.62f;
	C.bFloats = true;
#if WB_NEW_CARS > 1
	C.Draft = 50.f; // the hull starts 39 cm above the ground
#endif
	C.Feel = [](UBuggyTuning& T)
	{
		// A boat on furniture wheels: it slides wide, and once it swings it keeps swinging. On water it finally drives the way it was meant to.
		T.SteerAngleSlow = 28.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 15.f); T.SteerResponse *= 0.8f; T.TurnIn *= 0.72f; T.GripStiffness *= 0.6f;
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
	Axles(C);
	HangSprings(C, { FVector(.165, -2.50, .665), FVector(.52, -2.55, .41), FVector(.235, -1.74, .43), FVector(.50, -2.47, .35) }, { FVector(.385, 1.775, 1.235), FVector(.45, 1.62, .835), FVector(.37, .82, .43), FVector(.46, 1.50, .73) });
	C.Parts.Add({ TEXT("Shaft_R"), ECarPart::Stretch, FVector(0, 1.31, .66), FVector(0, 1.44, .80), 1 });
	C.Seat = FVector(55, -29.5, -24); // the buggy's seat is off to one side, and here it's in the middle
#if WB_NEW_CARS > 2
	C.Exhaust = FVector(-38.5, 64, 102); C.FlameWay = FVector(-0.15, 0.19, 0.97); // the first of four pipes on each side, all pointing up and out
	C.Pipes = 4; C.NextPipe = FVector(-27, 0, 12); C.ExhaustPart = "Engine";
#else
	C.Exhaust = FVector(-79, 64, 120); C.FlameWay = FVector(-0.15, 0, 0.97); // the middle of the pipes
#endif
	C.FlameSize = 0.85f; C.DustSize = 1.3f; C.EnginePitch = 0.8f; // its pipes point up, so long jets stood over the road ahead
	C.Box = FVector2f(320, 133); C.WaveSize = 1.2f;
	C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// All of it is engine. It goes straight, and corners are something that happens to it.
		T.SteerAngleSlow = 27.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 11.f);
		T.SteerResponse *= 0.8f; T.TurnIn *= 0.75f;
		// There is little room above the wheels: at 12 cm the back axle would touch the engine. The game lets them come up 4 cm more than this.
		T.TravelUp = 0.07f; T.TravelDown = 0.12f; T.SpringHz = 2.3f;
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
	Wheels(C, 0.95f, -2.15f, 0.48f, 0.95f, 2.15f, 0.48f);
	Axles(C);
	const FVector Behind(1, -1, 1); // both ends are the same
	const FHung Front = { FVector(.42, -2.03, .93), FVector(.40, -2.03, .50), FVector(.34, -1.25, .43), FVector(.44, -2.07, .38) };
	HangSprings(C, Front, { Front.Top * Behind, Front.Low * Behind, Front.LinkTop * Behind, Front.LinkLow * Behind });
	C.Parts.Add({ TEXT("Shaft_F"), ECarPart::Stretch, FVector(0, -1.25, .47), FVector(0, -1.81, .49), 0 });
	C.Parts.Add({ TEXT("Shaft_R"), ECarPart::Stretch, FVector(0, 1.25, .47), FVector(0, 1.81, .49), 1 });
	C.Seat = FVector(80, 0, 0);
	C.Exhaust = FVector(-329, 72, -56.5); // two gold trumpets
	C.FlameSize = 1.2f; C.DustSize = 1.2f; C.EnginePitch = 0.85f;
	C.Box = FVector2f(330, 115); C.WaveSize = 1.3f;
	C.Feel = [](UBuggyTuning& T)
	{
		// Long and soft. It needs a wide turn, and in a drift the back end swings out much farther than anybody expects.
		T.SteerAngleSlow = 30.f; T.SteerResponse *= 0.75f; T.TurnIn *= 0.75f;
		T.DriftAngle *= 1.2f; T.DriftSnap *= 0.85f; T.DriftSwitchSeconds *= 1.2f;
		T.LeanAmount *= 1.25f; T.TravelUp = 0.15f; T.TravelDown = 0.20f; T.SpringHz = 1.45f;
		T.FlipRate *= 0.8f; T.FlipBuild *= 0.7f; T.HillHelp = FMath::Max(T.HillHelp, 0.7f);
		T.CamDistance *= 1.2f; T.CamHeight *= 1.08f; T.CamTurn *= 0.9f;
	};
	return C;
}
#endif
