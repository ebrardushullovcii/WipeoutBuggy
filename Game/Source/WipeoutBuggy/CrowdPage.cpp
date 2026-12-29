// The crowd's page of the F1 menu: who leaves the roads, and how they walk.
#include "Crowd.h"
#include "Arsenal.h"
#include "FloodSet.h"
#include "GameData.h"
#include "Nonstop.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace CrowdPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}

	static FTunePageMaker Page(TEXT("Crowd"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Beaten surfers and things on the ground follow slopes"), "RestOnSlopes", [] { return AArsenal::bRestOnSlopes; }, [](bool b) { AArsenal::bRestOnSlopes = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Most surfers at once"), TEXT(""), "CrowdMost", 50, 50, 1500, 0, [] { return ACrowd::MostAtOnce(); }, [](double V) { ACrowd::MostHere = FMath::RoundToInt(V); }).Starts(FGameData::Get().Rule("MostEnemiesAlive"));
		const auto Flood = [&P](const TCHAR* Name, const TCHAR* Unit, FName Key, float& Value, double Times, double Step, double Most)
		{
			P.Number(Name, Unit, Key, Step, 0, Most, 0, [&Value, Key, Times] { return ARoundGame::Try(Value, Key) * Times; }, [&Value, Times](double V) { Value = float(V / Times); }).Starts(FGameData::Get().Rule(Key) * Times);
		};
		Flood(TEXT("A group lands, and a push throws people, only where at most so many stand in 10 m (0: anywhere)"), TEXT(""), "LandingRoom", ARoundGame::LandingTry, 1, 10, 500);
		Flood(TEXT("Groups that land on the side where the car is"), TEXT("%"), "LandNearCar", ARoundGame::LandNearTry, 100, 5, 100);
		Flood(TEXT("Groups that ride over the first part of the way in the first half of a round, from the next wave on"), TEXT("%"), "RideInEarly", ARoundGame::RideEarlyTry, 100, 5, 100);
		Flood(TEXT("The same at the end of a round"), TEXT("%"), "RideInShare", ARoundGame::RideInTry, 100, 5, 100);
		Flood(TEXT("They like places this close to the car, but never follow it"), TEXT("m"), "RideInMetres", ARoundGame::RideOffTry, 1, 5, 150);
		P.Number(TEXT("Health of plain surfers up to the middle of a round, next to an even share of the crowd's"), TEXT("%"), "CrowdTougher", 10, 10, 1000, 0, [] { return ARoundGame::Try(ARoundGame::ToughTry, "CrowdTougher") * 100.0; }, [](double V) { ARoundGame::ToughTry = float(V / 100.0); }).Starts(FGameData::Get().Rule("CrowdTougher") * 100.0);
		Flood(TEXT("Boards: plain surfers whose board takes the car's first hit from far away, and who then come for the car (0: off)"), TEXT("%"), "FloodBoards", FFloodSet::BoardsTry, 100, 10, 100);
		Flood(TEXT("Boards: closer to the car than this every hit counts"), TEXT("m"), "FloodBoardNear", FFloodSet::NearTry, 1, 1, 60);
		Flood(TEXT("Boards: after losing it nothing from the car beats them further away for"), TEXT("s"), "FloodBoardSeconds", FFloodSet::SecondsTry, 1, 0.5, 10);
		Flood(TEXT("Boards: they take a tower's hit too this close to the car (0: never)"), TEXT("m"), "FloodBoardTowers", FFloodSet::TowersTry, 1, 5, 120);
		Flood(TEXT("Boards: how hard somebody without one still hits the tank, towers and the car"), TEXT("%"), "FloodBoardHits", FFloodSet::HitsTry, 100, 5, 100);
		Flood(TEXT("Boards: nobody aims at somebody who can't fall while somebody else is in reach (100: on, 0: off)"), TEXT("%"), "FloodBoardAim", FFloodSet::AimTry, 100, 100, 100);
		P.Switch(TEXT("Boards: they break in two, and whoever is hit without one hops"), "FloodBoardShow", [] { return FFloodSet::bShown; }, [](bool b) { FFloodSet::bShown = b; }).Starts(1).EveryCar();
		Flood(TEXT("Sets: a new one comes every (0: boards always count)"), TEXT("s"), "FloodSetEvery", FFloodSet::EveryTry, 1, 5, 120);
		Flood(TEXT("Sets: how long one lasts"), TEXT("s"), "FloodSetSeconds", FFloodSet::LastsTry, 1, 1, 60);
		Flood(TEXT("Sets: everybody turns to the car from this far"), TEXT("m"), "FloodSetReach", FFloodSet::ReachTry, 1, 5, 150);
		// These count for everybody who lands from now on.
		P.Number(TEXT("Who leaves the road"), TEXT("%"), "CrowdFree", 5, 0, 100, 0, [] { return ACrowd::Leaving() * 100.0; }, [](double V) { ACrowd::FreeShare = V / 100.0; }).Starts(FGameData::Get().Rule("LeaveRoadShare") * 100.0);
		// These two count from the next wave on.
		P.Number(TEXT("Main road of a wave: how many come along it, another road every wave"), TEXT("%"), "CrowdMainRoad", 5, 0, 100, 0, [] { return ARoundGame::MainRoadShare() * 100.0; }, [](double V) { ARoundGame::OnMainRoad = V / 100.0; }).Starts(FGameData::Get().Rule("MainRoadShare") * 100.0);
		P.Number(TEXT("Main road: how often it is the road nearest to the car"), TEXT("%"), "CrowdMainNearCar", 5, 0, 100, 0, [] { return ARoundGame::MainRoadNearCar() * 100.0; }, [](double V) { ARoundGame::MainNearCar = V / 100.0; }).Starts(FGameData::Get().Rule("MainRoadNearCar") * 100.0);
		P.Number(TEXT("Surfers who send a car hunter instead, late in a round"), TEXT("%"), "CrowdHunters", 5, 0, 60, 0, [] { return ARoundGame::HunterShare(1000) * 100.0; }, [](double V) { ARoundGame::Hunters = V / 100.0; }).Starts(FGameData::Get().Rule("HunterShare") * 100.0);
		P.Number(TEXT("Surfers who turn to the car when it comes near"), TEXT("%"), "CrowdToCar", 5, 0, 100, 0, [] { return ACrowd::TurningToCar() * 100.0; }, [](double V) { ACrowd::CarShare = V / 100.0; }).Starts(FGameData::Get().Rule("CarDrawShare") * 100.0);
		P.Number(TEXT("They turn to it from this far"), TEXT("m"), "CrowdToCarFrom", 5, 10, 200, 0, [] { return ACrowd::CarReach(); }, [](double V) { ACrowd::CarWithin = V; }).Starts(FGameData::Get().Rule("CarDrawMeters"));
		P.Number(TEXT("Whoever leaves the road comes in on the car's side: likelier by"), TEXT("x"), "CrowdCarSide", 0.5, 0, 10, 1, [] { return ACrowd::GateToCar(); }, [](double V) { ACrowd::CarSide = V; }).Starts(FGameData::Get().Rule("GateNearCar"));
		const auto Surf = [&P](FName Key, const TCHAR* Label, const TCHAR* Unit, double Step, double Low, double High)
		{
			P.Number(Label, Unit, Key, Step, Low, High, Step < 0.1 ? 2 : Step < 1 ? 1 : 0, [Key] { return double(FNonstop::Num(Key)); },
				[Key](double V) { FNonstop::SetNum(Key, float(V)); }).Starts(FGameData::Get().Rule(Key));
		};
		// A new saved switch for the new attack. Retire just the old opt-out, never reset the tuning file.
		P.Switch(TEXT("Ride towards the car"), "SurfAttackOn", [] { return FNonstop::Num("SurfOn") > 0.f; },
			[](bool b) { FNonstop::SetNum("SurfOn", b ? 1.f : 0.f); }).Starts(FGameData::Get().Rule("SurfOn"));
		Surf("SurfFromWave", TEXT("First wave with riders"), TEXT(""), 1, 1, 31);
		Surf("SurfPerSecond", TEXT("Riders per group"), TEXT(""), 1, 0, 30);
		Surf("SurfLimit", TEXT("Most riding or chasing at once"), TEXT(""), 1, 0, 200);
		Surf("SurfInterval", TEXT("Minimum time between groups"), TEXT("s"), 1, 1, 60);
		Surf("SurfQuiet", TEXT("No new group after building, cards or pause for"), TEXT("s"), 1, 0, 20);
		Surf("SurfWarning", TEXT("Incoming rider warning"), TEXT("s"), 0.5, 0, 6);
		Surf("SurfWake", TEXT("Size of the wave under each board"), TEXT("x"), 0.05, 0, 1.5);
		Surf("SurfPace", TEXT("Board speed limit as a share of car top speed"), TEXT("x"), 0.05, 0.25, 2);
		Surf("SurfSpeed", TEXT("Top speed on the board"), TEXT("m/s"), 1, 5, 65);
		Surf("SurfEarliest", TEXT("Earliest crossing after the warning"), TEXT("s"), .5, 2, 8);
		Surf("SurfLatest", TEXT("Latest crossing after the warning"), TEXT("s"), .5, 4, 12);
		Surf("SurfSpacing", TEXT("Space between boards across the road"), TEXT("m"), .1, .5, 3);
		Surf("SurfSlowest", TEXT("Slowest approach as a share of board speed"), TEXT("x"), .05, .3, 1);
		Surf("SurfSteer", TEXT("Wait when the car steers more than"), TEXT("°"), 1, 0, 40);
		Surf("SurfAngle", TEXT("How far to either side of head-on"), TEXT("°"), 5, 10, 90);
		Surf("SurfSwings", TEXT("Swings at the car before leaving"), TEXT(""), 1, 1, 8);
		Surf("SurfLead", TEXT("Final steering correction"), TEXT("s"), 0.1, 0, 4);
		Surf("SurfBrake", TEXT("Chase after crossing only within"), TEXT("m"), 1, 5, 40);
		Surf("SurfLand", TEXT("Get off the board this close"), TEXT("m"), 1, 3, 25);
		Surf("SurfSeconds", TEXT("Longest ride"), TEXT("s"), 1, 1, 45);
		Surf("SurfGuard", TEXT("Minimum board health (0 uses normal health)"), TEXT(""), 1000, 0, 80000);
		Surf("SurfRamp", TEXT("Waves to reach full group size"), TEXT("waves"), 1, 1, 10);
		Surf("SurfEscort", TEXT("Stretch groups in earlier boss waves"), TEXT("x"), 0.1, 1, 5);
		Surf("SurfFinale", TEXT("Stretch groups in the last boss wave"), TEXT("x"), 0.1, 1, 12);
		Surf("SurfTowerShare", TEXT("Tower XP passed on when the car hits riders"), TEXT("x"), 0.05, 0, 1);
		Surf("SurfStars", TEXT("Riders’ stars fly to the car within"), TEXT("m"), 5, 0, 100);
		Surf("SurfHitShare", TEXT("Damage from attacks and rams after riding"), TEXT("x"), 0.05, 0, 1);
		Surf("OutOfReachSeconds", TEXT("Out of reach (water, behind a fence): back after this long, 0 is never"), TEXT("s"), 1, 0, 30);
		Surf("OutOfReachClimbs", TEXT("Out of reach: climbs out when land is this close, further away it's gone"), TEXT("m"), 5, 0, 200);
		P.Switch(TEXT("Calmer first waves"), "CrowdCalm", [] { return ACrowd::bCalmStart; }, [](bool b) { ACrowd::bCalmStart = b; });
		P.Switch(TEXT("Bosses throw a soft ground shadow"), "BossShadows", [] { return ACrowd::bBossShadows; }, [](bool b) { ACrowd::bBossShadows = b; }).Starts(1);
		P.Number(TEXT("How wide that shadow is"), TEXT("x"), "BossShadowSize", 0.05, 0.5, 2.5, 2, [] { return ACrowd::BossShadowSize; }, [](double V) { ACrowd::BossShadowSize = V; }).Starts(1.25);
		P.Number(TEXT("How dark that shadow is"), TEXT("%"), "BossShadowDark", 5, 10, 120, 0, [] { return ACrowd::BossShadowDark * 100.0; }, [](double V) { ACrowd::BossShadowDark = V / 100.0; }).Starts(100);
		P.Number(TEXT("How far around they go"), TEXT("°"), "CrowdAround", 10, 30, 180, 0, [] { return ACrowd::Around; }, [](double V) { ACrowd::Around = V; }).Starts(180);
		P.Number(TEXT("Longest detour"), TEXT("x"), "CrowdDetour", 0.1, 1, 2.5, 1, [] { return ACrowd::Detour; }, [](double V) { ACrowd::Detour = V; }).Starts(1.7);
		P.Number(TEXT("Group size"), TEXT(""), "CrowdGroup", 1, 1, 20, 0, [] { return ACrowd::GroupSize; }, [](double V) { ACrowd::GroupSize = FMath::RoundToInt(V); }).Starts(8);
		P.Number(TEXT("Weaving"), TEXT("°"), "CrowdWeave", 5, 0, 60, 0, [] { return ACrowd::Weave; }, [](double V) { ACrowd::Weave = V; }).Starts(30);
		P.Number(TEXT("Towers draw big ones from"), TEXT("x"), "CrowdAggro", 0.1, 0, 2, 1, [] { return ACrowd::AggroScale; }, [](double V) { ACrowd::AggroScale = V; }).Starts(1);
		P.Action(TEXT("Send 100 surfers from one place"), [Me] { if (ARoundGame* R = Round(Me->World())) R->LandSurfers(100); });
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
