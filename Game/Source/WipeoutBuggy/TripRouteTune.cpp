// F1: the routes, the levels and the exits between two lands.
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TunePanel.h"

namespace
{
	using FWay = FTripJourney;
	bool ShowTrip(UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; }
	bool OnTrip(UWorld* World) { return ARoadTrip::In(World) != nullptr; }

	FTunePageMaker RoutePage(TEXT("Road Trip route"), 45, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Maps;
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Route of the next trip"), NAME_None,
			[] { TArray<FString> All; for (const FTripRoute& R : TripRoutes::All()) All.Add(R.Title); return All; },
			[] { return FMath::Max(TripRoutes::All().IndexOfByPredicate([](const FTripRoute& R) { return R.Name == FTripBook::Get().Route(); }), 0); },
			[](int32 I) { if (TripRoutes::All().IsValidIndex(I)) FTripBook::Get().Pick("Route", TripRoutes::All()[I].Name); }).EveryCar();
		P.Choice(TEXT("Level of the next trip"), NAME_None,
			[] { TArray<FString> All; for (const FTripLevel& L : TripRoutes::Levels()) All.Add(L.Title); return All; },
			[] { return FMath::Max(TripRoutes::Levels().IndexOfByPredicate([](const FTripLevel& L) { return L.Name == FTripBook::Get().Hardness(); }), 0); },
			[](int32 I) { if (TripRoutes::Levels().IsValidIndex(I)) FTripBook::Get().Pick("Level", TripRoutes::Levels()[I].Name); }).EveryCar();
		P.Switch(TEXT("Two exits after every boss"), "TripExits", [] { return FWay::bExits; }, [](bool b) { FWay::bExits = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Exits open after"), TEXT("s"), "TripExitAfter", 1, 0, 30, 0, [] { return FWay::OpensAfter; }, [](double V) { FWay::OpensAfter = float(V); }).Starts(4).EveryCar();
		P.Number(TEXT("Exits open this far ahead"), TEXT("m"), "TripExitAhead", 5, 40, 250, 0, [] { return FWay::Ahead; }, [](double V) { FWay::Ahead = float(V); }).Starts(105).EveryCar();
		P.Number(TEXT("Each exit this far to its side"), TEXT("m"), "TripExitAside", 2, 12, 80, 0, [] { return FWay::Aside; }, [](double V) { FWay::Aside = float(V); }).Starts(26).EveryCar();
		P.Number(TEXT("Exit width, half of it"), TEXT("m"), "TripExitWide", 1, 5, 25, 0, [] { return FWay::Wide; }, [](double V) { FWay::Wide = float(V); }).Starts(11).EveryCar();
		P.Number(TEXT("Picture between two lands"), TEXT("s"), "TripCover", .2, 1, 8, 1, [] { return FWay::CoverLasts; }, [](double V) { FWay::CoverLasts = float(V); }).Starts(2.4).EveryCar();
		P.Action(TEXT("Open two exits now"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->Journey.Open(*R); }).When(OnTrip);
		P.Action(TEXT("Take the left exit now"), [Me]
		{
			ARoadTrip* R = ARoadTrip::In(Me->World());
			if (!R) return;
			if (!R->Journey.IsOpen()) R->Journey.Open(*R);
			if (Me->IsOpen()) Me->Key(EKeys::F1);
			R->Journey.Take(*R, 0);
		}).When(OnTrip);
	}, ShowTrip);
}
