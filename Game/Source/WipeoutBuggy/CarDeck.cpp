#include "CarDeck.h"
#include "Engine/StaticMeshActor.h"
#include "RaceDirector.h"
#include "RaceLean.h"

bool ACarDeck::bEvacuation = true;
bool ACarDeck::bSlide = true;
bool ACarDeck::bFurniture = true;

void ACarDeck::BeginPlay()
{
	Super::BeginPlay();
	Show();
}

void ACarDeck::Park()
{
	for (FParkingBay& B : Bays)
	{
		if (B.Car && B.Travel > 0.f && !B.Path.IsEmpty()) B.Car->SetActorTransform(B.Path[0]);
		B.Travel = B.Speed = 0.f;
	}
}

void ACarDeck::Show()
{
	const bool bHide = !bFurniture || !bEvacuation;
	SetActorHiddenInGame(bHide);
	if (OldParking) OldParking->SetActorHiddenInGame(!bFurniture || bEvacuation);
	for (const FParkingBay& B : Bays) if (B.Car) B.Car->SetActorHiddenInGame(bHide);
	if (bHide || !bSlide) Park();
}

void ACarDeck::Roll(const ARaceDirector& Race, float Dt, float Lean)
{
	if (!bEvacuation || !bSlide || !bFurniture) return;
	if (LastRace != Race.GetRuns())
	{
		LastRace = Race.GetRuns();
		Park();
	}
	const FRacer* Driver = Race.GetPlayer();
	if (!Driver || Race.GetPhase() != ERacePhase::Race || Bays.IsEmpty()) return;
	const float Here = Driver->Spot.S;
	if (Here < Bays[0].Station - 90.f || Here > Bays.Last().Station + 120.f) return;
	// Same gravity as RaceLean, including the pull to port. Only these props change.
	for (FParkingBay& B : Bays)
	{
		const float Left = B.Station - Here;
		const int32 End = B.Path.Num() - 1;
		if (!B.Car || Left > 72.f || Left < -100.f || B.Travel >= End) continue;
		const float Angle = Lean * ARaceLean::ShareAt(B.Station);
		const FVector Gravity(0., -9.81 * FMath::Sin(FMath::DegreesToRadians(Angle)), -9.81);
		const int32 i = FMath::FloorToInt(B.Travel);
		const FVector Down = (B.Path[i + 1].GetLocation() - B.Path[i].GetLocation()).GetSafeNormal();
		const float Accel = float(Gravity | Down) - .65f;
		B.Speed = FMath::Max(0.f, B.Speed + Accel * Dt);
		if (B.Speed == 0.f) continue;
		// Ease into the wheel stop at the end of the bay.
		B.Speed = FMath::Min(B.Speed, FMath::Sqrt(12.f * (End - B.Travel)));
		B.Travel = FMath::Min(float(End), B.Travel + B.Speed * Dt);
		const int32 k = FMath::Min(FMath::FloorToInt(B.Travel), End - 1);
		FTransform Pose;
		Pose.Blend(B.Path[k], B.Path[k + 1], B.Travel - k);
		B.Car->SetActorTransform(Pose);
	}
}
