#include "ShutIn.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "TankGuards.h"
#include "TuneMenu.h"
#include "TunePanel.h"

namespace ShutIn
{
	/** A town house's walls stand this far from its middle, and its roof stands out farther. The houses stand square to the map. */
	constexpr double Wall = 575.;
	/** A car this far below the top of the roof is under it and not on it. */
	constexpr double UnderRoof = 100.;

	/** The town's houses, looked up once per level. This is asked twice a second, and going through the names of every model each time would show as a slow picture. */
	static const TArray<FBox>& Houses(const UWorld* World)
	{
		static TWeakObjectPtr<const UWorld> Of;
		static TArray<FBox> All;
		if (Of.Get() != World)
		{
			Of = World;
			All.Reset();
			for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
				if (const UStaticMeshComponent* C = It->GetStaticMeshComponent(); C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().StartsWith(TEXT("Town_house_"))) All.Add(C->Bounds.GetBox());
		}
		return All;
	}

	static bool InATownHouse(const UWorld* World, const FVector& Where)
	{
		for (const FBox& Box : Houses(World))
		{
			const FVector Middle = Box.GetCenter();
			if (FMath::Abs(Where.X - Middle.X) < Wall && FMath::Abs(Where.Y - Middle.Y) < Wall && Where.Z > Box.Min.Z && Where.Z < Box.Max.Z - UnderRoof) return true;
		}
		return false;
	}

	bool At(const UWorld* World, const FVector& Where)
	{
		return bOn && World && (ATankGuards::Behind(World, Where) || InATownHouse(World, Where));
	}
}

namespace ShutInLines
{
	// On the page about driving, after the lines about being put back.
	static FTunePageMaker Page(TEXT("Driving"), 18, [](FTunePage& P, UTunePanel&)
	{
		P.Switch(TEXT("Never put a car back to where it can't drive out: behind the tank's walls or inside a town house"), "PutBackNotShutIn", [] { return ShutIn::bOn; }, [](bool b) { ShutIn::bOn = b; }).Starts(1).EveryCar();
	});
}
