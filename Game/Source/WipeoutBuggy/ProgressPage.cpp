// The progress page of the F1 menu: points, unlocks and starting over, without playing for them.
#include "GameData.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace ProgressPage
{
	static SMenuScreens* Menu(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->Menu() : nullptr;
	}
	static double Asked = -100;
	static int32 Part = 0, Hard = 1;
	static const FName Difficulties[3] = { "Easy", "Medium", "Hard" };

	static FTunePageMaker Page(TEXT("Progress"), 45, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return UProfile::Get(Me->World()); };
		P.Number(TEXT("Garage points"), TEXT(""), NAME_None, 100, 0, 100000, 0, [G] { const UProfile* F = G(); return F ? F->Points() : 0; }, [G](double V) { if (UProfile* F = G()) F->SetPoints(FMath::RoundToInt(V)); });
		P.Action(TEXT("5,000 points"), [G] { if (UProfile* F = G()) F->SetPoints(F->Points() + 5000); });
		P.Action(TEXT("Unlock everything"), [G, Me] { if (UProfile* F = G()) { F->UnlockEverything(); Me->Say(TEXT("Everything is unlocked. What isn't in the game yet still says so")); } });
		P.Number(TEXT("Stars"), TEXT("of 12"), NAME_None, 1, 0, 12, 0, [G] { const UProfile* F = G(); return F ? F->Stars() : 0; }, [G](double V) { if (UProfile* F = G()) F->SetStars(FMath::RoundToInt(V)); });
		P.Number(TEXT("Stars on a map for its race"), TEXT(""), "StarsForRace", 1, 1, 4, 0, [] { return UProfile::StarsForRace(); }, [](double V) { UProfile::RaceStars = FMath::RoundToInt(V); }).Starts(FGameData::Get().Rule("StarsForRace"));
		P.Choice(TEXT("Win Sunbreak Cay (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("Easy"), TEXT("Medium"), TEXT("Hard") }; }, [] { return Hard; }, [](int32 I) { Hard = I; })
			.OnEnter([G, Me] { if (UProfile* F = G()) { F->WinMap("Coast", Difficulties[Hard]); Me->Say(TEXT("Won, without a single surfer")); } });
		P.Choice(TEXT("One garage level (Enter)"), NAME_None, [] { TArray<FString> L; for (const FName N : UProfile::Parts()) L.Add(N.ToString()); return L; }, [] { return Part; }, [](int32 I) { Part = I; })
			.OnEnter([G, Me]
			{
				UProfile* F = G();
				if (!F) return;
				const FName Car = F->Loadout().Car, Name = UProfile::Parts()[Part];
				const FGarageOffer O = F->Offer(Car, Name);
				if (!O.Level) { Me->Say(TEXT("That part is finished")); return; }
				F->SetPoints(F->Points() + O.Cost);
				F->Buy(Car, Name);
				Me->Say(FString::Printf(TEXT("%s %d. It counts from the next round on"), *Name.ToString(), O.Level));
			});
		P.Action(TEXT("Give all cars but the buggy back"), [G] { if (UProfile* F = G()) F->ReturnCars(); });
		P.Action(TEXT("Start fresh, press twice"), [G, Me]
		{
			const double Now = FPlatformTime::Seconds();
			if (Now - Asked > 3.0) { Asked = Now; Me->Say(TEXT("Press Enter again to lose everything. The old file is kept"), 3.f); return; }
			Asked = -100;
			if (UProfile* F = G()) F->StartFresh();
			if (SMenuScreens* M = Menu(Me->World())) M->Open(EMenu::Title);
		}, [G] { const UProfile* F = G(); return FString::Printf(TEXT("%d rounds played"), F ? F->Rounds() : 0); });
		P.Action(TEXT("Back to the title"), [Me] { if (SMenuScreens* M = Menu(Me->World())) M->Open(EMenu::Title); });
		P.Action(TEXT("End this round: win"), [Me] { const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); if (C && C->GetRound() && !C->GetRound()->IsOver() && !C->Menu()->IsOpen()) { ARoundGame* R = C->GetRound(); R->SkipTo(R->WaveCount()); R->StartWave(); R->SkipQueue(); } });
		P.Action(TEXT("Win and stay for endless"), [Me] { const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); if (C && C->Menu()) C->Menu()->SkipToEndless(); });
		P.Action(TEXT("End this round: tank bursts"), [Me] { const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); if (C && C->GetRound() && !C->Menu()->IsOpen()) C->GetRound()->HurtTank(1000000.f, FVector::ZeroVector); });
	}, [](UWorld* W) { return Menu(W) != nullptr; });
}
