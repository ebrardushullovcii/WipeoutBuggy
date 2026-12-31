// A page of the F1 menu for what you see on Abandon Ship: every group of things on and off, to look at it without them and to measure what they cost.
#include "CarDeck.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace AbandonShipLook
{
	/** Pieces whose names start with one of these belong together. The names come from art/race-ship/look/things.py and place.py. */
	struct FGroup { const TCHAR* Name; FName Key; TArray<const TCHAR*> Starts; bool bShown = true; };
	static TArray<FGroup>& Groups()
	{
		static TArray<FGroup> List = {
			{ TEXT("Arrows and words on the road: show"), "AbandonShipArrows", { TEXT("Line_arrows"), TEXT("Line_words") } },
			{ TEXT("Posts and flags beside the road: show"), "AbandonShipPosts", { TEXT("PASS_Post"), TEXT("Sail_0") } },
			{ TEXT("Paint on the walls: show"), "AbandonShipWalls", { TEXT("Walls_") } },
			{ TEXT("Furniture, from plates to parked cars: show"), "AbandonShipFurniture", { TEXT("Kitchen_fridge"), TEXT("Kitchen_king"), TEXT("Kitchen_menu"), TEXT("Kitchen_pans"), TEXT("Kitchen_plates"), TEXT("Kitchen_sink"), TEXT("Kitchen_stove"), TEXT("Buffet_"), TEXT("Ballroom_banner"), TEXT("Ballroom_champagne"), TEXT("Ballroom_piano"), TEXT("Ballroom_table"), TEXT("Cabin_"), TEXT("Portrait_"), TEXT("Parked_car"), TEXT("Leak_"), TEXT("Deck_sign"), TEXT("Quartet") } },
			{ TEXT("Beams of the roof: show"), "AbandonShipBeams", { TEXT("Kitchen_roof"), TEXT("Room_Service_roof"), TEXT("Ballroom_roof"), TEXT("Cabins_roof"), TEXT("Adjoining_Rooms_roof"), TEXT("Stairwell_roof"), TEXT("Car_deck_roof") } },
			{ TEXT("Ceilings, which throw the shadows: show"), "AbandonShipCeilings", { TEXT("Kitchen_ceiling"), TEXT("Room_Service_ceiling"), TEXT("Ballroom_ceiling"), TEXT("Cabins_ceiling"), TEXT("Adjoining_Rooms_ceiling"), TEXT("Stairwell_ceiling"), TEXT("Car_deck_ceiling") } },
			{ TEXT("Lamps: show"), "AbandonShipLamps", { TEXT("Kitchen_lamps"), TEXT("Room_Service_lamps"), TEXT("Ballroom_lamps"), TEXT("Cabins_lamps"), TEXT("Adjoining_Rooms_lamps"), TEXT("Stairwell_lamps"), TEXT("Car_deck_lamps") } },
			{ TEXT("Hull, funnel, flags and lifeboats: show"), "AbandonShipHull", { TEXT("Hull"), TEXT("Funnel"), TEXT("Long_flags"), TEXT("Lifeboat_on_cranes"), TEXT("Sun_deck") } },
			{ TEXT("The duck that made the hole: show"), "AbandonShipDuck", { TEXT("Giant_duck") } },
			{ TEXT("On the beach: show"), "AbandonShipBeach", { TEXT("Beach_") } },
			{ TEXT("Corn: show"), "AbandonShipCorn", { TEXT("Corn"), TEXT("Field_scarecrow") } },
			{ TEXT("Wrecks, duck boats, farms and clouds far away: show"), "AbandonShipFar", { TEXT("Wreck_"), TEXT("Duck_boat"), TEXT("Field_barn"), TEXT("Field_trees"), TEXT("Cloud_") } } };
		return List;
	}
	static bool IsHere(const UWorld* W) { return W && W->GetMapName().Contains(TEXT("AbandonShip")); }
	static void ShowDeck(const UWorld* W)
	{
		if (W) for (TActorIterator<ACarDeck> It(W); It; ++It) It->Show();
	}
	static void Apply(const UWorld* W, const FGroup& G)
	{
		if (G.Key == "AbandonShipFurniture")
		{
			ACarDeck::bFurniture = G.bShown;
			ShowDeck(W);
		}
		if (!W) return;
		for (TActorIterator<AArtInstances> It(W); It; ++It)
		{
			if (It->IsA<ACarDeck>()) continue; // the band and the passengers here belong to the car deck
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All)
			{
				const FString Name = C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
				// The gate to the corn field is no corn.
				if (!Name.StartsWith(TEXT("Corn_derby")) && G.Starts.ContainsByPredicate([&Name](const TCHAR* S) { return Name.StartsWith(S); })) C->SetVisibility(G.bShown);
			}
		}
	}

	/** How strong planks, tiles and seams are. The material works them out itself, see Game/Tools/shaders/ship_floor.hlsl. */
	static float Pattern = 1.f;
	static void Draw(UWorld* W)
	{
		if (!IsHere(W)) return;
		for (TActorIterator<AActor> It(W); It; ++It)
			It->ForEachComponent<UStaticMeshComponent>(false, [](UStaticMeshComponent* C)
			{
				for (int32 i = 0; C->GetStaticMesh() && i < C->GetNumMaterials(); ++i)
				{
					UMaterialInterface* Now = C->GetMaterial(i);
					if (!Now || !Now->GetBaseMaterial() || Now->GetBaseMaterial()->GetName() != TEXT("M_ShipFloor")) continue;
					UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(Now);
					if (!M) M = C->CreateAndSetMaterialInstanceDynamic(i);
					if (M) M->SetScalarParameterValue("Pattern", Pattern);
				}
			});
	}

	static FTunePageMaker Page(TEXT("Abandon Ship: what you see"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto HasDeck = [](UWorld* W) { return W && bool(TActorIterator<ACarDeck>(W)); };
		P.Switch(TEXT("Car deck: the passengers evacuate"), "AbandonShipEvacuation", [] { return ACarDeck::bEvacuation; },
			[Me](bool b) { ACarDeck::bEvacuation = b; ShowDeck(Me->World()); }).Starts(1).EveryCar().When(HasDeck);
		P.Switch(TEXT("Car deck: parked cars slide down their bays"), "AbandonShipSlide", [] { return ACarDeck::bSlide; },
			[Me](bool b) { ACarDeck::bSlide = b; ShowDeck(Me->World()); }).Starts(1).EveryCar().When(HasDeck);
		P.Number(TEXT("Car deck: how dark the soft shadows are"), TEXT("%"), "AbandonShipSoftShadows", 10, 0, 200, 0, [] { return FSceneShade::Dark * 100.0; }, [](double V) { FSceneShade::Dark = float(V / 100.0); }).Starts(130).EveryCar().When(HasDeck);
		for (int32 i = 0; i < Groups().Num(); ++i)
			P.Switch(Groups()[i].Name, Groups()[i].Key, [i] { return Groups()[i].bShown; }, [Me, i](bool b) { Groups()[i].bShown = b; Apply(Me->World(), Groups()[i]); }).Starts(1).EveryCar();
		P.Number(TEXT("Planks, tiles and seams on the floor: how strong"), TEXT("%"), "AbandonShipPattern", 10, 0, 300, 0, [] { return Pattern * 100.0; }, [Me](double V) { Pattern = float(V / 100.0); Draw(Me->World()); }).Starts(100).EveryCar();
		// What was switched off last time stays off when the race opens again.
		Panel.EveryFrame([Me](float)
		{
			static TWeakObjectPtr<UWorld> Last;
			UWorld* W = Me->World();
			if (Last == W || !IsHere(W)) return;
			Last = W;
			for (const FGroup& G : Groups()) if (!G.bShown) Apply(W, G);
			if (Pattern != 1.f) Draw(W);
		});
	}, [](UWorld* W) { return IsHere(W); });
}
