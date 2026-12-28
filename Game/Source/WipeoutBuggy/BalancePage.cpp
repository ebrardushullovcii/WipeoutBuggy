// The page of the F1 menu for how hard a round is: the numbers from before the balancing, and quick ways to make it easier or harder.
#include "Arsenal.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace BalancePage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static void Share(FTunePage& P, const TCHAR* Text, FName Key, float& Value)
	{
		P.Number(Text, TEXT("%"), Key, 10, 10, 500, 0, [&Value] { return Value * 100.0; }, [&Value](double V) { Value = float(V / 100.0); }).Starts(100);
	}

	/** What a good round looks like before its last wave: 30 towers, half of them finished and the rest halfway, and four finished weapons. */
	static void EndOfMap(ARoundGame* R)
	{
		if (!R || !R->Car() || R->Map().Sites.IsEmpty()) return;
		if (R->IsOver()) R->Restart();
		const FGameData& D = FGameData::Get();
		const TArray<FName> Kinds = R->TowerKinds();
		const int32 Sites = R->Map().Sites.Num();
		// Steps of 11 spread them over all roads. No map has a multiple of 11 squares.
		for (int32 i = 0; i < Sites && R->AllTowers().Num() < 30 && Kinds.Num(); ++i)
		{
			const int32 Site = i * 11 % Sites, N = R->AllTowers().Num();
			const FName Kind = Kinds[N % Kinds.Num()];
			if (R->TowerAt(Site)) continue;
			R->Xp += D.Tower(Kind)->BuildXp;
			ATowerActor* T = R->Build(Site, Kind);
			if (!T) { R->Xp -= D.Tower(Kind)->BuildXp; continue; }
			const int32 Main = N / Kinds.Num() % 2, Tiers = N % 2 ? 3 : 6, Side = N % 2 ? 1 : 2;
			while (T->Tier[1 - Main] < Side && T->CanUpgrade(1 - Main)) T->Upgrade(1 - Main);
			while (T->Tier[Main] < Tiers && T->CanUpgrade(Main)) T->Upgrade(Main);
		}
		R->LinkTowers();
		FLoadout& L = R->Arms()->Load;
		for (const TCHAR* W : { TEXT("SharkPack"), TEXT("RubberDuckArmy"), TEXT("BubbleBlower"), TEXT("BoomerangSurfboard") }) L.Give(W, 5);
		for (const TCHAR* E : { TEXT("MoreAtOnce"), TEXT("ChainReaction"), TEXT("Bounce") }) L.Give(E, 1);
		R->Arms()->Refresh();
		R->SkipTo(R->WaveCount());
	}

	static FTunePageMaker Page(TEXT("Balance"), 40, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Numbers for waves, enemies and prices"), "BalanceNumbers", [] { return TArray<FString>{ TEXT("New"), TEXT("Before the balancing") }; }, [] { return FGameData::bOldNumbers ? 1 : 0; }, [Me](int32 I)
		{
			if ((I == 1) == FGameData::bOldNumbers) return;
			FGameData::UseOldNumbers(I == 1);
			if (ARoundGame* R = Round(Me->World())) R->NumbersChanged();
		}).Starts(0);
		Share(P, TEXT("How many surfers come, from the next wave on"), "MoreSurfers", ARoundGame::MoreSurfers);
		P.Number(TEXT("Crowd size, as hard as before: more surfers who are weaker and worth less each, or fewer and stronger ones, from the next wave on"), TEXT("%"), "CrowdSize", 10, 25, 300, 0, [] { return ARoundGame::CrowdSize * 100.0; }, [](double V) { ARoundGame::CrowdSize = float(V / 100.0); }).Starts(100);
		P.Number(TEXT("How fast the plain surfers land, from the next wave on: so much of the time in the waves table"), TEXT("%"), "CrowdArrival", 5, 20, 200, 0, [] { return (ARoundGame::ArrivalTry >= 0.f ? ARoundGame::ArrivalTry : FGameData::Get().Rule("CrowdArrival")) * 100.0; }, [](double V) { ARoundGame::ArrivalTry = float(V / 100.0); }).Starts(FGameData::Get().Rule("CrowdArrival") * 100.0);
		P.Number(TEXT("How hard a boss hits the tank in the last wave"), TEXT("%"), "LastBossHits", 10, 0, 300, 0, [] { return (ARoundGame::LastBossTry >= 0.f ? ARoundGame::LastBossTry : FGameData::Get().Rule("LastBossTankHits")) * 100.0; }, [](double V) { ARoundGame::LastBossTry = float(V / 100.0); }).Starts(FGameData::Get().Rule("LastBossTankHits") * 100.0);
		Share(P, TEXT("Health of everyone who lands from now on"), "TougherSurfers", ARoundGame::TougherSurfers);
		Share(P, TEXT("Health of the next boss"), "TougherBosses", ARoundGame::TougherBosses);
		P.Number(TEXT("A harder end: everyone's health times this from the wave below on, bosses too (0: the difficulty's own number)"), TEXT("x"), "LateHealthTry", 0.25, 0, 10, 2, [] { return double(ARoundGame::LateHealthTry); }, [Me](double V) { ARoundGame::LateHealthTry = float(V); if (ARoundGame* R = Round(Me->World())) R->NumbersChanged(); }).Starts(0);
		P.Number(TEXT("A harder end: all of it from this wave on (0: the difficulty's own number)"), TEXT(""), "LateFromTry", 1, 0, 60, 0, [] { return double(ARoundGame::LateFromTry); }, [Me](double V) { ARoundGame::LateFromTry = FMath::RoundToInt(V); if (ARoundGame* R = Round(Me->World())) R->NumbersChanged(); }).Starts(0);
		P.Number(TEXT("A harder end: so many waves lead up to it (1: all at once)"), TEXT(""), "LateOver", 1, 1, 20, 0, [] { return double(ARoundGame::LateOver); }, [Me](double V) { ARoundGame::LateOver = FMath::RoundToInt(V); if (ARoundGame* R = Round(Me->World())) R->NumbersChanged(); }).Starts(4);
		// The early rise, from the difficulty's Grow columns. Four lines, each with 0 for the difficulty's own number.
		const auto Early = [&P, Me](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Most, int32 Digits, TFunction<double()> Get, TFunction<void(double)> Set)
		{
			P.Number(Name, Unit, Key, Step, 0, Most, Digits, MoveTemp(Get), [Me, Take = MoveTemp(Set)](double V) { Take(V); if (ARoundGame* R = Round(Me->World())) R->NumbersChanged(); }).Starts(0);
		};
		Early(TEXT("An early rise: everyone's health times this once it's all there, bosses too (0: the difficulty's own number)"), TEXT("x"), "GrowHealthTry", 0.05, 5, 2, [] { return double(ARoundGame::GrowHealthTry); }, [](double V) { ARoundGame::GrowHealthTry = float(V); });
		Early(TEXT("An early rise: what a surfer costs the tank and the car times this once it's all there (0: the difficulty's own number)"), TEXT("x"), "GrowDamageTry", 0.05, 5, 2, [] { return double(ARoundGame::GrowDamageTry); }, [](double V) { ARoundGame::GrowDamageTry = float(V); });
		Early(TEXT("An early rise: the first wave that has some of it (0: the difficulty's own number)"), TEXT(""), "GrowFromTry", 1, 60, 0, [] { return double(ARoundGame::GrowFromTry); }, [](double V) { ARoundGame::GrowFromTry = FMath::RoundToInt(V); });
		Early(TEXT("An early rise: all of it from this wave on (0: the difficulty's own number)"), TEXT(""), "GrowFullTry", 1, 60, 0, [] { return double(ARoundGame::GrowFullTry); }, [](double V) { ARoundGame::GrowFullTry = FMath::RoundToInt(V); });
		P.Number(TEXT("How tough everybody is on this map, next to the first map: health times this, hits times its square root (0: the map's own number)"), TEXT("x"), "MapTougherTry", 0.05, 0, 5, 2, [] { return double(ARoundGame::MapTougherTry); }, [Me](double V) { ARoundGame::MapTougherTry = float(V); if (ARoundGame* R = Round(Me->World())) R->NumbersChanged(); }).Starts(0);
		Share(P, TEXT("How hard towers hit"), "TowerPower", ARoundGame::TowerPower);
		P.Number(TEXT("A full tank lasts at least this long, however many surfers are at it (0: no limit, bosses never wait)"), TEXT("s"), "TankLasts", 5, 0, 300, 0, [] { return double(ARoundGame::TankLasts()); }, [](double V) { ARoundGame::TankLastsFor = float(V); }).Starts(FGameData::Get().Rule("TankLastsAtLeast"));
		P.Number(TEXT("How hard surfers hit the tank, next to what they do to the car and to towers"), TEXT("%"), "CrowdTankHits", 10, 0, 1000, 0, [] { return ARoundGame::Try(ARoundGame::TankHitsTry, "CrowdTankHits") * 100.0; }, [](double V) { ARoundGame::TankHitsTry = float(V / 100.0); }).Starts(FGameData::Get().Rule("CrowdTankHits") * 100.0);
		P.Number(TEXT("Driving into many at once: each costs so much less for every one before it (0: all cost the same)"), TEXT("%"), "RamCrowd", 5, 0, 200, 0, [] { return ARoundGame::Try(ARoundGame::RamCrowdTry, "RamCrowd") * 100.0; }, [](double V) { ARoundGame::RamCrowdTry = float(V / 100.0); }).Starts(FGameData::Get().Rule("RamCrowd") * 100.0);
		P.Number(TEXT("A full car lasts at least this long, however many surround it (below 0: the difficulty's own number, 0: no limit, bosses never wait)"), TEXT("s"), "CarLasts", .5, -1, 60, 1, [] { return double(ARoundGame::CarLastsFor); }, [](double V) { ARoundGame::CarLastsFor = float(V); }).Starts(-1);
		P.Action(TEXT("Try the end of a map: 30 towers, 4 finished weapons and the last wave"), [Me] { EndOfMap(Round(Me->World())); }, [Me] { const ARoundGame* R = Round(Me->World()); return FString::Printf(TEXT("%d towers"), R ? R->AllTowers().Num() : 0); });
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
