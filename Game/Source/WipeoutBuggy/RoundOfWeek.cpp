#include "RoundOfWeek.h"
#include "GameData.h"
#include "Misc/DateTime.h"
#include "Passport.h"
#include "RoundController.h"
#include "MenuScreens.h"
#include "RoundGame.h"
#include "Trophies.h"
#include "TunePanel.h"

int32 RoundOfWeek::Week() { return int32((FDateTime::Now().ToUnixTimestamp() / 86400 + 3) / 7) + Later; }

FMenuPick RoundOfWeek::Pick(int32 Which)
{
	// Only the number of the week and the game's own lists go in, never what somebody has.
	FRandomStream Dice(Passport::Stir(Which < 0 ? Week() : Which));
	const auto From = [&Dice](const TCHAR* Table, const TCHAR* Kind, FName Usual)
	{
		TArray<FName> All;
		for (const FDataRow& R : FGameData::Get().Table(Table).Rows) if (const FName N(*R.Cells[0]); UProfile::InGame(Kind, N)) All.Add(N);
		return All.Num() ? All[Dice.RandRange(0, All.Num() - 1)] : Usual;
	};
	FMenuPick P;
	P.Map = From(TEXT("maps"), TEXT("Map"), P.Map);
	P.Car = From(TEXT("cars"), TEXT("Car"), P.Car);
	P.Driver = From(TEXT("drivers"), TEXT("Driver"), P.Driver);
	// One that reaches flyers and one that shoots are always there. The rest is luck.
	TArray<FName> Left = FGameData::Get().TowerOrder.FilterByPredicate([](FName T) { return UProfile::InGame("Tower", T); });
	const int32 Most = FMath::Min(6, UProfile::MostTowerSpots());
	for (const FName Sure : { FName("WaterCannon"), FName("LightningTower") }) if (Left.Remove(Sure)) P.Towers.Add(Sure);
	while (P.Towers.Num() < Most && Left.Num()) { const int32 i = Dice.RandRange(0, Left.Num() - 1); P.Towers.Add(Left[i]); Left.RemoveAt(i); }
	return P;
}

int32 RoundOfWeek::WeekOf(const ARoundGame& Round)
{
	if (!Round.HasSetup() || Round.bQuiet || Round.FromMoment()) return -1;
	const FRoundSetup& S = Round.GetSetup();
	for (const TPair<FName, int32>& L : S.Levels) if (L.Value) return -1;
	// One that began before Sunday's midnight still counts for its own week.
	for (const int32 W : { Week(), Week() - 1 })
		if (const FMenuPick P = Pick(W); S.Map == P.Map && S.Difficulty == P.Difficulty && S.Car == P.Car && S.Driver == P.Driver && S.Towers == P.Towers) return W;
	return -1;
}
bool RoundOfWeek::Is(const ARoundGame& Round) { return WeekOf(Round) >= 0; }

bool RoundOfWeek::Done() { return FTrophies::Get().BestOf("WeekWon") >= Week(); }
int32 RoundOfWeek::BestWave() { const double B = FTrophies::Get().BestOf("WeekWave"); return int32(B / 1000.) == Week() ? int32(B) % 1000 : 0; }
int32 RoundOfWeek::Won() { return FMath::RoundToInt(FTrophies::Get().Counted("WeeksWon")); }

void RoundOfWeek::Ended(const ARoundGame& Round, const FRoundResult& How)
{
	const int32 Its = Later ? -1 : WeekOf(Round);
	if (Its < 0) return;
	FTrophies& Mine = FTrophies::Get();
	Mine.Best("WeekWave", Its * 1000. + FMath::Clamp(How.Cleared, 0, 999));
	if (!How.bWon || Mine.BestOf("WeekWon") >= Its || Mine.IsSpoiled()) return;
	Mine.Best("WeekWon", Its);
	Mine.Add("WeeksWon", 1.);
	Passport::DayDone("Wipeout");
	Mine.Keep();
}

static FTunePageMaker WeekTune(TEXT("Round of the week"), 53, [](FTunePage& P, UTunePanel& Panel)
{
	using namespace RoundOfWeek;
	UTunePanel* Me = &Panel;
	P.Group = ETuneGroup::Rounds;
	P.Number(TEXT("Weeks from now (then it doesn't count)"), TEXT(""), NAME_None, 1, 0, 60, 0, [] { return Later; }, [](double V) { Later = FMath::RoundToInt(V); }).Starts(0).EveryCar().Looks();
	P.Action(TEXT("Start it"), [Me]
	{
		const ARoundController* C = Me->GetWorld() ? Cast<ARoundController>(Me->GetWorld()->GetFirstPlayerController()) : nullptr;
		if (C && C->Menu() && C->Menu()->Current() == EMenu::Title) C->Menu()->StartWeek(); else Me->Say(TEXT("Go to the title first"));
	}, [] { const FMenuPick W = Pick(); return FString::Printf(TEXT("%s with %s in the %s"), *W.Map.ToString(), *W.Driver.ToString(), *W.Car.ToString()); });
	P.Action(TEXT("Its towers"), [] {}, [] { FString All; for (const FName T : Pick().Towers) { const FDataRow* Row = FGameData::Get().Table("towers").Find(T); All += (All.IsEmpty() ? TEXT("") : TEXT(", ")) + (Row ? Row->Text("DisplayName") : T.ToString()); } return All; }).Looks();
	P.Action(TEXT("This week so far"), [] {}, [] { return Done() ? FString(TEXT("won")) : BestWave() ? FString::Printf(TEXT("%d waves"), BestWave()) : FString(TEXT("not tried yet")); }).Looks();
});
