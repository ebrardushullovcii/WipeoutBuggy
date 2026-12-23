// The page of the F1 menu for Whistler, the lifeguard post.
#include "WhistlerAct.h"
#include "TowerTry.h"

namespace WhistlerPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Whistler(TEXT("Whistler"), 44, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		TowerTry::Start(P, Panel, "LifeguardPost", TEXT("Beach patrol"), TEXT("Rescue"), Pick);
		P.Action(TEXT("Do everything he can, right now"), [] { FWhistler::bNow = true; }, [] { return FString::Printf(TEXT("%d carried off, %d rings, %d repairs, %d rides"), FWhistler::Carried, FWhistler::Rings, FWhistler::Repairs, FWhistler::Rides); });
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* R = TowerTry::Round(Me->World())) R->DropSurfers(25); });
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
