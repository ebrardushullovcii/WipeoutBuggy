// The cars. A new one needs its meshes (Tools/export_cars.py), its numbers in data/cars.csv and one entry here.
#include "CarModels.h"
#include "CarCart.h"
#include "CarsNew.h"
#include "CarsHome.h"
#include "Trucks.h"
#include "BuggyTuning.h"
#include "GameData.h"
#include "Misc/PackageName.h"
#include "UObject/Package.h"
#include "UObject/StrongObjectPtr.h"

namespace
{
	FCarModel MakeBuggy() { FCarModel C; C.Name = "Buggy"; return C; }

	FCarModel MakeMonsterTruck()
	{
		FCarModel C;
		C.Name = "MonsterTruck";
		C.Folder = TEXT("/Game/Art/Cars/MonsterTruck/");
		C.HullHeight = 128.f; C.Mass = 1700.f; C.CentreOfMass = -34.f;
		C.Hull = FVector(222, 92, 32); C.Inertia = FVector(1.35f, 1.15f, 1.1f);
		C.Roof = FVector(-10, 0, 92); C.RoofSize = FVector2f(62, 96);
		for (int32 i = 0; i < 4; ++i) { C.Wheels[i] = FVector(i < 2 ? 142 : -142, i % 2 ? 136 : -136, 93); C.Radius[i] = 93.f; }
		for (int32 A = 0; A < 2; ++A)
		{
			const double Y = A ? 1.0 : -1.0; // the front is at -Y in the art
			C.Parts.Add({ A ? TEXT("Axle_R") : TEXT("Axle_F"), ECarPart::Axle, FVector(0, Y * 1.42, 0.93), FVector::ZeroVector, A });
			C.Parts.Add({ A ? TEXT("Shaft_R") : TEXT("Shaft_F"), ECarPart::Stretch, FVector(0, Y * 0.66, 1.24), FVector(0, Y * 1.02, 0.95), A });
			for (int32 S = 0; S < 2; ++S)
			{
				const double X = S ? 1.0 : -1.0; // L is at -X
				static const TCHAR* Names[4][4] = { { TEXT("Spring_FL"), TEXT("ShockTop_FL"), TEXT("ShockRod_FL"), TEXT("Link_FL") }, { TEXT("Spring_FR"), TEXT("ShockTop_FR"), TEXT("ShockRod_FR"), TEXT("Link_FR") },
					{ TEXT("Spring_RL"), TEXT("ShockTop_RL"), TEXT("ShockRod_RL"), TEXT("Link_RL") }, { TEXT("Spring_RR"), TEXT("ShockTop_RR"), TEXT("ShockRod_RR"), TEXT("Link_RR") } };
				const TCHAR* const* N = Names[A * 2 + S];
				const FVector Top(X * 0.58, Y * 1.42, 1.92), Low(X * 0.62, Y * 1.42, 1.03);
				C.Parts.Add({ N[0], ECarPart::Stretch, Top, Low, A });
				C.Parts.Add({ N[1], ECarPart::Aim, Top, Low, A });
				C.Parts.Add({ N[2], ECarPart::AimLow, Top, Low, A });
				C.Parts.Add({ N[3], ECarPart::Stretch, FVector(X * 0.38, Y * 0.62, 1.13), FVector(X * 0.52, Y * 1.34, 0.80), A });
			}
		}
		C.Parts.Add({ TEXT("TenTon"), ECarPart::Weight, FVector(0.13, 1.56, 1.76) });
		C.Parts.Add({ TEXT("Jaw"), ECarPart::Jaw, FVector(0, -2.02, 1.30) });
		C.Parts.Add({ TEXT("Flap_L"), ECarPart::Flap, FVector(1.035, 1.385, 2.935) });
		C.Parts.Add({ TEXT("Flap_R"), ECarPart::Flap, FVector(-1.035, 1.385, 2.935) });
		C.Seat = FVector(-12, 0, 90);
		C.Exhaust = FVector(-140, 103.5, 170); C.FlameWay = FVector(-0.5, 0, 0.87); // out of the two stacks behind the cab
		C.FlameSize = 1.6f; C.DustSize = 1.7f; C.EnginePitch = 0.7f;
		C.Box = FVector2f(285, 185); C.WaveSize = 1.5f;
		C.Feel = [](UBuggyTuning& T)
		{
			// Heavy: it answers slowly, wallows on long soft springs and keeps rolling, but nothing stops it.
			T.SteerAngleSlow = 33.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 14.f);
			T.SteerResponse *= 0.55f; T.TurnIn *= 0.62f; T.GripStiffness *= 0.75f;
			T.LeanAmount = 0.46f; T.AntiRoll = 0.24f; T.FreeLean = 20.f;
			T.TravelUp = 0.30f; T.TravelDown = 0.35f; T.SpringHz = 1.3f;
			T.DriftAngle *= 0.72f; T.DriftTurn *= 0.8f; T.DriftSwitchSeconds *= 1.25f; T.DriftSnap *= 0.75f;
			T.FlipRate *= 0.8f; T.FlipMinAir = 1.7f; T.FlipBuild *= 0.7f; T.AirLean *= 0.75f; T.RightingRate *= 0.85f;
			T.HillHelp = 0.8f;
			T.CamDistance *= 1.2f; T.CamHeight *= 1.2f; T.CamTurn *= 0.85f; T.CamShake *= 1.5f;
		};
		return C;
	}

	FCarModel MakeMotorcycle()
	{
		FCarModel C;
		C.Name = "Motorcycle";
		C.Folder = TEXT("/Game/Art/Cars/Motorcycle/");
		C.HullHeight = 66.f; C.Mass = 420.f; C.CentreOfMass = -24.f;
		C.Hull = FVector(100, 34, 24); C.Inertia = FVector(2.4f, 1.3f, 1.3f);
		C.Roof = FVector(-14, 0, 62); C.RoofSize = FVector2f(34, 40);
		C.bBike = true; C.bHangDown = false;
		C.WheelMesh[0] = TEXT("FrontWheel"); C.WheelMesh[2] = TEXT("RearWheel"); C.WheelMesh[1] = C.WheelMesh[3] = nullptr;
		for (const TCHAR*& M : C.CaliperMesh) M = nullptr;
		const float Track = 46.f; // the hidden wheels to each side
		for (int32 i = 0; i < 4; ++i) { C.Wheels[i] = FVector(i < 2 ? 98.5 : -84.5, i % 2 ? Track : -Track, i < 2 ? 41.0 : 49.5); C.Radius[i] = i < 2 ? 41.f : 49.5f; }
		C.Parts.Add({ TEXT("Steer"), ECarPart::Fork, FVector(0, -0.66029, 1.06381), FVector(0, 0.445, 0.896) });
		C.Parts.Add({ TEXT("Slider"), ECarPart::Slider, FVector(0, -0.84266, 0.6966) });
		C.Parts.Add({ TEXT("Swingarm"), ECarPart::Swingarm, FVector(0, 0.178, 0.548), FVector(0, 0.845, 0.495), 1 });
		for (int32 S = 0; S < 2; ++S)
		{
			const double X = S ? -1.0 : 1.0; // here L is at +X
			C.Parts.Add({ S ? TEXT("ShockTop_R") : TEXT("ShockTop_L"), ECarPart::Aim, FVector(X * 0.321, 0.313, 0.919), FVector(X * 0.336, 0.606, 0.531), 1 });
			C.Parts.Add({ S ? TEXT("ShockRod_R") : TEXT("ShockRod_L"), ECarPart::AimLow, FVector(X * 0.321, 0.313, 0.919), FVector(X * 0.336, 0.606, 0.531), 1 });
		}
		C.Driver = TEXT("/Game/Art/Rider/Rider.Rider"); C.DriverMove = TEXT("/Game/Art/Rider/Nana_Ride.Nana_Ride");
		C.Exhaust = FVector(-128, 47, 30); C.FlameWay = FVector(-0.949, 0.068, 0.309); // both pipes point up and a little out, see art/motorcycle/source/panels.py
		C.FlameSize = 0.75f; C.DustSize = 0.7f; C.EnginePitch = 1.35f;
		C.Box = FVector2f(140, 60); C.WaveSize = 0.8f;
		C.PartsAt = FVector(0.36, 0.72, 0.82); C.PartSize = 0.62f; // a bike is narrow, so everything moves in and shrinks
		C.Feel = [](UBuggyTuning& T)
		{
			// Light and nervous: turns in at once, floats over jumps and spins quickly. Every bump throws it.
			T.SteerAngleSlow = 40.f; T.SteerResponse *= 1.35f; T.TurnIn *= 1.45f; T.GripStiffness *= 1.2f;
			T.LeanAmount = 0.f; T.AntiRoll = 1.1f; T.FreeLean = 7.f; T.RollGuard = 1.6f; T.TipEase = 1.f;
			T.TravelUp = 0.12f; T.TravelDown = 0.14f; T.SpringHz = 2.3f;
			T.DriftAngle *= 1.1f; T.DriftSwitchSeconds *= 0.6f; T.DriftSnap *= 1.3f;
			T.FlipRate *= 1.3f; T.FlipMinAir = 1.2f; T.FlipBuild *= 1.3f; T.AirLean *= 1.35f; T.AirTurn *= 1.3f;
			// As the owner left it in F1 on 24 December: 10 m back, 5.4 m up and 100 degrees wide, much farther than the first standard.
			T.CamDistance *= 1.19333f; T.CamHeight *= 1.15787f; T.CamTurn *= 1.075f; T.CamFov += 10.f;
		};
		return C;
	}

	const TArray<FCarModel>& All()
	{
		static const TArray<FCarModel> List = { MakeBuggy(), MakeMotorcycle(), MakeMonsterTruck(), MakeTowTruck(), MakeIceCreamTruck(), MakeShoppingCart(), MakeLawnmower(), MakeBumperCar(), MakeSwanBoat(), MakeDragster(), MakeStretchLimo(), MakeSnowCat(), MakePopcornHarvester(), MakeRunawayPiano(), MakeLostLuggage(), MakeFlyingSaucer() };
		return List;
	}
}

const FCarModel& FCarModel::Of(FName Name)
{
	const FCarModel* C = All().FindByPredicate([&](const FCarModel& X) { return X.Name == Name; });
	return C ? *C : All()[0];
}

TArray<FName> FCarModel::Ready()
{
	static TArray<FName> Out; // the art does not change while playing
	if (Out.Num()) return Out;
	for (const FDataRow& R : FGameData::Get().Table("cars").Rows)
	{
		const FName Name(*R.Cells[0]);
		// Only cars whose art is really there, so a copy without them still works.
		const FCarModel& C = Of(Name);
		if (C.Name == Name && FPackageName::DoesPackageExist(FString(C.Folder) + TEXT("Body"))) Out.Add(Name);
	}
	return Out;
}

const TMap<FName, int32>& FCarModel::Levels(int32 Stage)
{
	static const TMap<FName, int32> All3[3] = { {}, { { "Engine", 7 }, { "Suspension", 6 }, { "Tires", 6 }, { "Armor", 7 } }, { { "Engine", 10 }, { "Suspension", 10 }, { "Tires", 10 }, { "Armor", 10 } } };
	return All3[FMath::Clamp(Stage, 0, 2)];
}

void FCarModel::Numbers(FName Car, int32 Stage, UBuggyTuning& Into)
{
	for (TFieldIterator<FProperty> P(UBuggyTuning::StaticClass()); P; ++P) P->CopyCompleteValue_InContainer(&Into, &UBuggyTuning::Plain());
	// Today's buggy is what everything else is measured against, so it takes nothing from the table.
	if (Car == "Buggy" && Stage == 1) return;
	FGameData::Get().Car(Car, Levels(Stage)).Drive(Into);
}

const UBuggyTuning& UBuggyTuning::Plain()
{
	static TStrongObjectPtr<UBuggyTuning> Copy;
	if (!Copy) Copy.Reset(DuplicateObject(GetDefault<UBuggyTuning>(), GetTransientPackage()));
	return *Copy;
}
