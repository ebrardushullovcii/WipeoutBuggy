#include "CarCart.h"
#include "BuggyTuning.h"

// Places from art/finds/README.md. The left pull and the squeak are in Finds.cpp, because the wheel is what makes this car.
FCarModel MakeShoppingCart()
{
	FCarModel C;
	C.Name = "ShoppingCart";
	C.Folder = TEXT("/Game/Art/Cars/ShoppingCart/");
	C.HullHeight = 92.f; C.Mass = 700.f; C.CentreOfMass = -28.f;
	C.Hull = FVector(166, 80, 30);
	C.Roof = FVector(-10, 0, 58); C.RoofSize = FVector2f(52, 80);
	for (int32 i = 0; i < 4; ++i) { C.Wheels[i] = FVector(i < 2 ? 138 : -138, i % 2 ? 98 : -98, 46); C.Radius[i] = 46.f; }
	// The forks do what the buggy's calipers do: steer and ride along with their wheel, but don't spin.
	C.CaliperMesh[0] = TEXT("Fork_FR"); C.CaliperMesh[1] = TEXT("Fork_FL"); C.CaliperMesh[2] = TEXT("Fork_RR"); C.CaliperMesh[3] = TEXT("Fork_RL");
	C.Seat = FVector(-10, 0, 62);
	C.Exhaust = FVector(-236, 45, -8); // two fire extinguishers
	C.FlameSize = 0.9f; C.DustSize = 0.8f; C.EnginePitch = 1.3f;
	C.Box = FVector2f(202, 121);
	C.PartsAt = FVector(1.05, 1.05, 1.1);
	C.Feel = [](UBuggyTuning& T)
	{
		// Stiff little castors under a tall basket: it turns in quickly, rattles over everything and leans a lot.
		T.SteerAngleSlow = 25.f; T.SteerResponse *= 1.15f; T.GripStiffness *= 0.9f;
		T.LeanAmount *= 1.25f; T.TravelUp = 0.12f; T.TravelDown = 0.10f; T.SpringHz = 2.2f;
	};
	return C;
}
