// A page of the F1 menu for what you see on Black Run: every group of things on and off, to look at it without them and to measure what they cost.
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FadingAir.h"
#include "MapActors.h"
#include "TunePanel.h"

namespace BlackRunLook
{
	/** Pieces whose names start with one of these belong together. The names come from art/race-black-run/look/things.py and place.py. */
	struct FGroup { const TCHAR* Name; FName Key; TArray<const TCHAR*> Starts; bool bShown = true; };
	static TArray<FGroup>& Groups()
	{
		static TArray<FGroup> List = {
			{ TEXT("Orange arrows on the road: show"), "BlackRunArrows", { TEXT("Line_arrows") } },
			{ TEXT("Posts with lamps and flags: show"), "BlackRunPosts", { TEXT("PASS_Post"), TEXT("Sail_0") } },
			{ TEXT("Fir trees beside the road: show"), "BlackRunFirs", { TEXT("Plain_fir") } },
			{ TEXT("Snowmen, penguins, fondue and other fun: show"), "BlackRunFun", { TEXT("Snowman"), TEXT("Penguin"), TEXT("Fondue"), TEXT("Frozen_surfer"), TEXT("Frozen_fish"), TEXT("Lost_bobsled"), TEXT("Weather_balloon"), TEXT("Record_holder") } },
			{ TEXT("Chairlift to the moon: show"), "BlackRunLift", { TEXT("Lift_"), TEXT("Line_lift") } },
			{ TEXT("Clouds beside the climb: show"), "BlackRunClouds", { TEXT("Cloud_1"), TEXT("Cloud_2"), TEXT("Cloud_3") } },
			{ TEXT("Mountains, woods and villages far away: show"), "BlackRunFar", { TEXT("Mountain"), TEXT("Wood"), TEXT("Village") } },
			{ TEXT("Stars: show"), "BlackRunStars", { TEXT("Stars") } },
			{ TEXT("What stands on the moon: show"), "BlackRunMoon", { TEXT("Moon_thing") } } };
		return List;
	}
	static void Apply(const UWorld* W, const FGroup& G)
	{
		if (!W) return;
		for (TActorIterator<AArtInstances> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All)
			{
				const FString Name = C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
				if (G.Starts.ContainsByPredicate([&Name](const TCHAR* S) { return Name.StartsWith(S); })) C->SetVisibility(G.bShown);
			}
		}
	}

	static FTunePageMaker Page(TEXT("Black Run: what you see"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		for (int32 i = 0; i < Groups().Num(); ++i)
			P.Switch(Groups()[i].Name, Groups()[i].Key, [i] { return Groups()[i].bShown; }, [Me, i](bool b) { Groups()[i].bShown = b; Apply(Me->World(), Groups()[i]); }).Starts(1).EveryCar();
		// What was switched off last time stays off when the race opens again.
		Panel.EveryFrame([Me](float)
		{
			static TWeakObjectPtr<UWorld> Last;
			UWorld* W = Me->World();
			if (Last == W || !AFadingAir::IsHere(W)) return;
			Last = W;
			for (const FGroup& G : Groups()) if (!G.bShown) Apply(W, G);
		});
	}, [](UWorld* W) { return AFadingAir::IsHere(W); });
}
