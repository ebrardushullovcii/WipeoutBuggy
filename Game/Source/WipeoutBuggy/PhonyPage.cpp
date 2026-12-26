// The page of the F1 menu for Big Phony, the decoy tower.
#include "PhonyAct.h"
#include "TowerTry.h"

namespace PhonyPage
{
	static TowerTry::FPick Pick;

	static void DoAsk(UTunePanel& Panel, FName What)
	{
		ARoundGame* Round = TowerTry::Round(Panel.World());
		if (!Round) return;
		const FString Why = FPhony::Ask(*Round, What);
		if (!Why.IsEmpty()) Panel.Say(Why);
	}

	static FTunePageMaker Phony(TEXT("Big Phony"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Switch(TEXT("World Premiere reaches the whole road"), "PhonyRoadPremiere", [] { return FPhony::bRoadPremiere; }, [](bool b) { FPhony::bRoadPremiere = b; }).Starts(1);
		UTunePanel* Me = &Panel;
		TowerTry::Start(P, Panel, "Decoy", TEXT("Superstar"), TEXT("Stuntman"), Pick);
		P.Action(TEXT("Throw a bag now"), [Me] { DoAsk(*Me, "Throw"); }, [] { return FString::Printf(TEXT("%d thrown, %d surfers pulled in"), FPhony::BagsThrown, FPhony::SurfersBagged); });
		P.Action(TEXT("Throw a bag at whoever is chasing me"), [Me] { DoAsk(*Me, "ThrowChased"); });
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* Round = TowerTry::Round(Me->World())) Round->DropSurfers(25); });
		P.Action(TEXT("World Premiere now"), [Me] { DoAsk(*Me, "Premiere"); });
		P.Action(TEXT("Topple now"), [Me] { DoAsk(*Me, "Topple"); });
		P.Action(TEXT("Launch Blockbuster rocket now"), [Me] { DoAsk(*Me, "Rocket"); }, [] { return FString::Printf(TEXT("%d rockets landed"), FPhony::RocketsLanded); });
		P.Choice(TEXT("Play one of his moves (Enter)"), NAME_None, [] { return FPhony::MoveNames(); }, [] { return FPhony::TryMove; }, [](int32 I) { FPhony::TryMove = I; })
			.OnEnter([Me] { DoAsk(*Me, "Move"); });

		P.Choice(TEXT("Which bag"), "PhonyBagKind", [] { return TArray<FString>{ TEXT("By his tier"), TEXT("Purse"), TEXT("Smaller handbag"), TEXT("Big handbag") }; }, [] { return FPhony::WhichBag; }, [](int32 I) { FPhony::WhichBag = I; }).Starts(0);
		P.Number(TEXT("Seconds between bags"), TEXT("s"), "PhonyBagEvery", 1, 2, 60, 0, [] { return FPhony::BagEvery; }, [](double V) { FPhony::BagEvery = float(V); }).Starts(25);
		P.Number(TEXT("How far he throws"), TEXT("m"), "PhonyBagReach", 5, 20, 150, 0, [] { return FPhony::BagReach; }, [](double V) { FPhony::BagReach = float(V); }).Starts(75);
		P.Number(TEXT("The bag pulls from"), TEXT("m"), "PhonyBagPull", 1, 5, 50, 0, [] { return FPhony::BagPull; }, [](double V) { FPhony::BagPull = float(V); }).Starts(20);
		P.Number(TEXT("Room at the bag"), TEXT("%"), "PhonyBagRoom", 25, 25, 300, 0, [] { return FPhony::BagRoom; }, [](double V) { FPhony::BagRoom = float(V); }).Starts(100);
		P.Number(TEXT("Health of the bag"), TEXT("%"), "PhonyBagHealth", 25, 25, 400, 0, [] { return FPhony::BagHealth; }, [](double V) { FPhony::BagHealth = float(V); }).Starts(100);
		P.Number(TEXT("Longest time a bag lies there"), TEXT("s"), "PhonyBagSec", 1, 3, 30, 0, [] { return FPhony::BagSeconds; }, [](double V) { FPhony::BagSeconds = float(V); }).Starts(12);
		P.Number(TEXT("Smallest crowd he throws at"), TEXT(""), "PhonyBagLeast", 1, 1, 20, 0, [] { return FPhony::BagLeast; }, [](double V) { FPhony::BagLeast = FMath::RoundToInt(V); }).Starts(4);
		P.Switch(TEXT("Only one bag on the whole map"), "PhonyOneBag", [] { return FPhony::bOnlyOneBag; }, [](bool b) { FPhony::bOnlyOneBag = b; });
		P.Choice(TEXT("Car hunters fall for it"), "PhonyHunters", [] { return TArray<FString>{ TEXT("Never"), TEXT("From Superstar 4"), TEXT("Always") }; }, [] { return FPhony::CarHunters; }, [](int32 I) { FPhony::CarHunters = I; }).Starts(1);
		P.Number(TEXT("How far he fools surfers himself"), TEXT("m"), "PhonyLureRange", 5, 20, 150, 0, [] { return FPhony::LureRange; }, [](double V) { FPhony::LureRange = float(V); }).Starts(75);
		P.Number(TEXT("Rest before somebody is fooled again"), TEXT("s"), "PhonyRest", 1, 0, 30, 0, [] { return FPhony::RestSeconds; }, [](double V) { FPhony::RestSeconds = float(V); }).Starts(12);
		P.Switch(TEXT("Show his reach and the bag's"), "PhonyShowReach", [] { return FPhony::bShowReach; }, [](bool b) { FPhony::bShowReach = b; });
		P.Number(TEXT("How long the bag flies"), TEXT("s"), "PhonyFlightSec", 0.1, 0.5, 4.0, 1, [] { return FPhony::FlightSeconds; }, [](double V) { FPhony::FlightSeconds = float(V); }).Starts(1.6);
		P.Number(TEXT("How high the bag flies"), TEXT("%"), "PhonyFlightArch", 10, 30, 250, 0, [] { return FPhony::FlightArch; }, [](double V) { FPhony::FlightArch = float(V); }).Starts(100);
		P.Number(TEXT("Somersaults in the air"), TEXT(""), "PhonySomersaults", 1, 1, 5, 0, [] { return FPhony::Somersaults; }, [](double V) { FPhony::Somersaults = FMath::RoundToInt(V); }).Starts(2);
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
