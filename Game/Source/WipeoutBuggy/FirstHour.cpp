// A gentler first hour for somebody new, and its page in the F1 menu. What it changes is in Profile.cpp and where the menu starts a round.
#include "FirstHour.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "Newcomers.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "Tutorial.h"

namespace
{
	float Said(const TCHAR* Name) { return FGameData::Get().Rule(Name); }
}

bool FFirstHour::On() { return AskedOn >= 0 ? AskedOn > 0 : Said(TEXT("FirstHour")) > .5f; }
int32 FFirstHour::MostPerRound() { return FMath::Clamp(AskedMost >= 0 ? AskedMost : FMath::RoundToInt(Said(TEXT("FirstHourMostPerRound"))), 1, 20); }
bool FFirstHour::RaceCounts() { return AskedRace >= 0 ? AskedRace > 0 : Said(TEXT("FirstHourRaceCounts")) > .5f; }
int32 FFirstHour::GiftRounds() { return FMath::Clamp(AskedGifts >= 0 ? AskedGifts : FMath::RoundToInt(Said(TEXT("FirstHourGiftRounds"))), 0, 20); }
int32 FFirstHour::StartPoints() { return FMath::Clamp(AskedPoints >= 0 ? AskedPoints : FMath::RoundToInt(Said(TEXT("FirstHourPoints"))), 0, 100000); }
int32 FFirstHour::TipAfter() { return FMath::Clamp(AskedTipAfter >= 0 ? AskedTipAfter : FMath::RoundToInt(Said(TEXT("FirstHourEasyTipAfter"))), 0, 20); }
int32 FFirstHour::MostTips() { return FMath::Clamp(AskedTips >= 0 ? AskedTips : FMath::RoundToInt(Said(TEXT("FirstHourEasyTips"))), 0, 20); }
FString FFirstHour::TipText() { return TEXT("Too hard? On Easy, surfers are fewer and much weaker."); }

bool FFirstHour::FinishTip() { return AskedFinish >= 0 ? AskedFinish > 0 : Said(TEXT("FinishTip")) > .5f; }
FString FFirstHour::FinishText() { return TEXT("Finish one weapon first. That wins more rounds than several weak ones."); }

namespace FirstHourPage
{
	static const FName Levels[] = { "Easy", "Medium", "Hard" };

	static FTunePageMaker Page(TEXT("First hour"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return UProfile::Get(Me->World()); };
		P.Switch(TEXT("A gentler first hour, for saves that start empty"), "FirstHour", [] { return FFirstHour::On(); }, [](bool b) { FFirstHour::AskedOn = b ? 1 : 0; }).Starts(Said(TEXT("FirstHour")) > .5f ? 1 : 0).EveryCar();
		P.Action(TEXT("This save"), [G, Me]
		{
			const UProfile* F = G();
			Me->Say(!F ? FString(TEXT("No save here")) : F->IsNewStart() ? FString(TEXT("It started empty with the switch on, so it gets the gentler start")) : FString(TEXT("It plays as always. Only a save that is empty while the switch is on changes")), 3.f);
		}, [G]
		{
			const UProfile* F = G();
			if (!F) return FString();
			if (!F->IsNewStart()) return FString(TEXT("as always"));
			return FString(!F->OwesStart() ? TEXT("new start, has its first points") : F->OffersTutorial() ? TEXT("new start, Play offers the tutorial") : TEXT("new start, its first points still to come")) + (FFirstHour::On() ? TEXT("") : TEXT(", switched off"));
		});
		P.Action(TEXT("Play the tutorial now, from any menu (Enter)"), [Me]
		{
			const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr;
			SMenuScreens* M = C ? C->Menu() : nullptr;
			// Not over a round that is running: it would be gone without a question.
			if (M && M->IsOpen() && M->Current() != EMenu::Pause) M->StartTutorial(); else Me->Say(TEXT("Go to the main menu first"), 3.f);
		}, [] { return FString::Printf(TEXT("%d waves"), FTutorial::Waves()); });
		P.Switch(TEXT("Try the first win's garage and map choices on tutorial replays"), "PreviewTutorialWin", [] { return FFirstHour::bPreviewTutorialWin; }, [](bool b) { FFirstHour::bPreviewTutorialWin = b; }).Starts(0).EveryCar();
		P.Action(TEXT("Play on the title offers the tutorial once more, on any save (Enter)"), [Me] { FFirstHour::bOfferNext = !FFirstHour::bOfferNext; Me->Say(FFirstHour::bOfferNext ? TEXT("Press Play on the title") : TEXT("It's offered by its own rule again"), 3.f); },
			[] { return FString(FFirstHour::bOfferNext ? TEXT("yes") : TEXT("no")); });
		P.Number(TEXT("Garage points a new save gets once, for the tutorial or for skipping it"), TEXT(""), "FirstHourPoints", 10, 0, 2000, 0, [] { return FFirstHour::StartPoints(); }, [](double V) { FFirstHour::AskedPoints = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourPoints"))).EveryCar();
		P.Choice(TEXT("Difficulty this save proposes for the next map. A new save starts with Medium"), NAME_None, [] { TArray<FString> Names; for (const FName L : Levels) Names.Add(FGameData::Get().LevelName(L)); return Names; },
			[G] { const UProfile* F = G(); return FMath::Max(MakeArrayView(Levels).Find(F ? F->Loadout().Difficulty : FName("Medium")), 0); },
			[G](int32 I) { if (UProfile* F = G()) { FMenuPick To = F->Loadout(); To.Difficulty = Levels[FMath::Clamp(I, 0, 2)]; F->Choose(To); } }).Careful();
		P.Switch(TEXT("Tips while driving in the tutorial"), "TutorialTips", [] { return FTutorial::bTips; }, [](bool b) { FTutorial::bTips = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Show the next of those tips now, in any round (Enter)"), [Me] { FTutorial::ShowNext(); Me->Say(TEXT("It's at the bottom for eight seconds, while you drive"), 3.f); });
		P.Action(TEXT("This round's waves"), [] {}, [Me]
		{
			const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr;
			const ARoundGame* R = C ? C->GetRound() : nullptr;
			return !R ? FString() : FTutorial::Is(R) ? FString::Printf(TEXT("the tutorial, %d waves"), R->WaveCount()) : FString::Printf(TEXT("the usual ones, %d waves"), R->WaveCount());
		});
		P.Number(TEXT("New towers and tower spots after one round, at most"), TEXT(""), "FirstHourMost", 1, 1, 8, 0, [] { return FFirstHour::MostPerRound(); }, [](double V) { FFirstHour::AskedMost = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourMostPerRound"))).EveryCar();
		P.Switch(TEXT("A race that opens is one of them"), "FirstHourRaceCounts", [] { return FFirstHour::RaceCounts(); }, [](bool b) { FFirstHour::AskedRace = b ? 1 : 0; }).Starts(Said(TEXT("FirstHourRaceCounts")) > .5f ? 1 : 0).EveryCar();
		P.Number(TEXT("First rounds that always bring something, also lost ones"), TEXT("rounds"), "FirstHourGifts", 1, 0, 6, 0, [] { return FFirstHour::GiftRounds(); }, [](double V) { FFirstHour::AskedGifts = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourGiftRounds"))).EveryCar();
		P.Number(TEXT("The tip about Easy comes after rounds lost in a row (0 is never)"), TEXT("rounds"), "FirstHourEasyTipAfter", 1, 0, 6, 0, [] { return FFirstHour::TipAfter(); }, [](double V) { FFirstHour::AskedTipAfter = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourEasyTipAfter"))).EveryCar();
		P.Number(TEXT("The tip about Easy comes in one save, at most"), TEXT("times"), "FirstHourEasyTips", 1, 0, 6, 0, [] { return FFirstHour::MostTips(); }, [](double V) { FFirstHour::AskedTips = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourEasyTips"))).EveryCar();
		P.Action(TEXT("The next lost round shows the tip about Easy (Enter)"), [Me] { FFirstHour::bTipNext = !FFirstHour::bTipNext; Me->Say(FFirstHour::bTipNext ? TEXT("Lose a round on Medium or Hard, and the page after it offers Easy") : TEXT("The tip comes by its rules again"), 3.f); },
			[G]
			{
				const UProfile* F = G();
				return FString(FFirstHour::bTipNext ? TEXT("yes") : TEXT("no")) + (F && F->IsNewStart() ? FString::Printf(TEXT(", this save has seen it %d times"), F->EasyTipsSeen()) : FString());
			});
		P.Switch(TEXT("After a loss with several weak weapons: finish one first, once in a save that never won"), "FinishTip", [] { return FFirstHour::FinishTip(); }, [](bool b) { FFirstHour::AskedFinish = b ? 1 : 0; }).Starts(Said(TEXT("FinishTip")) > .5f ? 1 : 0).EveryCar();
		P.Action(TEXT("The next loss like that shows it, on any save (Enter)"), [Me] { FFirstHour::bFinishNext = !FFirstHour::bFinishNext; Me->Say(FFirstHour::bFinishNext ? TEXT("Lose a round with three or more weapons and none near the top, and the page after it says so") : TEXT("The tip comes by its own rules"), 3.f); },
			[G] { const UProfile* F = G(); return FString(FFirstHour::bFinishNext ? TEXT("yes") : TEXT("no")) + (F && F->HasSeenFinishTip() ? TEXT(", this save has seen it") : TEXT("")); });
		// What the save has seen is kept, so a switched off line comes back where it was. These count for every save.
		P.Switch(TEXT("A line about each enemy the first time he comes"), "NewEnemyLines", [] { return FNewcomers::bLines; }, [](bool b) { FNewcomers::bLines = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Show the next of those lines now (Enter)"), [] { FNewcomers::ShowNext(); }, [] { return FString::Printf(TEXT("this save has met %d"), FNewcomers::HowManyMet()); });
		P.Switch(TEXT("The lightning link says whose it is, at its first wire"), "NewWeaponLine", [] { return FNewcomers::bWeapons; }, [](bool b) { FNewcomers::bWeapons = b; }).Starts(1).EveryCar();
		P.Action(TEXT("It says so again at its next wire (Enter)"), [Me] { FNewcomers::bWeaponNext = !FNewcomers::bWeaponNext; Me->Say(FNewcomers::bWeaponNext ? TEXT("Drive near a tower with the lightning link") : TEXT("Only the first time again"), 3.f); }, [] { return FString(FNewcomers::bWeaponNext ? TEXT("yes") : FNewcomers::KnowsWeapon("LightningLink") ? TEXT("this save has seen it") : TEXT("still to come")); });
		P.Switch(TEXT("The first chests' arrows say \"Chest\""), "ChestWord", [] { return FNewcomers::bChests; }, [](bool b) { FNewcomers::bChests = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Preview first chest and weapon merge wording on any save"), "PreviewFirstCards", [] { return FNewcomers::bPreviewCards; }, [](bool b) { FNewcomers::bPreviewCards = b; }).Starts(0).EveryCar();
		P.Switch(TEXT("Without a hat, the garage says how to win one"), "HatHint", [] { return FNewcomers::bHats; }, [](bool b) { FNewcomers::bHats = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Start over with the enemies and chests this save has seen (Enter)"), [Me] { FNewcomers::ForgetAll(); Me->Say(TEXT("Every line comes once more"), 3.f); });
		P.Number(TEXT("The result takes a press after, also for everybody else"), TEXT("s"), "ResultWait", .05, .5, 3, 2, [] { return SMenuScreens::ResultWait; }, [](double V) { SMenuScreens::ResultWait = V; }).Starts(.95).EveryCar();
	});
}
