#include "TripHorizon.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	/** The sea begins under the last tiles of the land and ends in the haze. In cm. */
	constexpr double SeaRings[] = { 33000., 42000., 56000., 80000., 120000., 190000., 320000., 600000. };
	constexpr int32 SeaWedges = 48;

	void Quiet(UPrimitiveComponent* C)
	{
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->SetVisibility(false);
		C->RegisterComponent();
	}
}

FTripHorizon::FTripHorizon(AActor& InOwner, TSharedPtr<const FEndlessLand> InLand) : Owner(InOwner), Land(InLand)
{
	const TArray<FLandZone>& Zones = Land->AllZones();
	Up.SetNumZeroed(Zones.Num());
	int32 Line = 0;
	TripTables::Read(TEXT("trip_horizon.csv"), [&](const FDataRow& R)
	{
		++Line;
		const int32 Zone = Zones.IndexOfByPredicate([&](const FLandZone& Z) { return Z.Name == R.Name("Land"); });
		if (Zone == INDEX_NONE) return;
		FPiece P;
		P.Zone = Zone; P.Z = (Zones[Zone].Base + R.Num("Z")) * 100.f;
		if (R.Num("Sea") > 0.f)
		{
			UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/MI_TripWater.MI_TripWater"));
			if (!Paint) return;
			if (!Water.Get()) Water = UMaterialInstanceDynamic::Create(Paint, &Owner);
			TArray<FVector> Points, Normals;
			TArray<int32> Triangles;
			TArray<FColor> Colors;
			FColor Deep = Zones[Zone].Water.ToFColorSRGB();
			Deep.A = 250;
			const int32 Rings = int32(UE_ARRAY_COUNT(SeaRings));
			for (int32 i = 0; i < Rings; ++i) for (int32 n = 0; n < SeaWedges; ++n)
			{
				const double Turn = n * 2. * UE_PI / SeaWedges;
				Points.Add(FVector(FMath::Cos(Turn) * SeaRings[i], FMath::Sin(Turn) * SeaRings[i], 0.));
				Normals.Add(FVector::UpVector);
				Colors.Add(Deep);
			}
			for (int32 i = 0; i + 1 < Rings; ++i) for (int32 n = 0; n < SeaWedges; ++n)
			{
				const int32 A = i * SeaWedges + n, B = i * SeaWedges + (n + 1) % SeaWedges;
				Triangles.Append({ A, B, A + SeaWedges, B, B + SeaWedges, A + SeaWedges });
			}
			UProceduralMeshComponent* C = NewObject<UProceduralMeshComponent>(&Owner);
			Quiet(C);
			C->CreateMeshSection(0, Points, Triangles, Normals, {}, Colors, {}, false);
			C->SetMaterial(0, Water.Get());
			P.bSea = true; P.Shape = C;
			Pieces.Add(P);
			return;
		}
		TArray<FString> Models;
		R.Text("Models").ParseIntoArray(Models, TEXT("+"));
		const int32 Many = int32(R.Num("Many"));
		const double Far = R.Num("Far") * 100.;
		for (int32 m = 0; m < Models.Num(); ++m)
		{
			UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *(TEXT("/Game/Art/") + Models[m] + TEXT(".") + FPaths::GetCleanFilename(Models[m])));
			if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Road Trip has no model %s for its horizon"), *Models[m]); continue; }
			UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(&Owner);
			C->SetStaticMesh(Mesh);
			Quiet(C);
			const double Size = R.Num("Scale");
			if (Many == 0) C->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(Size)));
			for (int32 n = m; n < Many; n += Models.Num())
			{
				// All round and never in step. With no distance of its own a piece keeps the place it has on its map.
				const double Turn = (n + (Far > 0. ? .7 * Land->Chance(Line, n, 84) : 0.)) * 2. * UE_PI / Many, Away = Far * (1. + .45 * Land->Chance(Line, n, 85)), K = Size * (Far > 0. ? .7 + .7 * Land->Chance(Line, n, 86) : 1.);
				C->AddInstance(FTransform(FRotator(0., Far > 0. ? 360. * Land->Chance(Line, n, 87) : FMath::RadiansToDegrees(Turn), 0.), FVector(FMath::Cos(Turn) * Away, FMath::Sin(Turn) * Away, 0.), FVector(K)));
			}
			P.Shape = C;
			Pieces.Add(P);
		}
	});
}

void FTripHorizon::Follow(const FVector& Car, float Dt, const FVector& SunDir, const FLinearColor& SunColor)
{
	const int32 Here = TripSettings::bHorizon ? Land->MixAt(FVector2D(Car)).Main : INDEX_NONE;
	for (int32 i = 0; i < Up.Num(); ++i) Up[i] = bFresh ? float(i == Here) : FMath::Clamp(Up[i] + (i == Here ? Dt : -Dt) / 2.5f, 0.f, 1.f);
	bFresh = false;
	if (Water.Get() && !SunWas.Equals(SunDir, .002))
	{
		SunWas = SunDir;
		Water->SetVectorParameterValue("Sun", FLinearColor(-SunDir));
		Water->SetVectorParameterValue("SunColor", SunColor);
	}
	for (const FPiece& P : Pieces) if (UPrimitiveComponent* C = P.Shape.Get())
	{
		const float T = Up[P.Zone], K = T * T * (3.f - 2.f * T);
		if (C->IsVisible() != T > 0.f) C->SetVisibility(T > 0.f);
		if (T <= 0.f) continue;
		// A sea comes up from below the ground, mountains grow.
		C->SetWorldTransform(FTransform(FQuat::Identity, FVector(Car.X, Car.Y, P.Z - (P.bSea ? 3000. : 1500.) * (1.f - K)), FVector(1., 1., P.bSea ? 1. : FMath::Max(K, .02f))));
	}
}
