// The race club's page in the F1 menu. See RaceClub.h.
#include "MenuScreens.h"
#include "Profile.h"
#include "RaceClub.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "TuneMenu.h"
#include "TunePanel.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	UProfile* Mine(UTunePanel* Me) { return Me->World() ? UProfile::Get(Me->World()) : nullptr; }
	FRaceSetup Try;
	void Open(UTunePanel* Me, const FRaceStart& Race)
	{
		if (!Me->World() || !SMenuScreens::IsRaceThere(Race.Setup.Course)) return;
		FRaceClub::Next = Race;
		UGameplayStatics::OpenLevel(Me->World(), FName(*Race.Setup.Level()));
	}
	template <class T> TArray<FString> Titles(const TArray<T>& Rows) { TArray<FString> Out; for (const T& R : Rows) Out.Add(R.Title); return Out; }
	template <class T> int32 Find(const TArray<T>& Rows, FName Name) { return FMath::Max(Rows.IndexOfByPredicate([Name](const T& R) { return R.Name == Name; }), 0); }

	static FTunePageMaker Page(TEXT("Race club"), 37, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Everything is open: cups, duels, courses"), "RaceClubOpen", [] { return FRaceClub::bAllOpen; }, [](bool b) { FRaceClub::bAllOpen = b; }).Starts(0).EveryCar();
		P.Switch(TEXT("Ghost of your best time trial"), "RaceClubGhost", [] { return FRaceClub::bGhost; }, [](bool b) { FRaceClub::bGhost = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How fast the rivals are at the club"), TEXT("%"), "RaceClubPace", 1, 80, 120, 0, [] { return FRaceClub::ClassPace * 100.; }, [](double V) { FRaceClub::ClassPace = float(V / 100.); }).Starts(100).EveryCar();
		P.Number(TEXT("Times for the medals"), TEXT("%"), "RaceClubMedals", 1, 80, 150, 0, [] { return FRaceClub::MedalTime * 100.; }, [](double V) { FRaceClub::MedalTime = float(V / 100.); }).Starts(100).EveryCar();
		P.Number(TEXT("Second tries in a new cup"), TEXT(""), "RaceClubTries", 1, 0, 9, 0, [] { return double(FRaceClub::MostAgain); }, [](double V) { FRaceClub::MostAgain = FMath::RoundToInt(V); }).Starts(2).EveryCar();
		P.Number(TEXT("Race of the day: days from today"), TEXT(""), "RaceClubDay", 1, -30, 30, 0, [] { return double(FRaceClub::DayOff); }, [](double V) { FRaceClub::DayOff = FMath::RoundToInt(V); }).Starts(0).EveryCar();
		P.Switch(TEXT("The welcome comes at the next visit"), NAME_None, [Me] { const UProfile* Who = Mine(Me); return Who && !FRaceClub::Mark(*Who, TEXT("met")); }, [Me](bool b) { if (UProfile* Who = Mine(Me)) { FRaceClub::SetMark(*Who, TEXT("met"), b ? 0 : 1); Who->Keep(); } });
		P.Choice(TEXT("Try a race: course"), NAME_None, [] { return Titles(FRaceData::Get().Tracks); }, [] { return Find(FRaceData::Get().Tracks, Try.Course); }, [](int32 I) { Try.Course = FRaceData::Get().Tracks[I].Name; });
		P.Choice(TEXT("Try a race: rules"), NAME_None, [] { return Titles(FRaceRuleRow::All()); }, [] { return Find(FRaceRuleRow::All(), Try.Rule); }, [](int32 I) { Try.Rule = FRaceRuleRow::All()[I].Name; Try.Rivals = Try.Rules().Rivals; });
		P.Choice(TEXT("Try a race: rivals"), NAME_None, [] { return Titles(FRaceClassRow::All()); }, [] { return Find(FRaceClassRow::All(), Try.Class); }, [](int32 I) { Try.Class = FRaceClassRow::All()[I].Name; });
		P.Action(TEXT("Try a race: go"), [Me] { FRaceStart S; S.For = ERaceFor::Free; S.Name = Try.Course; S.Setup = Try; Open(Me, S); });
		P.Action(TEXT("Win the rest of the cup that waits"), [Me]
		{
			UProfile* Who = Mine(Me);
			if (!Who) return;
			FRaceCupRun Run = FRaceClub::Run(*Who);
			const FRaceCupRow* Cup = FRaceCupRow::Of(Run.Cup);
			if (!Cup) return;
			for (; Run.Done < Cup->Legs.Num(); ++Run.Done) { int32 Place = 0; Run.Places.FindOrAdd("You").Add(++Place); for (const FRaceRivalRow& R : FRaceData::Get().Rivals) Run.Places.FindOrAdd(R.Name).Add(++Place); }
			FRaceClub::KeepRun(*Who, Run);
			Who->Keep();
		}, [Me]
		{
			const UProfile* Who = Mine(Me);
			const FRaceCupRun Run = Who ? FRaceClub::Run(*Who) : FRaceCupRun();
			const FRaceCupRow* Cup = FRaceCupRow::Of(Run.Cup);
			return Cup ? FString::Printf(TEXT("%s, %d of %d driven"), *Cup->Title, Run.Done, Cup->Legs.Num()) : FString(TEXT("no cup waits"));
		}).Careful();
	});
}
