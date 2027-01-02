// Clouds over the races that have none of their own. See RaceClouds.h.
#include "RaceClouds.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhoneHeat.h"
#include "RaceTrack.h"

namespace RaceCloudFacts
{
	/** In cm: how far beyond the track they still are, how near they come to it, and how far apart they stay. */
	constexpr double Beyond = 320000., Near = 60000., Apart = 30000.;
	/** They never stand higher over the road ahead than this, as height by distance. Above it are the signs of the race. */
	constexpr double Highest = 0.2;
	static TWeakObjectPtr<AActor> Holder;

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

void FRaceClouds::Show(UWorld* World)
{
	using namespace RaceCloudFacts;
	static const bool bAsked = []
	{
		if (FPhoneHeat::On()) Most = 0;
		FParse::Value(FCommandLine::Get(), TEXT("RaceClouds="), Most);
		return true;
	}();
	(void)bAsked;
	if (AActor* Old = Holder.Get()) Old->Destroy();
	Holder = nullptr;
	if (Most <= 0 || !World || !FApp::CanEverRender()) return;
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
	struct FCloud { FVector2D At; double Wide; };
	TArray<FCloud> Taken;
	for (int32 Try = 0; Try < Most * 40 && Taken.Num() < Most; ++Try)
	{
		const FVector2D At(Dice.FRandRange(All.Min.X, All.Max.X), Dice.FRandRange(All.Min.Y, All.Max.Y));
		// Many small ones and a few big ones, wide or round, low or high
		const double Big = FMath::Square(Dice.FRand()), Wide = FMath::Lerp(40000., 150000., Big), Flat = Dice.FRandRange(1.f, 1.7f);
		const double Over = Ground + Dice.FRandRange(16000.f, 52000.f) + Wide * .1;
		const int32 Kind = Dice.RandRange(0, 2);
		const float Turn = Dice.FRandRange(0.f, 360.f);
		if (Taken.ContainsByPredicate([&](const FCloud& T) { return FVector2D::Distance(T.At, At) < Apart + (T.Wide + Wide) * .5; })) continue;
		const FBoxSphereBounds Box = Models[Kind]->GetBounds();
		const double Size = Wide / FMath::Max(Box.BoxExtent.GetMax() * 2., 1.), Top = Over + Box.BoxExtent.Z * Size * Flat;
		bool bBad = false;
		for (int32 i = 0; i < Track->Points.Num() && !bBad; i += 10)
		{
			const double Far = FVector2D::Distance(FVector2D(Track->Points[i]), At);
			bBad = Far < Near + Wide * .5 || Top - Track->Points[i].Z > Far * Highest;
		}
		if (bBad) continue;
		Groups[Kind]->AddInstance(FTransform(FRotator(0., Turn, 0.), FVector(At, Over), FVector(Size, Size, Size * Flat)), true);
		Taken.Add({ At, Wide });
	}
	UE_LOG(LogTemp, Display, TEXT("RaceClouds: %d clouds"), Taken.Num());
}
