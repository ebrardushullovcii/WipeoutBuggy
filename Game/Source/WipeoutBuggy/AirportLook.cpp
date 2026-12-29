// The airport's look on a page of its own in the F1 menu: every layer that lies on the plain map, on and off, to see and to measure what it costs, and how pink the sky is.
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace AirportLook
{
	/** What art/map-airport/look puts on the map, by the start of the mesh names. Nothing here stops the car. */
	struct FLayer { const TCHAR* Name; FName Key; TArray<FString> Starts; bool bShown = true; };
	// Aircraft_stands is controlled by the Special squares page. Reapplying this page
	// when a level opens must not bring back the old numbered building places.
	static FLayer Layers[] = {
		{ TEXT("Trees on the hills"), "AirportTrees", { TEXT("Blossom"), TEXT("Poplar") } },
		{ TEXT("Flowers, bushes and grass"), "AirportFlowers", { TEXT("Azalea"), TEXT("Tulip"), TEXT("Meadow") } },
		{ TEXT("Paint on the ground, planes and suitcases"), "AirportPaint", { TEXT("Runway_paint"), TEXT("Taxiway_paint"), TEXT("Button_rings"), TEXT("Boarding_stairs"), TEXT("Odd_spots"), TEXT("Belt_"), TEXT("Terminal_"), TEXT("Giant_suitcase"), TEXT("Parked_plane") } },
		{ TEXT("Signs, bags and other small things"), "AirportSmall", { TEXT("Way_sign"), TEXT("Poster"), TEXT("Windsock"), TEXT("Baggage_train"), TEXT("Seat_row"), TEXT("Water_kiosk"), TEXT("Lamp"), TEXT("Runway_lamp"), TEXT("Trolley"), TEXT("Bags_"), TEXT("Cone") } },
		{ TEXT("Everything beyond the fence"), "AirportFar", { TEXT("Main_hall"), TEXT("Hangar"), TEXT("Radar"), TEXT("Fuel_tanks"), TEXT("Whole_plane"), TEXT("Fence_round"), TEXT("Cumulus") } },
	};
	static double Pink = 100;
	static TWeakObjectPtr<UWorld> Done;

	/** The sky of a clear day, for 0%. */
	const TPair<FName, FLinearColor> Clear[] = { { "Horizon", FLinearColor(.48f, .70f, .95f) }, { "Middle", FLinearColor(.22f, .47f, .90f) }, { "Top", FLinearColor(.04f, .19f, .68f) } };

	static bool IsHere(UWorld* W) { return W && ADriveMap::NameOf(W) == FName(TEXT("Airport")); }

	static void Apply(UWorld* W)
	{
		if (!W) return;
		for (TActorIterator<AArtInstances> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All)
			{
				if (!C->GetStaticMesh()) continue;
				const FString Name = C->GetStaticMesh()->GetName();
				for (const FLayer& L : Layers) if (L.Starts.ContainsByPredicate([&Name](const FString& S) { return Name.StartsWith(S); })) C->SetVisibility(L.bShown);
			}
		}
		for (TActorIterator<AActor> It(W); It; ++It)
		{
			UStaticMeshComponent* C = It->FindComponentByClass<UStaticMeshComponent>();
			if (!C || !C->GetStaticMesh() || C->GetStaticMesh()->GetName() != TEXT("SM_SkySphere")) continue;
			UMaterialInterface* Now = C->GetMaterial(0);
			UMaterialInstanceDynamic* Mine = Cast<UMaterialInstanceDynamic>(Now);
			if (!Mine && Pink == 100) return; // the map's own sky
			if (!Mine) Mine = C->CreateDynamicMaterialInstance(0, Now);
			if (!Mine || !Mine->Parent) return;
			for (const TPair<FName, FLinearColor>& K : Clear)
			{
				FLinearColor Own;
				if (Mine->Parent->GetVectorParameterValue(FMaterialParameterInfo(K.Key), Own)) Mine->SetVectorParameterValue(K.Key, (K.Value + (Own - K.Value) * float(Pink / 100)).GetClamped());
			}
			return;
		}
	}

	static FTunePageMaker Page(TEXT("Airport look"), 7, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		for (FLayer& L : Layers) P.Switch(L.Name, L.Key, [&L] { return L.bShown; }, [&L, Me](bool b) { L.bShown = b; Apply(Me->World()); }).Starts(1);
		P.Number(TEXT("Pink in the sky"), TEXT("%"), "AirportPink", 10, 0, 150, 0, [] { return Pink; }, [Me](double V) { Pink = V; Apply(Me->World()); }).Starts(100);
		// A level that has just opened gets the saved choices, too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W) { Done = W; if (IsHere(W)) Apply(W); } });
	}, IsHere);
}
