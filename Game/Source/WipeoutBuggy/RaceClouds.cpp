// Clouds over the races that have none of their own. See RaceClouds.h.
#include "RaceClouds.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "RaceTrack.h"

namespace RaceCloudFacts
{
	/** In cm: how far beyond the track they still are, how near they come to it, and how far apart they stay. */
	constexpr double Beyond = 150000., Near = 50000., Apart = 45000.;
	static TWeakObjectPtr<AActor> Holder;
	static TWeakObjectPtr<UWorld> In;
	static int32 Shown = 0;

	static bool HasOwn(UWorld& World)
	{
		for (TActorIterator<AActor> It(&World); It; ++It)
			for (const UActorComponent* C : It->GetComponents())
				if (const UStaticMeshComponent* Part = Cast<UStaticMeshComponent>(C); Part && Part->GetStaticMesh())
				{
					const FString Name = Part->GetStaticMesh()->GetName();
					if (Name.StartsWith(TEXT("Cloud")) || Name.StartsWith(TEXT("Cumulus")) || Name.StartsWith(TEXT("Evening_cloud"))) return true;
				}
		return false;
	}
}

void FRaceClouds::Show(UWorld* World, bool bRace)
{
	using namespace RaceCloudFacts;
	const int32 Want = bRace && World ? Most : 0;
	if (In.Get() == World && Shown == Want) return;
	if (AActor* Old = Holder.Get()) Old->Destroy();
	Holder = nullptr; In = World; Shown = Want;
	if (!Want) return;
	const TActorIterator<ARaceTrack> Track(World);
	if (!Track || Track->Points.Num() < 2 || HasOwn(*World)) return;

	UStaticMesh* Models[3] = {};
	for (int32 i = 0; i < 3; ++i)
	{
		Models[i] = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Art/Race/Tracks/AbandonShipLong/Cloud_%d.Cloud_%d"), i + 1, i + 1));
		if (!Models[i]) { UE_LOG(LogTemp, Warning, TEXT("RaceClouds: a model is missing")); return; }
	}
	FActorSpawnParameters How;
	How.ObjectFlags |= RF_Transient;
	AActor* Home = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, How);
	if (!Home) return;
	Holder = Home;
	USceneComponent* Root = NewObject<USceneComponent>(Home);
	Home->SetRootComponent(Root);
	Root->RegisterComponent();
	UInstancedStaticMeshComponent* Groups[3] = {};
	for (int32 i = 0; i < 3; ++i)
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(Home);
		C->SetStaticMesh(Models[i]);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetupAttachment(Root);
		C->RegisterComponent();
		Home->AddInstanceComponent(C);
		Groups[i] = C;
	}
	FBox All(Track->Points);
	const double Ground = All.GetCenter().Z;
	All = All.ExpandBy(Beyond);
	FRandomStream Dice(41); // the same sky in every race
	TArray<FVector2D> Taken;
	for (int32 Try = 0; Try < Want * 20 && Taken.Num() < Want; ++Try)
	{
		const FVector2D At(Dice.FRandRange(All.Min.X, All.Max.X), Dice.FRandRange(All.Min.Y, All.Max.Y));
		if (Taken.ContainsByPredicate([&](const FVector2D& T) { return FVector2D::DistSquared(T, At) < Apart * Apart; })) continue;
		bool bNear = false;
		for (int32 i = 0; i < Track->Points.Num() && !bNear; i += 5) bNear = FVector2D::DistSquared(FVector2D(Track->Points[i]), At) < Near * Near;
		if (bNear) continue;
		const int32 Kind = Taken.Num() % 3;
		const float Size = Dice.FRandRange(34000.f, 62000.f) / FMath::Max(float(Models[Kind]->GetBounds().SphereRadius) * 2.f, 1.f);
		Groups[Kind]->AddInstance(FTransform(FRotator(0., Dice.FRandRange(0.f, 360.f), 0.), FVector(At, Ground + Dice.FRandRange(26000.f, 52000.f)), FVector(Size)), true);
		Taken.Add(At);
	}
	UE_LOG(LogTemp, Display, TEXT("RaceClouds: %d clouds"), Taken.Num());
}
