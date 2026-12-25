// The F1 pages of the two trucks. Their tricks have more lines on the page "More tricks".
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
