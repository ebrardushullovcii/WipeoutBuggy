// The page of the F1 menu for how hard a round is: the numbers from before the balancing, and quick ways to make it easier or harder.
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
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
		P.Number(TEXT("Most on the map at once. Later groups wait on the ship"), TEXT(""), "MostAtOnce", 50, 50, 1500, 0, [] { return (double)ARoundGame::MostAlive(); }, [](double V)
		{
			// The number from the table isn't kept, so later changes there still count.
			const int32 N = FMath::RoundToInt(V);
			ARoundGame::MostAtOnce = N == FMath::RoundToInt(FGameData::Get().Rule("MostEnemiesAlive")) ? 0 : N;
		}).Starts(FGameData::Get().Rule("MostEnemiesAlive"));
		Share(P, TEXT("Health of everyone who lands from now on"), "TougherSurfers", ARoundGame::TougherSurfers);
		Share(P, TEXT("Health of the next boss"), "TougherBosses", ARoundGame::TougherBosses);
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
