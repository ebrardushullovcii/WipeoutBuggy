#pragma once

#include "CoreMinimal.h"

class UBuggyTuning;

/** The five newest cars are hooked in: CarsNew, NewCars, NewCarTricks, NewCarLooks and NewCarPages. */
#define WB_NEW_CARS 3

/** How a part of a car follows the wheels. Places are in the art's own axes, in metres, as the README of each car lists them. */
enum class ECarPart : uint8
{
	Axle,      // rides between a pair of wheels and tilts with them
	Stretch,   // hangs between a point on the body and one on the axle, and gets longer and shorter
	Aim,       // the same, but keeps its length and sits at the body's end
	AimLow,    // keeps its length and sits at the axle's end
	Weight,    // floats up a little in the air and slams down just after the wheels
	Jaw,       // drops open on hard landings
	Flap,      // exhaust lid
	Fork,      // turns with the steering. To is the direction of its slanted stem
	Slider,    // turns with the fork and slides along it with the front wheel
	Swingarm,  // turns about its pivot so its end follows the rear wheel
};

struct FCarPart
{
	const TCHAR* Mesh;
	ECarPart Kind;
	FVector At = FVector::ZeroVector;
	/** The other end, for parts that hang between two points. */
	FVector To = FVector::ZeroVector;
	/** 0 front, 1 rear. */
	int32 Axle = 0;
};

/** What sets one car apart from another, besides its numbers in data/cars.csv: its shape, its parts, its size and how heavy it feels. */
struct FCarModel
{
	FName Name;
	/** Folder with the meshes. Body, and every wheel, caliper and part by its name in the art. */
#if PLATFORM_IOS
	const TCHAR* Folder = TEXT("/Game/Art/One/car/");
#else
	const TCHAR* Folder = TEXT("/Game/Art/Car/");
#endif

	// ---- the body that bumps into things, in cm. The box floats HullHeight above the ground at rest.
	float HullHeight = 82.f, Mass = 900.f, CentreOfMass = -16.f;
	FVector Hull = FVector(158, 78, 26), Inertia = FVector(1.5f, 1.25f, 1.15f);
	FVector Roof = FVector(-25, 0, 62);
	FVector2f RoofSize = FVector2f(48, 78);

	// ---- wheels: front left, front right, rear left, rear right as the driver sees them. In cm from the middle of the car on the ground.
	FVector Wheels[4] = { FVector(104.5, -98.8, 49.3), FVector(104.5, 98.8, 49.3), FVector(-104.0, -98.8, 56.9), FVector(-104.0, 98.8, 56.9) };
	float Radius[4] = { 49.f, 49.f, 57.f, 57.f };
	/** Two wheels: the bike balances on hidden ones to each side and leans into its turns. */
	bool bBike = false;
	float MostLean = 48.f;

	TArray<FCarPart> Parts;
	/** Meshes of parts that hang between two points: true if they point straight down in their file, false if they lie as in the finished car. */
	bool bHangDown = true;
	/** Meshes of the wheels, and of the calipers behind them if there are any. */
	const TCHAR* WheelMesh[4] = { TEXT("Wheel_FR"), TEXT("Wheel_FL"), TEXT("Wheel_RR"), TEXT("Wheel_RL") }; // the art names sides as seen from the front
	const TCHAR* CaliperMesh[4] = { TEXT("Caliper_FR"), TEXT("Caliper_FL"), TEXT("Caliper_RR"), TEXT("Caliper_RL") };
	/** From the art's axes (metres, facing -Y) to the car's body (cm, facing +X, seen from the middle of its box). */
	FVector FromArt(const FVector& V) const { return FVector(-V.Y * 100.0, -V.X * 100.0, V.Z * 100.0 - HullHeight); }
	/** Where the driver sits compared to the buggy, in cm. */
	FVector Seat = FVector::ZeroVector;
	/** The driver in the pose for this car, and the move that loops while driving. */
	const TCHAR* Driver = TEXT("/Game/Art/Driver/Driver.Driver");
	const TCHAR* DriverMove = TEXT("/Game/Art/Driver/Nitro_Drive.Nitro_Drive");
	/** Exhausts in cm from the middle of the box, on the right side. The left one mirrors it. */
	FVector Exhaust = FVector(-182, 58, -14), FlameWay = FVector(-1, 0.06, 0);
	/** More than one pipe on each side: how many, and how far it is from one to the next. FlameWay points to the right there, and the left side mirrors that too. */
	int32 Pipes = 1;
	FVector NextPipe = FVector::ZeroVector;
	/** Only the exhaust on the right, nothing on the left. */
	bool bOnePipe = false;
	/** Moving part carrying these outlets. None means they are fixed to the body. */
	FName ExhaustPart;
	static constexpr int32 MaxJets = 8;
	int32 JetCount() const { return FMath::Clamp(Pipes * (bOnePipe ? 1 : 2), 1, MaxJets); }
	// Right, left, then the next pair back along the engine.
	FVector PipeSide(int32 i) const { return FVector(1, !bOnePipe && i % 2 ? -1 : 1, 1); }
	FVector PipeAt(int32 i) const { return (Exhaust + NextPipe * (bOnePipe ? i : i / 2)) * PipeSide(i); }
	float FlameSize = 1.f, DustSize = 1.f;
	/** Only for cars without recordings in art/sound: below 1 a big slow engine, above 1 a small quick one. */
	float EnginePitch = 1.f;

	/** Half its length and width, for running into surfers. */
	FVector2f Box = FVector2f(190, 125);
	/** For weapon parts without a place of their own on this car: where they go compared to the buggy (to the side, along, up), and how big they are. */
	FVector PartsAt = FVector::OneVector;
	float PartSize = 1.f;
	/** How much bigger the car's own wave has to be to fit it. */
	float WaveSize = 1.f;
	/** A boat: it floats at any speed and needs no surfboard. */
	bool bFloats = false;
	/** How deep its wheels are under water then, in cm. */
	float Draft = 0.f;

	/** The part of the driving that belongs to the kind of car and not to its upgrades: weight, springs, camera. Runs after the numbers from data/cars.csv. */
	void (*Feel)(UBuggyTuning&) = nullptr;

	/** By its name in data/cars.csv. A car without a model yet drives as the buggy. */
	static const FCarModel& Of(FName Name);
	/** Every car that has a model, in the order of data/cars.csv. */
	static TArray<FName> Ready();
	/** The three stages for trying a car out: 0 new, 1 today's with about two thirds of its upgrades, 2 everything. */
	static const TMap<FName, int32>& Levels(int32 Stage);
	/** All driving numbers of a car at one of those stages. */
	static void Numbers(FName Car, int32 Stage, UBuggyTuning& Into);
};
