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
		// Everything that changes the real save goes through this one.
		const auto Real = [G] { UProfile* F = G(); if (F) F->KeepCopy(); return F; };
		P.Number(TEXT("Garage points"), TEXT(""), NAME_None, 100, 0, 100000, 0, [G] { const UProfile* F = G(); return F ? F->Points() : 0; }, [Real](double V) { if (UProfile* F = Real()) F->SetPoints(FMath::RoundToInt(V)); }).Careful();
		P.Action(TEXT("Best time for your last map and difficulty"), [G, Me]
		{
			if (const UProfile* F = G()) Me->Say(F->Loadout().Map.ToString() + TEXT(" / ") + F->Loadout().Difficulty.ToString());
		}, [G]
		{
			const UProfile* F = G();
			const float Time = F ? F->BestSeconds(F->Loadout().Map, F->Loadout().Difficulty) : 0.f;
			return Time > 0.f ? FString::Printf(TEXT("%.3f seconds"), Time) : FString(TEXT("No time yet"));
		});
		P.Action(TEXT("5,000 points"), [Real] { if (UProfile* F = Real()) F->SetPoints(F->Points() + 5000); });
		P.Action(TEXT("Unlock everything"), [Real, Me] { if (UProfile* F = Real()) { F->UnlockEverything(); Me->Say(TEXT("Everything is unlocked. What isn't in the game yet still says so")); } });
		P.Number(TEXT("Stars"), *FString::Printf(TEXT("of %d"), UProfile::MostStars()), NAME_None, 1, 0, UProfile::MostStars(), 0, [G] { const UProfile* F = G(); return F ? F->Stars() : 0; }, [Real](double V) { if (UProfile* F = Real()) F->SetStars(FMath::RoundToInt(V)); }).Careful();
		P.Number(TEXT("Stars on a map for its race"), TEXT(""), "StarsForRace", 1, 1, 4, 0, [] { return UProfile::StarsForRace(); }, [](double V) { UProfile::RaceStars = FMath::RoundToInt(V); }).Starts(FGameData::Get().Rule("StarsForRace"));
		P.Switch(TEXT("Every race is open from the start"), "AllRaces", [] { return UProfile::bAllRaces; }, [](bool b) { UProfile::bAllRaces = b; }).Starts(0).EveryCar();
		P.Choice(TEXT("Win Sunbreak Cay (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("Easy"), TEXT("Medium"), TEXT("Hard") }; }, [] { return Hard; }, [](int32 I) { Hard = I; })
			.OnEnter([Real, Me] { if (UProfile* F = Real()) { F->WinMap("Coast", Difficulties[Hard]); Me->Say(TEXT("Won, without a single surfer")); } });
		P.Choice(TEXT("One garage level (Enter)"), NAME_None, [] { TArray<FString> L; for (const FName N : UProfile::Parts()) L.Add(N.ToString()); return L; }, [] { return Part; }, [](int32 I) { Part = I; })
			.OnEnter([Real, Me]
			{
				UProfile* F = Real();
				if (!F) return;
				const FName Car = F->Loadout().Car, Name = UProfile::Parts()[Part];
				const FGarageOffer O = F->Offer(Car, Name);
				if (!O.Level) { Me->Say(TEXT("That part is finished")); return; }
				F->SetPoints(F->Points() + O.Cost);
				F->Buy(Car, Name);
				Me->Say(FString::Printf(TEXT("%s %d. It counts from the next round on"), *Name.ToString(), O.Level));
			});
		P.Action(TEXT("Forget your first super weapons and merged towers, so they pay again"), [Real] { if (UProfile* F = Real()) F->ForgetStickers(); }, [G] { const UProfile* F = G(); return FString::Printf(TEXT("you've had %d"), F ? F->Stickers() : 0); });
		P.Action(TEXT("Give all cars but the buggy back"), [Real] { if (UProfile* F = Real()) F->ReturnCars(); });
		P.Action(TEXT("Start fresh, press twice"), [G, Me]
		{
			const double Now = FPlatformTime::Seconds();
			if (Now - Asked > 3.0) { Asked = Now; Me->Say(TEXT("Press Enter again to lose everything. The old file is kept"), 3.f); return; }
			Asked = -100;
			if (UProfile* F = G()) F->StartFresh();
			if (SMenuScreens* M = Menu(Me->World())) M->Open(EMenu::Title);
		}, [G] { const UProfile* F = G(); return FString::Printf(TEXT("%d rounds played"), F ? F->Rounds() : 0); });
		P.Action(TEXT("Back to the title"), [Me] { if (SMenuScreens* M = Menu(Me->World())) M->Open(EMenu::Title); });
		P.Action(TEXT("Sir Floats: try a tiny hit"), [Me]
		{
			const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController());
			ARoundGame* R = C ? C->GetRound() : nullptr;
			if (!R || R->bQuiet || R->IsOver() || R->ActingDriver() != "SirFloats") { Me->Say(TEXT("Start a round with Sir Floats first")); return; }
			const float Before = R->CarHealth();
			R->HurtCar(.1f);
			Me->Say(R->CarHealth() < Before ? TEXT("The car took the hit") : TEXT("The car lost no health"));
		}, [Me]
		{
			const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController());
			const ARoundGame* R = C ? C->GetRound() : nullptr;
			return R && !R->bQuiet ? FString::Printf(TEXT("%.2f health, %d flips"), R->CarHealth(), R->News.TricksLanded) : FString();
		});
		P.Action(TEXT("End this round: win"), [Me] { const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); if (C && C->GetRound() && !C->GetRound()->IsOver() && !C->Menu()->IsOpen()) { ARoundGame* R = C->GetRound(); R->SetBuilding(false); R->SkipTo(R->WaveCount()); R->StartWave(); R->SkipQueue(); } });
		P.Action(TEXT("Win and stay for endless"), [Me] { const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); if (C && C->Menu()) C->Menu()->SkipToEndless(); });
		P.Action(TEXT("End this round: tank bursts"), [Me] { const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); if (C && C->GetRound() && !C->Menu()->IsOpen()) C->GetRound()->HurtTank(1000000.f, FVector::ZeroVector); });
	}, [](UWorld* W) { return Menu(W) != nullptr; });
}
