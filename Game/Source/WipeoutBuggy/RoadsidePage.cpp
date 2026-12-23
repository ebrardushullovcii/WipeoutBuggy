// A page of the F1 menu for races with rocks and grass beside the road: each on and off, to feel and to measure the difference.
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "RaceGameMode.h"
#include "TunePanel.h"

namespace RoadsidePage
{
	/** The invisible simple shapes of big rocks. build_race.py gives them this tag. */
	static void EachStop(const UWorld* W, TFunctionRef<void(AActor&)> Do)
	{
		if (W) for (TActorIterator<AActor> It(W); It; ++It) if (It->ActorHasTag("RockStop")) Do(**It);
	}
	/** The race's pieces whose names start like this. */
	static void EachPiece(const UWorld* W, const TCHAR* Start, TFunctionRef<void(UStaticMeshComponent&)> Do)
	{
		if (!W) return;
		for (TActorIterator<AArtInstances> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All) if (C->GetStaticMesh() && C->GetStaticMesh()->GetName().StartsWith(Start)) Do(*C);
		}
	}

	static FTunePageMaker Page(TEXT("Beside the road"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Big rocks beside the road stop you"), NAME_None,
			[Me] { bool b = true; EachStop(Me->World(), [&b](AActor& A) { b = A.GetActorEnableCollision(); }); return b; },
			[Me](bool b) { EachStop(Me->World(), [b](AActor& A) { A.SetActorEnableCollision(b); }); });
		const auto Show = [&P, Me](const TCHAR* Name, const TCHAR* Start)
		{
			P.Switch(Name, NAME_None,
				[Me, Start] { bool b = true; EachPiece(Me->World(), Start, [&b](UStaticMeshComponent& C) { b = C.IsVisible(); }); return b; },
				[Me, Start](bool b) { EachPiece(Me->World(), Start, [b](UStaticMeshComponent& C) { C.SetVisibility(b); }); });
		};
		Show(TEXT("Rocks on the slopes: show"), TEXT("Slope_rocks"));
		Show(TEXT("Grass and leaves on the hills: show"), TEXT("Hill_grass"));
		Show(TEXT("Layers on the cliffs: show"), TEXT("Cliff_layers"));
	}, [](UWorld* W)
	{
		bool bAny = false; // the coast's race has none of this
		if (W && W->GetAuthGameMode<ARaceGameMode>()) EachStop(W, [&bAny](AActor&) { bAny = true; });
		return bAny;
	});
}
