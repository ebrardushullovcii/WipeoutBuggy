// Nonstop waves on the round's page of the F1 menu.
#include "Crowd.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Nonstop.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace NonstopPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, double Show, double Usual)
	{
		const FDataRow* R = FGameData::Get().Table("rules").Find(Name);
		P.Number(Text, Unit, Name, Step, Least, Most, 0, [Name, Show] { return double(FNonstop::Num(Name)) * Show; }, [Name, Show](double V) { FNonstop::SetNum(Name, float(V / Show)); }).Starts(R ? double(R->Num("Value")) * Show : Usual);
	}

	static FTunePageMaker Page(TEXT("Round"), 40, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Switch(TEXT("Waves start by themselves"), NAME_None, [] { return FNonstop::bOn; }, [G](bool b) { FNonstop::bOn = b; if (ARoundGame* R = G()) FGameSettings::Get().Set("nonstop", b, R->GetWorld()); }).Starts(1); // the same as in the settings
		Line(P, TEXT("Time before the first wave"), TEXT("s"), "NonstopFirstSeconds", 5, 0, 120, 1, 20);
		Line(P, TEXT("Minimum countdown after building"), TEXT("s"), "NonstopAfterBuild", 1, 0, 10, 1, 3);
		Line(P, TEXT("Time between two waves"), TEXT("s"), "NonstopNextSeconds", 1, 0, 60, 1, 6);
		Line(P, TEXT("The next wave comes when this many are left"), TEXT("%"), "NonstopShareLeft", 5, 0, 100, 100, 10);
		Line(P, TEXT("In the last wave the last ones give up when this many are left (0: beat them all)"), TEXT(""), "LastWaveGivesUp", 5, 0, 300, 1, 0);
		P.Switch(TEXT("The next wave waits for a boss"), "NonstopBoss", [] { return FNonstop::bWaitsForBoss; }, [](bool b) { FNonstop::bWaitsForBoss = b; }).Starts(1);
		Line(P, TEXT("Chests can bring a second weapon from wave"), TEXT(""), "SecondWeaponWave", 1, 1, 30, 1, 3);
		Line(P, TEXT("Room for one more weapon every so many waves (0: all at once)"), TEXT("waves"), "NextWeaponWaves", 1, 0, 10, 1, 4);
		Line(P, TEXT("The last weapon place opens no earlier than wave"), TEXT(""), "LastWeaponWave", 1, 1, 30, 1, 24);
		P.Action(TEXT("Start the next wave now"), [G, Me]
		{
			ARoundGame* R = G();
			if (R && R->IsPicking()) Me->Say(TEXT("Pick a card first")); else if (R && R->CanStartWave()) R->StartWave(); else Me->Say(TEXT("This wave has to end first"));
		}, [G]
		{
			const ARoundGame* R = G();
			if (!R || !R->Crowd() || R->IsOver()) return FString();
			if (R->GetPhase() == ERoundPhase::Fighting) return FString::Printf(TEXT("%d are left"), R->SurfersLeft());
			return FNonstop::Runs(*R) ? FString::Printf(TEXT("comes in %d s"), FMath::CeilToInt(R->Nonstop.Left())) : FString(TEXT("waits for you"));
		});
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
