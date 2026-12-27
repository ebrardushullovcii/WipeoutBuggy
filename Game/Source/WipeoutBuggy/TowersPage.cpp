// The page of the F1 menu for the towers with a character of their own.
#include "BuggyPawn.h"
#include "GameData.h"
#include "KickerAct.h"
#include "NewCars.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace TowersPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static ATowerActor* Closest(const ARoundGame* R, FName Type)
	{
		ATowerActor* Best = nullptr;
		if (R && R->Car()) for (ATowerActor* T : R->AllTowers()) if (T->Info->Name == Type && (!Best || FVector::Dist2D(T->GetActorLocation(), R->Car()->GetActorLocation()) < FVector::Dist2D(Best->GetActorLocation(), R->Car()->GetActorLocation()))) Best = T;
		return Best;
	}
	static int32 Main = 0, Tier = 0, Side = 0;

	static FTunePageMaker Kicker(TEXT("Kicker"), 41, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Choice(TEXT("Path"), NAME_None, [] { return TArray<FString>{ TEXT("Stunt show"), TEXT("Kickboxer") }; }, [] { return Main; }, [](int32 I) { Main = I; });
		P.Number(TEXT("Tier"), TEXT(""), NAME_None, 1, 0, 6, 0, [] { return Tier; }, [](double V) { Tier = FMath::RoundToInt(V); }).Starts(0);
		P.Number(TEXT("Other path's tier"), TEXT(""), NAME_None, 1, 0, 2, 0, [] { return Side; }, [](double V) { Side = FMath::RoundToInt(V); }).Starts(0);
		P.Action(TEXT("Put her on the closest square, for free"), [G] { if (ARoundGame* R = G()) R->FreeTower("RampTower", Main == 0 ? Tier : Side, Main == 0 ? Side : Tier); });
		P.Action(TEXT("Take me to her ramp"), [G, Me]
		{
			ARoundGame* R = G();
			const ATowerActor* T = Closest(R, "RampTower");
			if (!T) { Me->Say(TEXT("Put her somewhere first")); return; }
			const FVector Way = T->GetActorRightVector();
			R->Car()->PlaceAt(T->GetActorLocation() - Way * 3000. + FVector(0, 0, 200), Way, 14.f);
			R->Car()->AddBoost(1.f);
		}, [] { return FKicker::Score < 0 ? FString(TEXT("No jump yet")) : FString::Printf(TEXT("Last jump: %d of 10"), FKicker::Score); });
		P.Number(TEXT("How hard her ramp throws you"), TEXT("%"), "KickerThrow", 5, 50, 200, 0, [] { return FKicker::Throw; }, [](double V) { FKicker::Throw = V; }).Starts(100);
		P.Number(TEXT("How long you hang in the air"), TEXT("%"), "KickerHang", 10, 50, 250, 0, [] { return FKicker::Hang; }, [](double V) { FKicker::Hang = V; }).Starts(100);
		P.Number(TEXT("Help with aiming at the ramp"), TEXT("%"), "KickerAim", 25, 0, 200, 0, [] { return FKicker::Aim; }, [](double V) { FKicker::Aim = V; }).Starts(100);
		P.Number(TEXT("How far her boots shoot out"), TEXT("%"), "KickerReach", 10, 0, 100, 0, [] { return FKicker::Reach; }, [](double V) { FKicker::Reach = V; }).Starts(100);
	}, [](UWorld* W) { return Round(W) != nullptr; });

	/** The towers' own bars. More lines on the page "Round". */
	static FTunePageMaker Bars(TEXT("Round"), 40, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Number(TEXT("Buggy, good neighbor: how much faster towers close to it fill their own bar"), TEXT("%"), "NeighborMore", 5, 0, 300, 0, [] { return FNewCars::Num("Buggy", "TowerBonusValue") * 100.0; }, [](double V) { FNewCars::Set("Buggy", "TowerBonusValue", float(V / 100.0)); }).Starts(FNewCars::Usual("Buggy", "TowerBonusValue") * 100.0);
		P.Number(TEXT("Buggy, good neighbor: how close it has to be"), TEXT("m"), "NeighborReach", 5, 0, 200, 0, [] { return FNewCars::Num("Buggy", "TowerBonusRadius"); }, [](double V) { FNewCars::Set("Buggy", "TowerBonusRadius", float(V)); }).Starts(FNewCars::Usual("Buggy", "TowerBonusRadius"));
		P.Number(TEXT("Monster truck, bodyguard: how much less damage towers close to it take"), TEXT("%"), "GuardLess", 5, 0, 100, 0, [] { return FNewCars::Num("MonsterTruck", "TowerBonusValue") * 100.0; }, [](double V) { FNewCars::Set("MonsterTruck", "TowerBonusValue", float(V / 100.0)); }).Starts(FNewCars::Usual("MonsterTruck", "TowerBonusValue") * 100.0);
		P.Number(TEXT("Monster truck, bodyguard: how close it has to be"), TEXT("m"), "GuardReach", 5, 0, 200, 0, [] { return FNewCars::Num("MonsterTruck", "TowerBonusRadius"); }, [](double V) { FNewCars::Set("MonsterTruck", "TowerBonusRadius", float(V)); }).Starts(FNewCars::Usual("MonsterTruck", "TowerBonusRadius"));
		P.Number(TEXT("Motorcycle, delivery: how much faster towers fire after it races past"), TEXT("%"), "DeliveryMore", 5, 0, 300, 0, [] { return FNewCars::Num("Motorcycle", "TowerBonusValue") * 100.0; }, [G](double V) { FNewCars::Set("Motorcycle", "TowerBonusValue", float(V / 100.0)); if (ARoundGame* R = G()) R->LinkTowers(); }).Starts(FNewCars::Usual("Motorcycle", "TowerBonusValue") * 100.0);
		P.Number(TEXT("Motorcycle, delivery: how close it has to pass"), TEXT("m"), "DeliveryReach", 5, 0, 200, 0, [] { return FNewCars::Num("Motorcycle", "TowerBonusRadius"); }, [](double V) { FNewCars::Set("Motorcycle", "TowerBonusRadius", float(V)); }).Starts(FNewCars::Usual("Motorcycle", "TowerBonusRadius"));
		P.Number(TEXT("Motorcycle, delivery: how long it lasts"), TEXT("s"), "DeliveryLasts", 1, 0, 30, 0, [] { return FNewCars::Num("Motorcycle", "TowerBonusSeconds"); }, [](double V) { FNewCars::Set("Motorcycle", "TowerBonusSeconds", float(V)); }).Starts(FNewCars::Usual("Motorcycle", "TowerBonusSeconds"));
		P.Number(TEXT("Freezers: time between two Ice Ages, however many can do it"), TEXT("s"), "IceAgeApart", 1, 0, 60, 0, [G] { const ARoundGame* R = G(); return R ? R->IceAgeRest() : 0.f; }, [](double V)
		{
			// The number from the table isn't kept, so later changes there still count.
			ARoundGame::IceAgeApart = FMath::IsNearlyEqual(float(V), FGameData::Get().Rule("IceAgeRestSeconds"), 0.001f) ? -1.f : float(V);
		}).Starts(FGameData::Get().Rule("IceAgeRestSeconds"));
		P.Number(TEXT("Freezers: so long a surfer is safe from the other freezers' snowmen and Ice Ages after one held them (0 = no rest)"), TEXT("s"), "IceHoldRest", 1, 0, 60, 0, [] { return double(ARoundGame::IceHoldTry >= 0.f ? ARoundGame::IceHoldTry : FGameData::Get().Rule("IceHoldRestSeconds")); }, [](double V)
		{
			ARoundGame::IceHoldTry = FMath::IsNearlyEqual(float(V), FGameData::Get().Rule("IceHoldRestSeconds"), 0.001f) ? -1.f : float(V);
		}).Starts(FGameData::Get().Rule("IceHoldRestSeconds"));
		const auto InTable = [](FName Row) { const FDataRow* R = FGameData::Get().Table("tower_stats").Find(Row); return R ? R->Num("Value") : 0.f; };
		P.Number(TEXT("Freezers: how long an Ice Age holds everyone"), TEXT("s"), "IceAgeLasts", 0.5, 0, 10, 1, [InTable] { return double(ARoundGame::IceAgeLastsTry >= 0.f ? ARoundGame::IceAgeLastsTry : InTable("Freezer_Blizzard_6_IceAgeSeconds")); }, [InTable](double V)
		{
			ARoundGame::IceAgeLastsTry = FMath::IsNearlyEqual(float(V), InTable("Freezer_Blizzard_6_IceAgeSeconds"), 0.001f) ? -1.f : float(V);
		}).Starts(InTable("Freezer_Blizzard_6_IceAgeSeconds"));
		P.Number(TEXT("Freezers: how many surfers their snowmen stop at once"), TEXT(""), "SnowmenHold", 1, 0, 60, 0, [InTable] { return double(ARoundGame::SnowmenHoldTry >= 0.f ? ARoundGame::SnowmenHoldTry : InTable("Freezer_Blizzard_4_SnowmanHolds")); }, [InTable](double V)
		{
			ARoundGame::SnowmenHoldTry = FMath::IsNearlyEqual(float(V), InTable("Freezer_Blizzard_4_SnowmanHolds"), 0.001f) ? -1.f : float(V);
		}).Starts(InTable("Freezer_Blizzard_4_SnowmanHolds"));
		P.Switch(TEXT("One huge bolt stops at the first surfer"), "OverchargeSingle", [] { return FGameData::bSingleBolt; }, [](bool b) { FGameData::bSingleBolt = b; }).Starts(1);
		P.Switch(TEXT("Upgrades never undo a better one of the other path or a lower tier"), "BetterUpgradeWins", [] { return FGameData::bBetterUpgradeWins; }, [G](bool b)
		{
			FGameData::bBetterUpgradeWins = b;
			if (ARoundGame* R = G()) { for (ATowerActor* T : R->AllTowers()) if (T) T->TakeNumbers(); R->LinkTowers(); }
		}).Starts(1);
		P.Switch(TEXT("The round's time stays exact, also after hours"), "RoundTimeExact", [] { return ARoundGame::bExactTime; }, [](bool b) { ARoundGame::bExactTime = b; }).Starts(1);
		P.Action(TEXT("Every tower earns 100 XP for its own bar"), [G] { if (ARoundGame* R = G()) for (ATowerActor* T : R->AllTowers()) T->Feed(100.f); },
			[G] { const ARoundGame* R = G(); int32 Free = 0; if (R) for (const ATowerActor* T : R->AllTowers()) Free += T->bFree; return FString::Printf(TEXT("%d free upgrades wait"), Free); });
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
