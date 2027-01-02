// F1: the endless land of Road Trip.
#include "RoadTrip.h"
#include "BuggyPawn.h"
#include "TripDrive.h"
#include "TripGround.h"
#include "TripScenery.h"
#include "TripSettings.h"
#include "TunePanel.h"

namespace
{
	using namespace TripSettings;
	bool OnLand(UWorld* World) { return ARoadTrip::In(World) != nullptr; }

	FTunePageMaker TripLand(TEXT("Road Trip land"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Again = [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->Replant(); };
		P.Number(TEXT("Sand and mud slow the car"), TEXT("%"), "TripSoftGround", 5, 0, 200, 0,
			[] { return TripSettings::SoftGround * 100.f; }, [Me](double V) { TripSettings::SoftGround = float(V) * .01f; if (ARoadTrip* T = ARoadTrip::In(Me->World())) T->Upgrades().Refresh(*T); }).Starts(30).EveryCar();
		P.Number(TEXT("Trees, houses and signs"), TEXT("x"), "TripScenery", .1, 0, 2, 1,
			[] { return Scenery; }, [Again](double V) { Scenery = float(V); Again(); }).Starts(1).EveryCar();
		P.Number(TEXT("Tiles with a small place, like a surf camp"), TEXT("%"), "TripPlaces", 5, 0, 100, 0,
			[] { return FLandScenery::PlaceShare; }, [Again](double V) { FLandScenery::PlaceShare = float(V); Again(); }).Starts(55).EveryCar();
		P.Action(TEXT("Go to the next kind of small place"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->NextPlace(); },
			[Me] { const ARoadTrip* R = ARoadTrip::In(Me->World()); return R ? R->PlaceName() : FString(); }).Live();
		P.Number(TEXT("Roads show"), TEXT("%"), "TripRoads", 10, 0, 100, 0,
			[] { return TripSettings::Roads * 100.; }, [](double V) { TripSettings::Roads = float(V) / 100.f; }).Starts(100).EveryCar();
		P.Number(TEXT("Lamps along the park's paths"), TEXT("x"), "TripLamps", .1, 0, 4, 1,
			[] { return TripSettings::Lamps; }, [](double V) { TripSettings::Lamps = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Somebody yawns in The Big Nap every"), TEXT("s"), "TripYawn", 1, 0, 60, 0,
			[] { return TripSettings::Yawn; }, [](double V) { TripSettings::Yawn = float(V); }).Starts(9).EveryCar();
		P.Switch(TEXT("Houses and rocks are solid"), "TripSolid",
			[] { return bSolid; }, [Again](bool b) { bSolid = b; Again(); }).Starts(1).EveryCar();
		P.Number(TEXT("Boost for each tree or sign you flatten"), TEXT("%"), "TripKnock", 1, 0, 50, 0,
			[] { return Knock * 100.; }, [](double V) { Knock = float(V) / 100.f; }).Starts(3).EveryCar();
		P.Switch(TEXT("Every land has its own map's light"), "TripLight", [] { return bOwnLight; }, [](bool b) { bOwnLight = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Clouds"), "TripClouds", [] { return bClouds; }, [](bool b) { bClouds = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Land, mountains and sea in the distance"), "TripHorizon", [] { return bHorizon; }, [](bool b) { bHorizon = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Things make room for the camera"), "TripClearView", [] { return bClearView; }, [](bool b) { bClearView = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("They turn see-through instead of small"), "TripSeeThrough", [] { return bSeeThrough; }, [](bool b) { bSeeThrough = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Things in the way stay visible"), TEXT("%"), "TripSeen", 5, 0, 100, 0,
			[] { return SeenThrough * 100.; }, [](double V) { SeenThrough = float(V) / 100.f; }).Starts(20).EveryCar();
		P.Switch(TEXT("Real water"), "TripWater", [] { return bWater; }, [](bool b) { bWater = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Sunlight"), TEXT("x"), "TripSun", .1, 0, 3, 1,
			[] { return SunPower; }, [](double V) { SunPower = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Haze"), TEXT("x"), "TripHaze", .1, 0, 5, 1,
			[] { return Haze; }, [](double V) { Haze = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Planks, ripples, lines and tracks on the ground"), TEXT("x"), "TripDetail", .1, 0, 1, 1,
			[] { return GroundDetail; }, [](double V) { GroundDetail = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Airport belts run at"), TEXT("m/s"), "TripBelts", 1, -30, 30, 0,
			[] { return Belts; }, [](double V) { Belts = float(V); }).Starts(9).EveryCar();
		P.Number(TEXT("Every land has its own grip, like loose sand and powder"), TEXT("x"), "TripLandGrip", .1, 0, 1.5, 1,
			[] { return TripDrive::Ground; }, [](double V) { TripDrive::Ground = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Driving on a road fills the boost"), TEXT("x"), "TripRoadBoost", .5, 0, 10, 1,
			[] { return TripDrive::Roads; }, [](double V) { TripDrive::Roads = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Rivers carry the car at"), TEXT("m/s"), "TripRiver", 1, 0, 25, 0,
			[] { return TripDrive::River; }, [](double V) { TripDrive::River = float(V); }).Starts(8).EveryCar();
		P.Number(TEXT("The land's own events, like an avalanche, every"), TEXT("s"), "TripShows", 5, 0, 300, 0,
			[] { return ShowEvery; }, [](double V) { ShowEvery = float(V); }).Starts(55).EveryCar();
		P.Number(TEXT("They hit the crowd"), TEXT("x"), "TripShowCrowd", .1, 0, 5, 1,
			[] { return ShowCrowd; }, [](double V) { ShowCrowd = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("They hit the car"), TEXT("x"), "TripShowCar", .1, 0, 5, 1,
			[] { return ShowCar; }, [](double V) { ShowCar = float(V); }).Starts(1).EveryCar();
		static const TPair<const TCHAR*, const TCHAR*> Shows[] = { { TEXT("TidalWave"), TEXT("Now: tidal wave") }, { TEXT("CheeseRain"), TEXT("Now: popcorn from space") }, { TEXT("WhyLever"), TEXT("Now: everybody floats") },
			{ TEXT("FlashFlood"), TEXT("Now: flash flood") }, { TEXT("Geysers"), TEXT("Now: geysers") }, { TEXT("DuckFlood"), TEXT("Now: the sluice and its ducks") }, { TEXT("IceCube"), TEXT("Now: the ice cube") },
			{ TEXT("Combine"), TEXT("Now: the combine") }, { TEXT("Flight9"), TEXT("Now: Flight 9 lands") }, { TEXT("Avalanche"), TEXT("Now: avalanche") }, { TEXT("SnowHead"), TEXT("Now: the snowman's head") },
			{ TEXT("LooseWheel"), TEXT("Now: the loose Ferris wheel") }, { TEXT("Fireworks"), TEXT("Now: the grand finale of the fireworks") },
			{ TEXT("GreenLight"), TEXT("Now: the light turns green") }, { TEXT("Sweeper"), TEXT("Now: the street sweeper") },
			{ TEXT("RollOver"), TEXT("Now: somebody turns over in bed") }, { TEXT("CatPaw"), TEXT("Now: the cat's paw") } };
		for (const auto& Show : Shows)
		{
			const FName Which(Show.Key);
			P.Action(Show.Value, [Me, Which] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->Shows.Begin(*R, Which); });
		}
		P.Switch(TEXT("Big sights give a prize"), "TripSights",
			[] { return bSights; }, [](bool b) { bSights = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Stay at a sight for its prize"), TEXT("s"), "TripHold", .5, 0, 20, 1,
			[] { return Hold; }, [](double V) { Hold = float(V); }).Starts(4).EveryCar();
		P.Action(TEXT("Go to the nearest sight without its prize"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->VisitSight(); }, [Me]
		{
			const ARoadTrip* R = ARoadTrip::In(Me->World());
			return R && !R->StopName.IsEmpty() ? FString::Printf(TEXT("%s, %d m"), *R->StopName, FMath::RoundToInt(R->StopMetres)) : FString(TEXT("None close"));
		}).Live();
		P.Action(TEXT("Every sight has its prize again"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->DoneStops.Reset(); }, [Me]
		{
			const ARoadTrip* R = ARoadTrip::In(Me->World());
			return FString::Printf(TEXT("%d taken"), R ? R->DoneStops.Num() : 0);
		}).Live();
		static const TPair<const TCHAR*, const TCHAR*> Kinds[] = { { TEXT("Chest"), TEXT("Try a sight's prize: golden chest") }, { TEXT("Repair"), TEXT("Try a sight's prize: repairs") }, { TEXT("Boost"), TEXT("Try a sight's prize: full boost and everything fires") }, { TEXT("Stars"), TEXT("Try a sight's prize: ring of stars") } };
		for (const auto& Prize : Kinds)
		{
			const FName Kind(Prize.Key);
			P.Action(Prize.Value, [Me, Kind] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->PayStop(Kind, TEXT("From the F1 menu")); });
		}
	}, OnLand);
}
