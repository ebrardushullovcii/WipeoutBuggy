#include "TripGround.h"

#if !defined(WB_HARNESS)
#include "Async/Async.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "UObject/StrongObjectPtr.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "ProceduralMeshComponent.h"

namespace TripGround
{
	constexpr int32 Steps = 32, Row = Steps + 1, Radius = 4;
	constexpr double Step = 300., Width = Step * Steps;
	FIntPoint Key(double X, double Y) { return { int32(FMath::FloorToDouble(X / Width)), int32(FMath::FloorToDouble(Y / Width)) }; }
	FVector Origin(FIntPoint K) { return FVector(K.X * Width, K.Y * Width, 0.); }
	int32 Distance(FIntPoint A, FIntPoint B) { return FMath::Max(FMath::Abs(A.X - B.X), FMath::Abs(A.Y - B.Y)); }

	struct FTile
	{
		TArray<FVector> Points, Normals;
		TArray<FColor> Paint;
		TArray<FTransform> Plants;
		int32 Zone = 0;
		FTile(const FEndlessLand& Land, FIntPoint K)
		{
			const FVector Base = Origin(K);
			// A one-sample apron gives neighbouring meshes exactly the same normals along the join.
			float Z[Row + 2][Row + 2];
			for (int32 Y = -1; Y <= Row; ++Y) for (int32 X = -1; X <= Row; ++X)
				Z[Y + 1][X + 1] = Land.Height(FVector2D(Base.X + X * Step, Base.Y + Y * Step));
			Points.Reserve(Row * Row); Normals.Reserve(Row * Row); Paint.Reserve(Row * Row);
			for (int32 Y = 0; Y < Row; ++Y) for (int32 X = 0; X < Row; ++X)
			{
				const FVector P(X * Step, Y * Step, Z[Y + 1][X + 1]);
				const FVector Up = FVector(Z[Y + 1][X] - Z[Y + 1][X + 2], Z[Y][X + 1] - Z[Y + 2][X + 1], Step * 2.).GetSafeNormal();
				Points.Add(P); Normals.Add(Up); Paint.Add(Land.Paint(FVector2D(Base + P), P.Z, Up).ToFColorSRGB());
			}
			Zone = Land.MixAt(FVector2D(Base.X + Width * .5, Base.Y + Width * .5)).Main;
			FRandomStream Roll(int32(GetTypeHash(K) ^ uint32(Land.GetSeed())));
			const int32 Count = Land.AllZones()[Zone].Name == "Corn" ? 30 : 5;
			for (int32 i = 0; i < Count; ++i)
			{
				const int32 Y = Roll.RandRange(1, Steps - 1), X = Roll.RandRange(1, Steps - 1);
				const FVector P = Points[Y * Row + X];
				if ((Base + P).SizeSquared2D() < 2500. * 2500.) continue;
				const float Scale = Roll.FRandRange(.65f, 1.15f);
				Plants.Emplace(FRotator(0, Roll.FRand() * 360., 0), P, FVector(Scale));
			}
		}
	};

	struct FPiece
	{
		UProceduralMeshComponent* Mesh = nullptr;
		UInstancedStaticMeshComponent* Plants = nullptr;
		TArray<FVector> Points;
	};

	class FStream final : public FTripGround
	{
		AActor& Owner;
		TSharedPtr<const FEndlessLand> Land;
		TArray<int32> Triangles;
		TMap<FIntPoint, FPiece> Live;
		TArray<FPiece> Pool;
		TMap<FIntPoint, TFuture<FTile>> Jobs;
		TArray<FIntPoint> Wanted;
		FIntPoint Center = FIntPoint(MAX_int32, MAX_int32);
		TStrongObjectPtr<UMaterialInterface> Paint;
		TArray<TStrongObjectPtr<UStaticMesh>> Plants;
		TArray<TStrongObjectPtr<UPhysicalMaterial>> Surfaces;
		TWeakObjectPtr<AActor> Sky;
		int32 Made = 0;

		void Place(FIntPoint K, FTile&& T, bool bAsync)
		{
			FPiece P;
			if (!Pool.IsEmpty()) P = Pool.Pop(EAllowShrinking::No);
			else
			{
				P.Mesh = NewObject<UProceduralMeshComponent>(&Owner);
				P.Mesh->SetMobility(EComponentMobility::Movable);
				P.Mesh->SetCollisionProfileName(TEXT("BlockAll"));
				P.Mesh->SetCollisionObjectType(ECC_WorldStatic);
				P.Mesh->bUseComplexAsSimpleCollision = true;
				P.Mesh->SetCastShadow(false);
				P.Mesh->SetMaterial(0, Paint.Get());
				P.Mesh->RegisterComponent();
				P.Plants = NewObject<UInstancedStaticMeshComponent>(&Owner);
				P.Plants->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				P.Plants->SetGenerateOverlapEvents(false);
				P.Plants->SetCullDistances(12000, 21000);
				P.Plants->RegisterComponent();
			}
			P.Mesh->SetWorldLocation(Origin(K));
			P.Mesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
			P.Mesh->bUseAsyncCooking = bAsync;
			P.Mesh->SetPhysMaterialOverride(Surfaces[T.Zone].Get());
			P.Mesh->CreateMeshSection(0, T.Points, Triangles, T.Normals, {}, T.Paint, {}, true);
			P.Mesh->SetVisibility(true);
			P.Points = MoveTemp(T.Points);
			P.Plants->SetWorldLocation(Origin(K));
			UStaticMesh* Model = Plants[T.Zone].Get();
			P.Plants->SetStaticMesh(Model);
			if (Model)
			{
				const FBox Box = Model->GetBoundingBox();
				const float Scale = Land->AllZones()[T.Zone].Size * 100.f / FMath::Max(1., Box.GetSize().GetMax());
				for (FTransform& X : T.Plants)
				{
					X.SetScale3D(X.GetScale3D() * Scale);
					X.AddToTranslation(-X.TransformVector(FVector(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z + 2.)));
				}
				P.Plants->AddInstances(T.Plants, false, false, false);
			}
			Live.Add(K, MoveTemp(P));
			++Made;
		}
	public:
		FStream(AActor& Actor, TSharedPtr<const FEndlessLand> Source) : Owner(Actor), Land(Source),
			Paint(LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_Painted.M_Painted")))
		{
			for (TActorIterator<AStaticMeshActor> It(Owner.GetWorld()); It; ++It) if (It->ActorHasTag("TripSky")) Sky = *It;
			for (const FLandZone& Z : Land->AllZones())
			{
				Plants.Emplace(LoadObject<UStaticMesh>(nullptr, *(TEXT("/Game/Art/") + Z.Scenery + TEXT(".") + FPaths::GetCleanFilename(Z.Scenery))));
				Surfaces.Emplace(NewObject<UPhysicalMaterial>(&Owner));
				Surfaces.Last()->SurfaceType = EPhysicalSurface(FMath::Clamp(Z.Surface, 1, 5));
			}
			for (int32 Y = 0; Y < Steps; ++Y) for (int32 X = 0; X < Steps; ++X)
			{
				const int32 A = Y * Row + X;
				Triangles.Append({ A, A + Row, A + 1, A + 1, A + Row, A + Row + 1 });
			}
			for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
				Place({X,Y}, FTile(*Land, {X,Y}), false);
		}

		void Follow(const FVector& Car) override
		{
			if (Sky.IsValid()) Sky->SetActorLocation(Car);
			const FIntPoint Here = Key(Car.X, Car.Y);
			if (Here != Center)
			{
				Center = Here;
				for (auto It = Live.CreateIterator(); It; ++It) if (Distance(It.Key(), Here) > Radius)
				{
					FPiece& P = It.Value();
					P.Mesh->SetVisibility(false);
					P.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					P.Plants->ClearInstances();
					Pool.Add(MoveTemp(P));
					It.RemoveCurrent();
				}
				Wanted.Reset();
				for (int32 Y = -Radius; Y <= Radius; ++Y) for (int32 X = -Radius; X <= Radius; ++X)
				{
					const FIntPoint K = Here + FIntPoint(X, Y);
					if (!Live.Contains(K) && !Jobs.Contains(K)) Wanted.Add(K);
				}
				Wanted.Sort([Here](FIntPoint A, FIntPoint B) { return Distance(A, Here) > Distance(B, Here); });
			}
			for (auto It = Jobs.CreateIterator(); It; ++It) if (It.Value().IsReady())
			{
				if (Distance(It.Key(), Here) <= Radius) Place(It.Key(), It.Value().Get(), true);
				It.RemoveCurrent();
				break; // at most one render upload and collision cook per picture
			}
			while (Jobs.Num() < 2 && !Wanted.IsEmpty())
			{
				const FIntPoint K = Wanted.Pop(EAllowShrinking::No);
				Jobs.Add(K, Async(EAsyncExecution::ThreadPool, [Source = Land, K] { return FTile(*Source, K); }));
			}
		}

		void PrepareLanding(const FVector& Car) override
		{
			// Only F1 teleports can cross the whole ring at once.
			Follow(Car);
			for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
			{
				const FIntPoint K = Center + FIntPoint(X, Y);
				if (Live.Contains(K)) continue;
				Wanted.Remove(K);
				Jobs.Remove(K);
				Place(K, FTile(*Land, K), false);
			}
		}

		float Floor(const FVector2f& At) const override
		{
			const FIntPoint K = Key(At.X, At.Y);
			const FPiece* P = Live.Find(K);
			if (!P) return Land->Height(At);
			const double X = (At.X - K.X * Width) / Step, Y = (At.Y - K.Y * Width) / Step;
			const int32 I = int32(X), J = int32(Y), A = J * Row + I;
			const double U = X - I, V = Y - J;
			const auto& H = P->Points;
			if (U + V <= 1.) return H[A].Z * (1. - U - V) + H[A + 1].Z * U + H[A + Row].Z * V;
			return H[A + Row + 1].Z * (U + V - 1.) + H[A + 1].Z * (1. - V) + H[A + Row].Z * (1. - U);
		}
		int32 Built() const override { return Made; }
	};
}

TSharedPtr<FTripGround> FTripGround::Make(AActor& Owner, TSharedPtr<const FEndlessLand> Land)
{
	return MakeShared<TripGround::FStream>(Owner, Land);
}
#else
namespace
{
	class FFormulaFloor final : public FTripGround
	{
		TSharedPtr<const FEndlessLand> Source;
	public:
		explicit FFormulaFloor(TSharedPtr<const FEndlessLand> Land) : Source(Land) {}
		void Follow(const FVector&) override {}
		void PrepareLanding(const FVector&) override {}
		float Floor(const FVector2f& At) const override { return Source->Height(At); }
		int32 Built() const override { return 0; }
	};
}

TSharedPtr<FTripGround> FTripGround::Make(AActor&, TSharedPtr<const FEndlessLand> Land)
{
	return MakeShared<FFormulaFloor>(Land);
}
#endif
