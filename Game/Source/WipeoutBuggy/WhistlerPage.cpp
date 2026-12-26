// The page of the F1 menu for Whistler, the lifeguard post.
#include "WhistlerAct.h"
#include "TowerTry.h"

namespace WhistlerPage
{
	static TowerTry::FPick Pick;
	static int32 Who = 0;

	/** The bosses he can wrestle, as far as the data knows them. */
	static TArray<FName> Bosses()
	{
		TArray<FName> Out;
		for (const FName N : { FName("SurfVan"), FName("BoardGiant"), FName("KiteCaptain"), FName("SharkRider"), FName("SurferKing") }) if (FGameData::Get().Enemies.Contains(N)) Out.Add(N);
		return Out;
	}

	static void Try(UTunePanel& Panel, FName Enemy)
	{
		ARoundGame* R = TowerTry::Round(Panel.World());
		const ATowerActor* T = TowerTry::Closest(R, "LifeguardPost");
		const FString Why = !T ? FString(TEXT("Put him somewhere first")) : R->GetPhase() != ERoundPhase::Fighting ? FString(TEXT("Start a wave first")) : FWhistler::Try(*R, *T, Enemy);
		if (!Why.IsEmpty()) Panel.Say(Why);
	}

	static FTunePageMaker Whistler(TEXT("Whistler"), 44, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Switch(TEXT("Rescue helicopter drops rings even on a quiet side"), "WhistlerRemoteRings", [] { return FWhistler::bRemoteRings; }, [](bool b) { FWhistler::bRemoteRings = b; }).Starts(1);
		UTunePanel* Me = &Panel;
		TowerTry::Start(P, Panel, "LifeguardPost", TEXT("Beach patrol"), TEXT("Rescue"), Pick);
		P.Action(TEXT("Do everything he can, right now"), [] { FWhistler::bNow = true; }, [] { return FString::Printf(TEXT("%d carried off, %d rings, %d repairs, %d rides"), FWhistler::Carried, FWhistler::Rings, FWhistler::Repairs, FWhistler::Rides); });
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* R = TowerTry::Round(Me->World())) R->DropSurfers(25); });
		P.Action(TEXT("Carry off a crowd carrier now"), [Me] { Try(*Me, "CrowdCarrier"); });
		P.Choice(TEXT("Wrestle this boss now (Enter)"), NAME_None, [] { TArray<FString> Out; for (const FName N : Bosses()) Out.Add(FGameData::Get().Enemy(N).DisplayName); if (Out.IsEmpty()) Out.Add(TEXT("None")); return Out; }, [] { return Who; }, [](int32 I) { Who = I; })
			.OnEnter([Me] { if (const TArray<FName> All = Bosses(); All.IsValidIndex(Who)) Try(*Me, All[Who]); });
		P.Switch(TEXT("Crowd carriers and bosses have moves of their own"), "WhistlerOwnMoves", [] { return FWhistler::bOwnMoves; }, [](bool b) { FWhistler::bOwnMoves = b; });
		P.Number(TEXT("How much The Big Hunk can take"), TEXT("%"), "WhistlerHunk", 10, 10, 400, 0, [] { return FWhistler::Hunk; }, [](double V) { FWhistler::Hunk = V; }).Starts(100);
		P.Action(TEXT("Wreck my car, to see the helicopter"), [Me]
		{
			ARoundGame* R = TowerTry::Round(Me->World());
			if (!R || R->GetPhase() != ERoundPhase::Fighting) { Me->Say(TEXT("Start a wave first")); return; }
			const ATowerActor* T = TowerTry::Closest(R, "LifeguardPost");
			if (!T || T->Tier[1] < 6) { Me->Say(TEXT("Only with Rescue at tier 6")); return; }
			const bool bEndless = R->bEndlessHealth;
			R->bEndlessHealth = false;
			FWhistler::RescueAgain(*R);
			R->HurtCar(100000.f);
			R->bEndlessHealth = bEndless;
		}, [] { return FString::Printf(TEXT("Brought back %d times"), FWhistler::Rescues); });
		P.Number(TEXT("How fast his lifeguards run"), TEXT("%"), "WhistlerPace", 10, 20, 400, 0, [] { return FWhistler::Pace; }, [](double V) { FWhistler::Pace = V; }).Starts(100);
		P.Number(TEXT("How far they throw surfers"), TEXT("%"), "WhistlerThrow", 10, 20, 400, 0, [] { return FWhistler::Throw; }, [](double V) { FWhistler::Throw = V; }).Starts(100);
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
