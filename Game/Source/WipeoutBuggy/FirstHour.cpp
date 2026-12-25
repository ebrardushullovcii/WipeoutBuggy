// A gentler first hour for somebody new, and its page in the F1 menu. What it changes is in Profile.cpp and where the menu starts a round.
#include "FirstHour.h"
#include "GameData.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace
{
	float Said(const TCHAR* Name) { return FGameData::Get().Rule(Name); }
}

bool FFirstHour::On() { return AskedOn >= 0 ? AskedOn > 0 : Said(TEXT("FirstHour")) > .5f; }
int32 FFirstHour::MostPerRound() { return FMath::Clamp(AskedMost >= 0 ? AskedMost : FMath::RoundToInt(Said(TEXT("FirstHourMostPerRound"))), 1, 20); }
bool FFirstHour::RaceCounts() { return AskedRace >= 0 ? AskedRace > 0 : Said(TEXT("FirstHourRaceCounts")) > .5f; }
int32 FFirstHour::GiftRounds() { return FMath::Clamp(AskedGifts >= 0 ? AskedGifts : FMath::RoundToInt(Said(TEXT("FirstHourGiftRounds"))), 0, 20); }
int32 FFirstHour::ShortTries() { return FMath::Clamp(AskedTries >= 0 ? AskedTries : FMath::RoundToInt(Said(TEXT("FirstRoundTries"))), 1, 20); }
int32 FFirstHour::TipAfter() { return FMath::Clamp(AskedTipAfter >= 0 ? AskedTipAfter : FMath::RoundToInt(Said(TEXT("FirstHourEasyTipAfter"))), 0, 20); }
int32 FFirstHour::MostTips() { return FMath::Clamp(AskedTips >= 0 ? AskedTips : FMath::RoundToInt(Said(TEXT("FirstHourEasyTips"))), 0, 20); }
FString FFirstHour::TipText(FName Lost)
{
	const FGameData& D = FGameData::Get();
	const FDifficultyInfo* Easy = D.Difficulties.Find("Easy");
	const FDifficultyInfo* Was = D.Difficulties.Find(Lost);
	const float Share = Easy && Was && Was->EnemyCount > 0.f ? Easy->EnemyCount / Was->EnemyCount : 1.f;
	const TCHAR* Crowd = FMath::Abs(Share - .5f) <= .03f ? TEXT("half as many surfers") : Share < .5f ? TEXT("less than half as many surfers") : Share < .97f ? TEXT("fewer surfers") : TEXT("softer surfers");
	return FString::Printf(TEXT("Same map, %s. Come back any time."), Crowd);
}

namespace FirstHourPage
{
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
			return FString(F->ShortRoundDone() ? TEXT("new start, short round done") : TEXT("new start, short round still to come")) + (FFirstHour::On() ? TEXT("") : TEXT(", switched off"));
		});
		P.Action(TEXT("The next round is the short first one (Enter)"), [Me] { FFirstHour::bShortNext = !FFirstHour::bShortNext; Me->Say(FFirstHour::bShortNext ? TEXT("The next round you start from the menu has the five short waves. It pays, but brings no star") : TEXT("The next round is a usual one again"), 3.f); },
			[] { return FString(FFirstHour::bShortNext ? TEXT("yes") : TEXT("no")); });
		P.Action(TEXT("This round's waves"), [] {}, [Me]
		{
			const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr;
			const ARoundGame* R = C ? C->GetRound() : nullptr;
			return !R ? FString() : R->PlayedList() == FFirstHour::Waves() ? FString::Printf(TEXT("the short first round, %d waves"), R->WaveCount()) : FString::Printf(TEXT("the usual ones, %d waves"), R->WaveCount());
		});
		P.Number(TEXT("New towers and tower spots after one round, at most"), TEXT(""), "FirstHourMost", 1, 1, 8, 0, [] { return FFirstHour::MostPerRound(); }, [](double V) { FFirstHour::AskedMost = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourMostPerRound"))).EveryCar();
		P.Switch(TEXT("A race that opens is one of them"), "FirstHourRaceCounts", [] { return FFirstHour::RaceCounts(); }, [](bool b) { FFirstHour::AskedRace = b ? 1 : 0; }).Starts(Said(TEXT("FirstHourRaceCounts")) > .5f ? 1 : 0).EveryCar();
		P.Number(TEXT("First rounds that always bring something, also lost ones"), TEXT("rounds"), "FirstHourGifts", 1, 0, 6, 0, [] { return FFirstHour::GiftRounds(); }, [](double V) { FFirstHour::AskedGifts = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourGiftRounds"))).EveryCar();
		P.Number(TEXT("The short first round comes until it's won, at most"), TEXT("times"), "FirstRoundTries", 1, 1, 6, 0, [] { return FFirstHour::ShortTries(); }, [](double V) { FFirstHour::AskedTries = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstRoundTries"))).EveryCar();
		P.Number(TEXT("The tip about Easy comes after rounds lost in a row (0 is never)"), TEXT("rounds"), "FirstHourEasyTipAfter", 1, 0, 6, 0, [] { return FFirstHour::TipAfter(); }, [](double V) { FFirstHour::AskedTipAfter = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourEasyTipAfter"))).EveryCar();
		P.Number(TEXT("The tip about Easy comes in one save, at most"), TEXT("times"), "FirstHourEasyTips", 1, 0, 6, 0, [] { return FFirstHour::MostTips(); }, [](double V) { FFirstHour::AskedTips = FMath::RoundToInt(V); }).Starts(Said(TEXT("FirstHourEasyTips"))).EveryCar();
		P.Action(TEXT("The next lost round shows the tip about Easy (Enter)"), [Me] { FFirstHour::bTipNext = !FFirstHour::bTipNext; Me->Say(FFirstHour::bTipNext ? TEXT("Lose a round on Medium or Hard, and the page after it offers Easy") : TEXT("The tip comes by its rules again"), 3.f); },
			[G]
			{
				const UProfile* F = G();
				return FString(FFirstHour::bTipNext ? TEXT("yes") : TEXT("no")) + (F && F->IsNewStart() ? FString::Printf(TEXT(", this save has seen it %d times"), F->EasyTipsSeen()) : FString());
			});
	});
}
