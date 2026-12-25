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
float FFirstHour::FirstCarShare() { const float S = AskedShare >= 0.f ? AskedShare : Said(TEXT("FirstCarShare")); return S > 0.f ? FMath::Min(S, 1.f) : 1.f; }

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
		P.Number(TEXT("The first car you buy costs"), TEXT("% of its price"), "FirstCarShare", 5, 10, 100, 0, [] { return FFirstHour::FirstCarShare() * 100.; }, [](double V) { FFirstHour::AskedShare = (float)(V / 100.); }).Starts(Said(TEXT("FirstCarShare")) > 0.f ? Said(TEXT("FirstCarShare")) * 100. : 100.).EveryCar();
	});
}
