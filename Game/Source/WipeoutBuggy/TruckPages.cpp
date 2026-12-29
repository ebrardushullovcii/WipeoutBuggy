// The F1 pages of the two trucks. Their tricks have more lines on the page "More tricks".
#include "TowTower.h"
#include "TowerActor.h"
#include "Trucks.h"

#if defined(WB_NEW_CARS)
#include "NewCarLines.h"

namespace TruckPages
{
	using namespace NewCarPages;

	static FTunePageMaker Tow(TEXT("Tow Truck"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car = FTrucks::Tow;
		Start(P, Me, Car, TEXT("HammerThrow"));
		P.Action(TEXT("On the chain right now"), [] {}, [Me] { return FTrucks::SayChain(TowerTry::Round(Me->World())); });
		Line(P, FTrucks::ChainMost, "TruckChainMost", TEXT("Chain: how many it holds, compared to the table"), TEXT("%"), 10, 0, 400, 0);
		Line(P, FTrucks::ChainGrab, "TruckChainGrab", TEXT("Chain: how close others get before they hang on it too"), TEXT("%"), 10, 0, 400, 0);
		Line(P, FTrucks::ChainTime, "TruckChainTime", TEXT("Chain: how long they hang on it, compared to the table"), TEXT("%"), 10, 10, 400, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Hammer throw: how long it takes"), TEXT("s"), 0.1, 0.5, 8, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Hammer throw: from how far it grabs them"), TEXT("m"), 1, 2, 40, 0);
		Flag(P, FTow::bOn, "TowTowers", TEXT("Towers: the trick button hooks up the one next to the truck"));
		P.Action(TEXT("Towers: hook up the closest one, or set it down on the closest special square"), [Me]
		{
			ARoundGame* G = TowerTry::Round(Me->World());
			if (!G || !G->Car()) return;
			if (FTow::Load()) { float Far; if (!FTow::SetDown(*G, FTow::Square(*G, Far))) Me->Say(TEXT("There is no free special square")); return; }
			ATowerActor* Best = nullptr; double Least = 1e12; FString Why = TEXT("Build a tower first");
			for (ATowerActor* T : G->AllTowers()) if (const double Far = FVector::DistSquared2D(T->GetActorLocation(), G->Car()->GetActorLocation()); FTow::CanHook(*G, *T, &Why) && Far < Least) { Least = Far; Best = T; }
			if (!Best) Me->Say(Why); else if (G->Car()->Model().Name != FTrucks::Tow) Me->Say(TEXT("Drive the tow truck first")); else FTow::Hook(*G, *Best);
		}, [] { const ATowerActor* T = FTow::Load(); return T ? T->Info->DisplayName + TEXT(" is on the hook") : FString(); });
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Towers: how close the truck has to be"), TEXT("m"), 1, 4, 40, 0);
		Line(P, FTow::Tall, "TowTall", TEXT("Towers: how tall one looks on the hook"), TEXT("m"), 0.2, 0.6, 12, 1);
		Line(P, FTow::Crowd, "TowCrowd", TEXT("Towers: with so many surfers around, the button does the trick instead"), TEXT(""), 1, 1, 100, 0);
		Flag(P, FTow::bLights, "TowLights", TEXT("Towers: light over the special squares while one is on the hook"));
		Rest(P, Me, Car);
		P.Number(TEXT("Look: surfers on the counter at the back"), TEXT(""), NAME_None, 1, 0, 99, 0, [] { return double(FTruckMoves::Get().Towed % 100); }, [](double V) { FTruckMoves::Get().Towed = FMath::RoundToInt(V); }).Starts(0);
		Line(P, FTruckMoves::Hold, "TruckHold", TEXT("Look: hold the crane at this point of a hammer throw"), TEXT("%"), 5, 0, 100, 0);
		Line(P, FTruckMoves::Wild, "TruckWild", TEXT("Look, both trucks: how wild loose parts swing"), TEXT("%"), 10, 0, 300, 0);
	}, Works);

	static FTunePageMaker IceCream(TEXT("Ice Cream Truck"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car = FTrucks::IceCream;
		Start(P, Me, Car, TEXT("DroppedScoop"));
		P.Action(TEXT("The queue right now"), [] {}, [Me] { return FTrucks::Say(TowerTry::Round(Me->World())); });
		Line(P, FTrucks::MusicReach, "TruckMusicReach", TEXT("Music: how far it reaches, compared to the table"), TEXT("%"), 10, 0, 400, 0);
		Line(P, FTrucks::MusicStay, "TruckMusicStay", TEXT("Music: how long they stay for it, compared to the table"), TEXT("%"), 10, 0, 400, 0);
		Line(P, FTrucks::MusicLoud, "TruckMusicLoud", TEXT("Music: how loud, 0 is off"), TEXT("%"), 10, 0, 200, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Queue here: how much more towers hurt whoever waits"), TEXT("%"), 5, 0, 200, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Dropped scoop: how long it lasts"), TEXT("s"), 0.5, 0.5, 20, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Dropped scoop: from how far they smell it"), TEXT("m"), 1, 2, 40, 0);
		Rest(P, Me, Car);
		Flag(P, FTruckMoves::bOrgan, "TruckOrgan", TEXT("Look: the organ plays"));
		Line(P, FTruckMoves::ScoopHop, "TruckHop", TEXT("Look: how high the scoops jump"), TEXT("m"), 0.05, 0, 1.5, 2);
		P.Number(TEXT("Look: NOW SERVING"), TEXT(""), NAME_None, 1, 0, 999, 0, [] { return double(FTruckMoves::Get().Served % 1000); }, [](double V) { FTruckMoves::Get().Served = FMath::RoundToInt(V); }).Starts(0);
	}, Works);
}
#endif
