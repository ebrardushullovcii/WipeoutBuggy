// F1: the routes, the levels and the exits between two lands.
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripSave.h"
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
		P.Number(TEXT("Exits open this far ahead"), TEXT("m"), "TripExitAhead", 5, 40, 250, 0, [] { return FWay::Ahead; }, [](double V) { FWay::Ahead = float(V); }).Starts(120).EveryCar();
		P.Number(TEXT("Each exit this far to its side"), TEXT("m"), "TripExitAside", 2, 12, 80, 0, [] { return FWay::Aside; }, [](double V) { FWay::Aside = float(V); }).Starts(27).EveryCar();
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
		P.Switch(TEXT("A trip you leave waits for you"), "TripGoesOn", [] { return FTripSave::bOn; }, [](bool b) { FTripSave::bOn = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Save this trip and go on from there"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World()); R && FTripSave::Keep(*R)) { FTripSave::GoOnNext(); if (Me->IsOpen()) Me->Key(EKeys::F1); ARoadTrip::StartTrip(Me->World()); } }).When(OnTrip);
	}, ShowTrip);

	using FWork = FTripJobs;
	FTunePageMaker JobsPage(TEXT("Road Trip jobs"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Rounds;
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Jobs on the road"), "TripJobs", [] { return FWork::bOn; }, [](bool b) { FWork::bOn = b; }).Starts(1).EveryCar();
		P.Number(TEXT("First offer in a land after"), TEXT("s"), "TripJobFirst", 5, 0, 180, 0, [] { return FWork::First; }, [](double V) { FWork::First = float(V); }).Starts(35).EveryCar();
		P.Number(TEXT("From a job to the next offer"), TEXT("s"), "TripJobGap", 5, 0, 180, 0, [] { return FWork::Gap; }, [](double V) { FWork::Gap = float(V); }).Starts(50).EveryCar();
		P.Number(TEXT("An offer stands this far ahead"), TEXT("m"), "TripJobAhead", 5, 30, 200, 0, [] { return FWork::Ahead; }, [](double V) { FWork::Ahead = float(V); }).Starts(85).EveryCar();
		P.Number(TEXT("Light of an offer, half its width"), TEXT("m"), "TripJobWide", 1, 4, 25, 0, [] { return FWork::Wide; }, [](double V) { FWork::Wide = float(V); }).Starts(9).EveryCar();
		P.Number(TEXT("Time for a job"), TEXT("x"), "TripJobTime", .1, .3, 4, 1, [] { return FWork::Time; }, [](double V) { FWork::Time = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Stars and gas money for a job"), TEXT("x"), "TripJobPay", .25, .25, 5, 2, [] { return FWork::Pay; }, [](double V) { FWork::Pay = float(V); }).Starts(1).EveryCar();
		P.Choice(TEXT("Start this job"), NAME_None,
			[] { TArray<FString> All; for (const FTripJobInfo& J : FWork::All()) All.Add(J.Title); return All; },
			[Me] { const ARoadTrip* R = ARoadTrip::In(Me->World()); const FTripJobInfo* J = R ? R->Jobs.Info() : nullptr; return J ? int32(J - FWork::All().GetData()) : 0; },
			[Me](int32 I) { if (ARoadTrip* R = ARoadTrip::In(Me->World()); R && FWork::All().IsValidIndex(I)) { R->Jobs.Offer(*R, FWork::All()[I].Name); R->Jobs.Start(*R); } }).When(OnTrip);
		P.Action(TEXT("Finish the running job"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) if (R->Jobs.IsRunning()) R->Jobs.Finish(*R, true); }).When(OnTrip);
	}, ShowTrip);
}
