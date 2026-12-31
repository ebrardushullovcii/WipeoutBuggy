// What's painted and pressed into the road of a race. See RaceMarks.h.
#include "RaceMarks.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInterface.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "RaceBelts.h"
#include "RaceFeel.h"
#include "RaceTrack.h"

namespace RaceMarkFacts
{
	/** They lie this far above the road, in cm. Lower ones flicker in the distance. */
	constexpr float Lift = 2.5f;
	/** Beyond this they're a thin line on the screen, so they aren't drawn, in cm. */
	constexpr int32 FadeFrom = 11000, FadeTo = 14000;

	/** The ground under a place on the road, if it's one that can carry paint. */
	static bool Ground(const UWorld& World, const FCollisionQueryParams& Query, const FVector& At, FVector& Out)
	{
		FHitResult Hit;
		if (!World.LineTraceSingleByChannel(Hit, At + FVector(0, 0, 150), At - FVector(0, 0, 150), ECC_Vehicle, Query) || Hit.ImpactNormal.Z < 0.6) return false;
		const UPhysicalMaterial* Kind = Hit.PhysMaterial.Get();
		const EPhysicalSurface Surface = Kind ? Kind->SurfaceType.GetValue() : SurfaceType_Default;
		if (Surface != SurfaceType_Default && Surface != SurfaceType1) return false; // grass, sand, mud and wood
		Out = Hit.ImpactPoint;
		return true;
	}
}

void FRaceMarks::Lay(AActor& Owner, const ARaceTrack& Track)
{
	Road = &Track;
	Laid = -1.f;
	Now = 0;
	UStaticMesh* Plane = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Plane.Plane")).TryLoad());
	UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
	if (!Plane || !Paint) return;
	UInstancedStaticMeshComponent* Mesh = NewObject<UInstancedStaticMeshComponent>(&Owner);
	Mesh->bDisableCollision = true;
	Mesh->SetupAttachment(Owner.GetRootComponent());
	Mesh->SetStaticMesh(Plane);
	Mesh->SetMaterial(0, Paint);
	Mesh->SetNumCustomDataFloats(5);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetGenerateOverlapEvents(false);
	Mesh->SetCanEverAffectNavigation(false);
	Mesh->SetCastShadow(false);
	Mesh->SetCullDistances(RaceMarkFacts::FadeFrom, RaceMarkFacts::FadeTo);
	Mesh->RegisterComponent();
	Look = Mesh;
	Tick();
}

void FRaceMarks::Tick()
{
	UInstancedStaticMeshComponent* Mesh = Look.Get();
	if (!Mesh) return;
	const bool bShown = FRaceFeel::Strength > 0.f && Many > 0.f;
	if (bShown && Laid != Many) Fill();
	if (Mesh->IsVisible() != bShown) Mesh->SetVisibility(bShown);
}

void FRaceMarks::Fill()
{
	using namespace RaceMarkFacts;
	UInstancedStaticMeshComponent* Mesh = Look.Get();
	const ARaceTrack* Track = Road.Get();
	const UWorld* World = Mesh ? Mesh->GetWorld() : nullptr;
	if (!World || !Track) return;
	Laid = Many;
	Mesh->ClearInstances();

	FCollisionQueryParams Query(SCENE_QUERY_STAT(RaceMarks), true);
	Query.bReturnPhysicalMaterial = true;
	for (TActorIterator<APawn> It(World); It; ++It) Query.AddIgnoredActor(*It);
	const TArray<FRaceBelt> Belts = ARaceBelts::Read(Track->TrackName);

	TArray<FTransform> Places;
	TArray<float> Colors;
	// A flat piece from one place on the road to another, Wide across. Both ends lie on the ground, so it follows hills and banks.
	const auto Piece = [&](float S, float U, float ToS, float ToU, float Wide, const FLinearColor& Color)
	{
		const float Mid = (S + ToS) * 0.5f, Side = (U + ToU) * 0.5f;
		if (Track->GapAt(S, 6.f) >= 0 || Track->GapAt(ToS, 6.f) >= 0 || Track->ToLip(S) < 45.f) return; // ramps have arrows of their own
		for (const FRaceBelt& B : Belts) if (Mid > B.From - 2.f && Mid < B.Until + 2.f && FMath::Abs(Side - B.Side) < B.Half + 1.f) return;
		FVector A, B, C;
		FVector Dir;
		const FVector Want = Track->At(Mid, Side, -1, &Dir), Right = (FVector::UpVector ^ Dir).GetSafeNormal();
		if (!Ground(*World, Query, Track->At(S, U), A) || !Ground(*World, Query, Track->At(ToS, ToU), B) || !Ground(*World, Query, Want + Right * 40.f, C)) return;
		const FVector Along = B - A, Across = (C - (A + B) * 0.5f);
		FVector Up = (Along ^ Across).GetSafeNormal();
		if (Up.Z < 0.f) Up = -Up;
		if (Up.Z < 0.5f || Along.Size() < 5.f) return;
		Places.Add(FTransform(FRotationMatrix::MakeFromXZ(Along, Up).ToQuat(), (A + B) * 0.5f + Up * Lift, FVector(Along.Size() * 0.01f, Wide, 1.f)));
		Colors.Append({ Color.R, Color.G, Color.B, 0.f, 1.f });
	};

	FRandomStream Dice(11);
	// Tires leave dark earth on sand. On ice, tiles, carpet and asphalt that would look like little bricks, so there it's the dark blue of a shadow.
	const FName Name = Track->TrackName;
	const FLinearColor Tread = Name == "BlackRun" ? FLinearColor(0.055f, 0.07f, 0.30f) : Name == "AbandonShip" ? FLinearColor(0.035f, 0.03f, 0.07f) : FLinearColor(0.27f, 0.095f, 0.025f);
	// Old yellow paint looks like brown dashes on ice, so there it's white and pale blue.
	const bool bIce = Name == "BlackRun";
	const FLinearColor Paint = bIce ? FLinearColor(0.80f, 0.88f, 1.f) : FLinearColor(0.80f, 0.60f, 0.34f), Worn = bIce ? FLinearColor(0.42f, 0.55f, 0.98f) : FLinearColor(0.70f, 0.42f, 0.17f);
	// The airport's road brings a middle line and tire tracks of its own.
	const bool bOwnLines = Name == "FinalBoardingCall";
	// One lap is enough: all laps lie on the same road.
	const float Until = Track->Lap > 0.f ? Track->LapFrom + Track->Lap : Track->Length;

	// A dashed line in the middle, a bit crooked and with pieces missing, as if painted by hand long ago.
	const float Every = 7.f / FMath::Clamp(Many, 0.2f, 2.f);
	for (float S = 12.f; S < Until - 8.f && !bOwnLines; S += Every)
	{
		const float U = Dice.FRandRange(-0.06f, 0.06f), Lost = Dice.FRand();
		if (Lost < 0.12f) continue;
		Piece(S, U, S + 1.5f, U, 0.3f, Paint);
		if (Lost > 0.3f) Piece(S + 1.55f, U, S + 2.9f, U + Dice.FRandRange(-0.05f, 0.05f), 0.28f, Lost > 0.6f ? Paint : Worn);
	}

	// Tire tracks: two rows of short dark bars that wander over the road, for a while each.
	for (float S = 20.f; S < Until - 40.f && !bOwnLines;)
	{
		const float Long = Dice.FRandRange(25.f, 60.f), Share = Dice.FRandRange(0.2f, 0.6f) * (Dice.FRand() < 0.5f ? -1.f : 1.f), Drift = Dice.FRandRange(-0.25f, 0.25f);
		for (float D = 0.f; D < Long && S + D < Until - 8.f; D += 1.1f)
		{
			const float Middle = Track->HalfAt(S + D) * (Share + Drift * D / Long);
			for (const float Wheel : { -0.75f, 0.75f }) Piece(S + D, Middle + Wheel - 0.22f, S + D + 0.12f, Middle + Wheel + 0.22f, 0.16f, Tread);
		}
		S += Long * FMath::Lerp(1.6f, 0.5f, FMath::Clamp(Many * 0.5f, 0.f, 1.f)) + Dice.FRandRange(0.f, 20.f);
	}

	// Bars across the road in groups of four. Real roads use them to make drivers feel their speed.
	for (float S = 60.f; S < Until - 20.f; S += 48.f / FMath::Clamp(Many, 0.2f, 2.f))
		for (int32 Bar = 0; Bar < 4; ++Bar)
		{
			const float At = S + Bar * 3.2f, Edge = Track->HalfAt(At) * 0.8f;
			for (int32 i = 0; i < 6; ++i)
			{
				const float From = FMath::Lerp(-Edge, Edge, i / 6.f), To = FMath::Lerp(-Edge, Edge, (i + 0.94f) / 6.f);
				if (Dice.FRand() > 0.1f) Piece(At, From, At, To, 0.38f, Dice.FRand() < 0.65f ? Worn : Paint);
			}
		}

	Mesh->AddInstances(Places, false, true);
	for (int32 i = 0; i < Places.Num(); ++i) Mesh->SetCustomData(i, MakeArrayView(Colors).Slice(i * 5, 5), false);
	Mesh->MarkRenderStateDirty();
	Now = Places.Num();
	UE_LOG(LogTemp, Display, TEXT("RaceMarks: %d on the road"), Now);
}
