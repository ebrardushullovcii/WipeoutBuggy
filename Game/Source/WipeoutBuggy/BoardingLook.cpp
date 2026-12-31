// Final Boarding Call's look on a page of its own in the F1 menu: every layer that lies on the plain race, on and off, to see and to measure what it costs, and which shadows there are.
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "RaceTrack.h"
#include "SpeedSwitches.h"
#include "TunePanel.h"

namespace BoardingLook
{
	/** What art/race-airport/look puts beside the road, by the start of the mesh names. Nothing here stops a car. */
	struct FLayer { const TCHAR* Name; FName Key; TArray<FString> Starts; bool bShown = true; };
	static FLayer Layers[] = {
		{ TEXT("Trees and firs"), "BoardingTrees", { TEXT("Blossom"), TEXT("Poplar"), TEXT("Snowfir"), TEXT("Youngfir") } },
		{ TEXT("Flowers, bushes and grass"), "BoardingFlowers", { TEXT("Azalea"), TEXT("Tulip"), TEXT("Meadow") } },
		{ TEXT("Signs, bags and other small things"), "BoardingSmall", { TEXT("Way_sign"), TEXT("Poster"), TEXT("Windsock"), TEXT("Baggage_train"), TEXT("Seat_row"), TEXT("Lamp"), TEXT("Trolley"), TEXT("Bags_"), TEXT("Cone"), TEXT("Giant_"), TEXT("Shop_shelf"), TEXT("Shop_plinth"), TEXT("Confiscated") } },
		{ TEXT("Snowmen, snow heaps and the chairlift"), "BoardingWinter", { TEXT("Snowman"), TEXT("Ploughed_snow"), TEXT("Lift_"), TEXT("Snow_gun"), TEXT("Ski_rack"), TEXT("Runway_plough"), TEXT("Snowballs"), TEXT("Skis_in"), TEXT("Surfer_in"), TEXT("Sledge"), TEXT("Soup_dog"), TEXT("Bobble_hat"), TEXT("Frozen_bar") } },
		{ TEXT("Mountains, village and clouds"), "BoardingFar", { TEXT("Far_land"), TEXT("Chalet"), TEXT("Church"), TEXT("Hotel"), TEXT("Cumulus"), TEXT("Whole_plane"), TEXT("Radar") } },
	};
	static bool bPieceShadows = true, bPlaneShadow = false;
	static TWeakObjectPtr<UWorld> Done;
	/** What cast a shadow when the level opened. */
	static TSet<TWeakObjectPtr<UStaticMeshComponent>> Casters;

	static bool IsHere(UWorld* W)
	{
		if (!W) return false;
		TActorIterator<ARaceTrack> It(W);
		return It && It->TrackName == "FinalBoardingCall";
	}

	static void ApplyPlaneShadow(UWorld* W)
	{
		if (!W) return;
		for (TActorIterator<AStaticMeshActor> It(W); It; ++It)
			if (UStaticMeshComponent* C = It->GetStaticMeshComponent(); C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().StartsWith(TEXT("Flight_10"))) C->SetCastShadow(bPlaneShadow);
	}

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
				if (Casters.Contains(C)) C->SetCastShadow(bPieceShadows);
			}
		}
		ApplyPlaneShadow(W);
	}

	static void AddSpeedSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "BoardingPlaneShadow"; Sw.Category = TEXT("RaceSpeed"); Sw.Title = TEXT("Final Boarding Call: the plane casts a shadow");
		Sw.bPrice = true; // only to compare, never saved. For good it's a line on Final Boarding Call: the look
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
		Sw.Apply = [](float Val)
		{
			bPlaneShadow = Val > 0.5f;
			if (!GEngine) return;
			for (const FWorldContext& Ctx : GEngine->GetWorldContexts())
				if (UWorld* W = Ctx.World(); W && W->IsGameWorld() && IsHere(W)) ApplyPlaneShadow(W);
		};
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSpeedSwitch); });

	static void Opened(UWorld* W)
	{
		Casters.Reset();
		for (TActorIterator<AArtInstances> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All) if (C->CastShadow) Casters.Add(C);
		}
		Apply(W);
	}

	static FTunePageMaker Page(TEXT("Final Boarding Call: the look"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		for (FLayer& L : Layers) P.Switch(L.Name, L.Key, [&L] { return L.bShown; }, [&L, Me](bool b) { L.bShown = b; if (IsHere(Me->World())) Apply(Me->World()); }).Starts(1);
		P.Switch(TEXT("The plane casts a shadow"), "BoardingPlaneShadow", [] { return bPlaneShadow; }, [Me](bool b) { bPlaneShadow = b; if (IsHere(Me->World())) Apply(Me->World()); }).Starts(0);
		P.Switch(TEXT("Buildings and planes beside the road cast shadows"), "BoardingShadows", [] { return bPieceShadows; }, [Me](bool b) { bPieceShadows = b; if (IsHere(Me->World())) Apply(Me->World()); }).Starts(1);
		// A level that has just opened gets the saved choices, too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W) { Done = W; if (IsHere(W)) Opened(W); } });
	}, IsHere);
}
