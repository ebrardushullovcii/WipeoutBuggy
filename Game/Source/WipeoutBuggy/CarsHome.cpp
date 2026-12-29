// Shape and feel of the five cars that are at home somewhere. Their other numbers are in data/cars.csv, and what makes them at home is in HomeCars.cpp.
// All places are those of the finished models, from art/five-more-cars/source.
#include "CarsHome.h"
#include "BuggyTuning.h"

namespace
{
	/** Wheels from the art's axes: half the track, how far along (minus is the front), radius. */
	void PutWheels(FCarModel& C, float FrontX, float FrontY, float FrontR, float RearX, float RearY, float RearR)
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const bool bFront = i < 2;
			const float X = (bFront ? FrontX : RearX) * 100.f, R = (bFront ? FrontR : RearR) * 100.f;
			C.Wheels[i] = FVector(-(bFront ? FrontY : RearY) * 100.f, i % 2 ? X : -X, R);
			C.Radius[i] = R;
		}
	}
	/** Where the driver sits, from the place in the art that the seat was built around. */
	FVector SeatAt(float X, float Y, float Z) { return FVector(-Y * 100.f, -X * 100.f, Z * 100.f); }
}

FCarModel MakeSnowCat()
{
	FCarModel C;
	C.Name = "SnowCat";
	C.Folder = TEXT("/Game/Art/Cars/SnowCat/");
	C.HullHeight = 88.f; C.Mass = 1250.f; C.CentreOfMass = -34.f;
	C.Hull = FVector(182, 90, 28); C.Inertia = FVector(1.6f, 1.3f, 1.2f);
	C.Roof = FVector(-30, 0, 62); C.RoofSize = FVector2f(50, 74);
	PutWheels(C, 0.86f, -1.05f, 0.50f, 0.86f, 1.12f, 0.50f);
	C.Seat = SeatAt(.299f, .42f, .25f);
	C.Exhaust = FVector(-187, 37, -34);
	C.FlameSize = 0.9f; C.DustSize = 1.2f; C.EnginePitch = 0.72f;
	C.Box = FVector2f(215, 121); C.WaveSize = 1.05f;
	C.PartsAt = FVector(0.95, 0.95, 1.05); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// It never slips and it never hurries. Snow counts as grass, so that is where it walks like at home.
		T.SteerAngleSlow = 33.f; T.SteerResponse *= 0.9f; T.GripStiffness *= 1.15f;
		T.DriftAngle *= 0.85f; T.LeanAmount *= 1.1f; T.TravelUp = 0.16f; T.TravelDown = 0.22f; T.SpringHz = 1.7f;
		T.HillHelp = FMath::Max(T.HillHelp, 0.85f); T.FlipRate *= 0.85f; T.RollGuard *= 1.2f;
		T.Grass.Grip = FMath::Max(T.Grass.Grip, 1.f) * 1.06f; T.Grass.TopSpeed = FMath::Max(T.Grass.TopSpeed, 1.f); T.Grass.Accel = FMath::Max(T.Grass.Accel, 1.f) * 1.05f; T.Grass.Rumble *= 0.5f;
		T.CamDistance *= 1.05f; T.CamHeight *= 1.06f;
	};
	return C;
}

FCarModel MakePopcornHarvester()
{
	FCarModel C;
	C.Name = "PopcornHarvester";
	C.Folder = TEXT("/Game/Art/Cars/PopcornHarvester/");
	C.HullHeight = 86.f; C.Mass = 1300.f; C.CentreOfMass = -34.f;
	// The reel in front may touch things, or it would climb every fence.
	C.Hull = FVector(170, 92, 28); C.Inertia = FVector(1.5f, 1.25f, 1.2f);
	C.Roof = FVector(0, 0, 64); C.RoofSize = FVector2f(50, 76);
	PutWheels(C, 0.93f, -0.82f, 0.56f, 0.84f, 1.32f, 0.38f);
	C.Seat = SeatAt(.299f, -.22f, .28f);
	C.Exhaust = FVector(-49, 60, 113); C.FlameWay = FVector(-0.83, 0, 0.55); C.bOnePipe = true; // the stack on its right side
	C.FlameSize = 0.8f; C.DustSize = 1.2f; C.EnginePitch = 0.8f;
	C.Box = FVector2f(232, 124); C.WaveSize = 1.1f;
	C.PartsAt = FVector(1.0, 0.95, 1.1); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// Big wheels in front and small ones behind, so it swings its tail round like every harvester. Mud is only wet corn field.
		T.SteerAngleSlow = 35.f; T.SteerResponse *= 0.85f; T.TurnIn *= 0.95f; T.DriftSwitchSeconds *= 1.1f;
		T.LeanAmount *= 1.15f; T.TravelUp = 0.15f; T.TravelDown = 0.20f; T.SpringHz = 1.6f; T.HillHelp = FMath::Max(T.HillHelp, 0.75f);
		T.FlipRate *= 0.85f; T.RollGuard *= 1.1f;
		T.Mud.TopSpeed = FMath::Max(T.Mud.TopSpeed, 0.96f); T.Mud.Accel = FMath::Max(T.Mud.Accel, 0.95f); T.Mud.Grip = FMath::Max(T.Mud.Grip, 0.92f); T.Mud.Drag = FMath::Min(T.Mud.Drag, T.Grass.Drag);
		T.CamDistance *= 1.08f; T.CamHeight *= 1.08f;
	};
	return C;
}

FCarModel MakeRunawayPiano()
{
	FCarModel C;
	C.Name = "RunawayPiano";
	C.Folder = TEXT("/Game/Art/Cars/RunawayPiano/");
	C.HullHeight = 84.f; C.Mass = 1050.f; C.CentreOfMass = -36.f;
	C.Hull = FVector(172, 84, 26); C.Inertia = FVector(1.5f, 1.25f, 1.15f);
	C.Roof = FVector(-10, 0, 66); C.RoofSize = FVector2f(50, 80);
	PutWheels(C, 0.98f, -1.12f, 0.37f, 0.98f, 1.12f, 0.37f);
	C.Seat = SeatAt(.299f, .02f, .30f);
	// The metronome on the tail blows through its dial. The pendulum still ticks in front of it.
	C.Exhaust = FVector(-144, -2, 46); C.FlameWay = FVector(-1, 0, .1); C.bOnePipe = true;
	C.FlameSize = 0.9f; C.EnginePitch = 1.25f;
	C.Box = FVector2f(178, 116);
	C.PartsAt = FVector(0.92, 0.9, 1.1); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// Brass castors on a dance floor: it swings into a drift by itself, holds it as long as you like and comes out softly.
		T.SteerAngleSlow = 34.f; T.TurnIn *= 1.1f; T.GripStiffness *= 0.85f;
		T.DriftAngle *= 1.12f; T.DriftSnap *= 0.9f; T.DriftSwitchSeconds *= 0.85f; T.DriftBrake *= 0.8f;
		T.LeanAmount *= 0.85f; T.TravelUp = 0.09f; T.TravelDown = 0.14f; T.SpringHz = 2.0f; T.FlipRate *= 0.9f;
		T.Wood.Grip = FMath::Max(T.Wood.Grip, 1.f) * 1.08f; T.Wood.TopSpeed = FMath::Max(T.Wood.TopSpeed, 1.f) * 1.04f;
		T.Grass.TopSpeed *= 0.95f; T.Grass.Accel *= 0.95f;
	};
	return C;
}

FCarModel MakeLostLuggage()
{
	FCarModel C;
	C.Name = "LostLuggage";
	C.Folder = TEXT("/Game/Art/Cars/LostLuggage/");
	C.HullHeight = 80.f; C.Mass = 680.f; C.CentreOfMass = -28.f;
	C.Hull = FVector(166, 88, 26); C.Inertia = FVector(1.6f, 1.3f, 1.2f);
	C.Roof = FVector(-10, 0, 62); C.RoofSize = FVector2f(48, 74);
	PutWheels(C, 0.93f, -1.10f, 0.35f, 0.93f, 1.12f, 0.35f);
	C.Seat = SeatAt(.299f, -.02f, .26f);
	// The two black sockets of the telescoping suitcase handle double as boosters.
	C.Exhaust = FVector(-160, 46, 44); C.FlameWay = FVector(-1, .12, 0);
	C.FlameSize = 1.2f; C.DustSize = 0.9f; C.EnginePitch = 1.5f;
	C.Box = FVector2f(180, 117);
	C.PartsAt = FVector(0.95, 0.9, 0.95); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// Four little wheels that were only ever tested on polished floors. There they are the fastest ones around.
		T.SteerAngleSlow = 32.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 13.f); T.SteerResponse *= 1.05f;
		T.LeanAmount *= 0.8f; T.TravelUp = 0.08f; T.TravelDown = 0.13f; T.SpringHz = 2.3f; T.Bounciness = 1.1f; T.FlipRate *= 1.1f;
		T.Grass.TopSpeed *= 0.93f; T.Grass.Accel *= 0.92f; T.Grass.Rumble *= 1.4f;
	};
	return C;
}

FCarModel MakeFlyingSaucer()
{
	FCarModel C;
	C.Name = "FlyingSaucer";
	C.Folder = TEXT("/Game/Art/Cars/FlyingSaucer/");
	C.HullHeight = 82.f; C.Mass = 620.f; C.CentreOfMass = -28.f;
	C.Hull = FVector(140, 104, 24); C.Inertia = FVector(1.5f, 1.4f, 1.5f);
	C.Roof = FVector(-10, 0, 60); C.RoofSize = FVector2f(48, 72);
	PutWheels(C, 0.90f, -0.98f, 0.40f, 0.90f, 0.98f, 0.40f);
	C.Seat = SeatAt(.299f, .06f, .22f);
	// The two little jelly tail lights on the saucer rim are served flambé.
	C.Exhaust = FVector(-114, 79, 10); C.FlameWay = FVector(-1, .22, .18);
	C.FlameSize = 0.8f; C.DustSize = 0.8f; C.EnginePitch = 1.8f;
	C.Box = FVector2f(158, 124); C.WaveSize = 0.95f;
	C.PartsAt = FVector(0.95, 0.8, 1.05); C.PartSize = 0.62f;
	C.Feel = [](UBuggyTuning& T)
	{
		// A plate is made for flying. On the ground it is still a plate, and slides like one.
		T.SteerAngleSlow = 36.f; T.TurnIn *= 1.05f; T.GripStiffness *= 0.8f; T.DriftSwitchSeconds *= 0.85f;
		T.AirLean *= 1.4f; T.AirTurn *= 1.7f; T.FlipRate *= 1.15f; T.FlipBuild *= 1.15f; T.Bounciness = 0.8f;
		T.LeanAmount *= 0.9f; T.TravelUp = 0.12f; T.TravelDown = 0.20f; T.SpringHz = 1.8f;
	};
	return C;
}
