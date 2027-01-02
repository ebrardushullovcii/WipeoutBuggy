#include "TripDrive.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "MapForces.h"

void TripDrive::Add(const FEndlessLand& Land, const FVector2D& At, const FLandMix& Mix, float Pool, ABuggyPawn& Car, float Dt, FMapForces& Forces)
{
	const bool bGround = Car.GetState().GroundedWheels > 0;
	// 1 on a road, 0 three metres beside it.
	const float Road = 1.f - FMath::Clamp((float(FMath::Abs(Land.RoadLine(Mix, At.X / 100., At.Y / 100.))) - 6.5f) / 3.f, 0.f, 1.f);
	float Share = 0.f, Boost = 0.f;
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FLandZone& Z = Land.AllZones()[Mix.Zone[i]];
		Share += Mix.Share[i] * (FMath::Lerp(Z.OffRoad, Z.OnRoad, Road) - 1.f);
		Boost += Mix.Share[i] * Z.RoadBoost * Road;
	}
	// Water has a grip of its own. Loose ground never takes more than half: the car drifts on it, and still goes where it points.
	Forces.Grip = FMath::Max(Forces.Grip * (1.f + Share * Ground * (1.f - Pool)), FMath::Min(Forces.Grip, .5f));
	if (bGround && Boost > 0.f && Car.GetState().Velocity.Size2D() > 1000.) Car.AddBoost(Dt * Boost * Roads);
	if (Pool <= 0.f) return;
	const FVector2f Flow = Land.River(At, Mix) * River * 100.f * Pool;
	// Downstream it carries the car. Upstream it holds back much less, so nobody is stuck in a river.
	const FVector Nose = Car.GetActorForwardVector();
	const float With = Nose.X * Flow.X + Nose.Y * Flow.Y < 0. ? .3f : 1.f;
	Forces.Carry += FVector(Flow.X * With, Flow.Y * With, 0.);
}
