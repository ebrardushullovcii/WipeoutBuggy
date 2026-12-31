#include "CarDeck.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "RaceDirector.h"
#include "RaceLean.h"

bool ACarDeck::bEvacuation = true;
bool ACarDeck::bSlide = true;
bool ACarDeck::bFurniture = true;

void ACarDeck::BeginPlay()
{
	Super::BeginPlay();
	const auto Under = [](const UStaticMesh* M, FStands& S)
	{
		const FBox Box = M->GetBoundingBox();
		S.At = FTransform(FVector(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z));
		S.Half = FVector2D(Box.GetExtent().X, Box.GetExtent().Y);
	};
	TInlineComponentArray<UInstancedStaticMeshComponent*> Batches(this);
	for (const UInstancedStaticMeshComponent* C : Batches)
	{
		if (!C->GetStaticMesh()) continue;
		FStands Own;
		Under(C->GetStaticMesh(), Own);
		for (int32 i = 0; i < C->GetInstanceCount(); ++i)
		{
			FTransform At;
			if (!C->GetInstanceTransform(i, At, true)) continue;
			const FVector Size = At.GetScale3D().GetAbs();
			Still.Add({ FTransform(At.GetRotation(), At.TransformPosition(Own.At.GetLocation())), FVector2D(Own.Half.X * Size.X, Own.Half.Y * Size.Y) });
		}
	}
	for (const FParkingBay& B : Bays)
	{
		FStands& S = Moving.AddDefaulted_GetRef();
		if (B.Car && B.Car->GetStaticMeshComponent()->GetStaticMesh()) Under(B.Car->GetStaticMeshComponent()->GetStaticMesh(), S);
	}
	Spots.Setup(this);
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

void ACarDeck::DrawSpots(const ARaceDirector& Race)
{
	const FRacer* Driver = Race.GetPlayer();
	const bool bDraw = bEvacuation && bFurniture && Driver && FSceneShade::Dark > 0.f && !Bays.IsEmpty();
	if (!bDraw && !bSpots) return;
	Spots.Art.Begin();
	bSpots = false;
	const auto Near = [Driver](const FVector& At) { return FVector::DistSquared(At, Driver->Pos) < FMath::Square(17000.); };
	if (bDraw)
	{
		// Cars and boats are as wide at the bottom as anywhere, so their spot has to reach out from under them.
		constexpr double Out = 1.4;
		for (const FStands& S : Still) if (Near(S.At.GetLocation())) { Spots.Put(S.At, S.Half * Out); bSpots = true; }
		for (int32 i = 0; i < Bays.Num() && i < Moving.Num(); ++i)
		{
			if (!Bays[i].Car || !Near(Bays[i].Car->GetActorLocation())) continue;
			const FTransform At = Bays[i].Car->GetActorTransform();
			const FVector Size = At.GetScale3D().GetAbs();
			Spots.Put(FTransform(At.GetRotation(), At.TransformPosition(Moving[i].At.GetLocation())), FVector2D(Moving[i].Half.X * Size.X, Moving[i].Half.Y * Size.Y) * Out);
			bSpots = true;
		}
	}
	Spots.Art.End();
}
