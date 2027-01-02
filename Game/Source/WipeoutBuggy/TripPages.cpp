#include "RoadTrip.h"
#include "EndlessLand.h"
#include "GameModes.h"
#include "TripSettings.h"
#include "TunePanel.h"

namespace
{
	using namespace TripSettings;
	bool ShowTrip(UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; }
	bool OnTrip(UWorld* World) { return ARoadTrip::In(World) != nullptr; }

	FTunePageMaker TripPage(TEXT("Survival"), 44, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		P.Action(TEXT("Start a fresh trip"), [Me]
		{
			if (FGameModes::Start(Me->World(), "RoadTrip")) { if (Me->IsOpen()) Me->Key(EKeys::F1); }
			else Me->Say(TEXT("Build the Blank level first"));
		}, [Me]
		{
			const ARoadTrip* R = ARoadTrip::In(Me->World());
			return R ? FString::Printf(TEXT("Seed %d"), R->Seed()) : FString(TEXT("Enter"));
		}).Live();
		P.Number(TEXT("Route seed for next trip (0 rolls one)"), TEXT(""), "TripSeed", 1, 0, 999999, 0,
			[] { return Seed; }, [](double V) { Seed = int32(V); }).Starts(0).EveryCar();
		P.Switch(TEXT("Beach and moon only on next trip"), "TripPair", [] { return bPair; }, [](bool b) { bPair = b; }).Starts(0).EveryCar();
		P.Number(TEXT("Time to win"), TEXT("min"), "TripLength", 1, 0, 60, 0,
			[] { return GoalSeconds / 60.f; }, [](double V) { GoalSeconds = float(V * 60.); }).Starts(20).EveryCar();
		P.Number(TEXT("Bosses to beat"), TEXT(""), "TripBossGoal", 1, 0, 20, 0,
			[] { return BossGoal; }, [](double V) { BossGoal = int32(V); }).Starts(6).EveryCar();
		P.Number(TEXT("Different postcards to win"), TEXT(""), "TripCardGoal", 1, 0, 8, 0,
			[] { return CardsGoal; }, [](double V) { CardsGoal = int32(V); }).Starts(0).EveryCar();
		P.Number(TEXT("First boss after"), TEXT("s"), "TripBossTime", 10, 10, 360, 0,
			[] { return BossPeriod; }, [](double V) { BossPeriod = float(V); }).Starts(180).EveryCar();
		P.Number(TEXT("Most surfers at once"), TEXT(""), "TripCrowdLimit", 50, 50, 1500, 0,
			[] { return Limit; }, [](double V) { Limit = int32(V); }).Starts(1000).EveryCar();
		P.Number(TEXT("Crowd size and arrivals"), TEXT("x"), "TripDensity", .25, .25, 6, 2,
			[] { return Density; }, [](double V) { Density = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Hunter speed"), TEXT("x"), "TripPace", .1, .2, 4, 1,
			[] { return Speed; }, [](double V) { Speed = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How fast the big ones get tougher"), TEXT("x"), "TripTough", .25, 0, 6, 2,
			[] { return Tough; }, [](double V) { Tough = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How much ordinary surfers take"), TEXT("x"), "TripThick", .25, 0, 10, 2,
			[] { return Thick; }, [](double V) { Thick = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Repairs at a sight when the car is in bad shape"), TEXT("%"), "TripFix", 5, 0, 100, 0,
			[] { return Fix * 100.f; }, [](double V) { Fix = float(V) * .01f; }).Starts(50).EveryCar();
		P.Switch(TEXT("A second spare tire on the first trips"), "TripFirstSpare", [] { return bFirstSpare; }, [](bool b) { bFirstSpare = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Boss health"), TEXT("x"), "TripBossTough", .25, .25, 6, 2,
			[] { return BossTough; }, [](double V) { BossTough = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Crossing wave interval"), TEXT("s"), "TripRows", 1, 3, 60, 0,
			[] { return RowTime; }, [](double V) { RowTime = float(V); }).Starts(26).EveryCar();
		P.Number(TEXT("Level-up speed"), TEXT("x"), "TripXp", .25, .25, 8, 2,
			[] { return XpRate; }, [](double V) { XpRate = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Each level costs so many times the last one"), TEXT("x"), "TripLevelGrowth", .01, 1.05, 1.5, 2,
			[] { return LevelGrowth; }, [](double V) { LevelGrowth = float(V); }).Starts(1.28).EveryCar();
		P.Number(TEXT("Luck of every new level's cards"), TEXT(""), "TripCardLuck", .1, 0, 2, 1,
			[] { return CardLuck; }, [](double V) { CardLuck = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Luck stops counting in chests at"), TEXT(""), "TripMostLuck", .25, 0, 10, 2,
			[] { return MostLuck; }, [](double V) { MostLuck = float(V); }).Starts(1.5).EveryCar();
		P.Switch(TEXT("Chests with another one of a souvenir don't stop the trip"), "TripOnlyCard", [] { return bOnlyCard; }, [](bool V) { bOnlyCard = V; }).Starts(1).EveryCar();
		P.Number(TEXT("Clean landing XP"), TEXT("x"), "TripTricks", .25, 0, 6, 2,
			[] { return Tricks; }, [](double V) { Tricks = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Prize interval"), TEXT("s"), "TripPrize", 2, 6, 120, 0,
			[] { return PrizeTime; }, [](double V) { PrizeTime = float(V); }).Starts(48).EveryCar();
		P.Switch(TEXT("Chest thieves run away"), "TripChase", [] { return bChases; }, [](bool b) { bChases = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Every land plays its own music"), "TripLandMusic", [] { return bLandMusic; }, [](bool b) { bLandMusic = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Zone tricks and grip"), "TripPowers", [] { return bPowers; }, [](bool b) { bPowers = b; }).Starts(1).EveryCar();
		const auto Try = [&](const TCHAR* Name, void (ARoadTrip::*Act)())
		{
			P.Action(Name, [Me, Act] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) (R->*Act)(); }).When(OnTrip);
		};
		Try(TEXT("Give the next level on touchdown"), &ARoadTrip::GiveLevel);
		Try(TEXT("Send a crossing wave, a wall or two packs"), &ARoadTrip::CrossRoad);
		Try(TEXT("Send a prize"), &ARoadTrip::SendPrize);
		Try(TEXT("Call the next boss"), &ARoadTrip::SkipToBoss);
	}, ShowTrip);

	FTunePageMaker TripPlaces(TEXT("Survival stops"), 45, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Zones = FEndlessLand::ReadZones(false);
		for (int32 i = 0; i < Zones.Num(); ++i)
		{
			P.Action(*Zones[i].DisplayName, [Me, i] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->Visit(i); },
				[Me, i] { ARoadTrip* R = ARoadTrip::In(Me->World()); return R ? R->StopLabel(i) : FString(); }).Live();
		}
	}, OnTrip);
}
