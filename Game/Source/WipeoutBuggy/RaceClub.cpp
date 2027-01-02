#include "RaceClub.h"
#include "Barefoot.h"
#include "CarModels.h"
#include "Dom/JsonObject.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "Misc/DateTime.h"
#include "Misc/Parse.h"
#include "Passport.h"
#include "Profile.h"
#include "RaceData.h"
#include "RaceFeel.h"

namespace
{
	const FName You = "You";
	TSharedPtr<FJsonObject> Part(const UProfile& P, const TCHAR* Name)
	{
		const TSharedPtr<FJsonObject>* Is = nullptr;
		const TSharedPtr<FJsonObject> Club = P.Club();
		return Club && Club->TryGetObjectField(Name, Is) ? *Is : nullptr;
	}
	TSharedRef<FJsonObject> Make(UProfile& P, const TCHAR* Name)
	{
		if (const TSharedPtr<FJsonObject> Is = Part(P, Name)) return Is.ToSharedRef();
		const TSharedRef<FJsonObject> New = MakeShared<FJsonObject>();
		P.Club()->SetObjectField(Name, New);
		return New;
	}
	bool Has(const FRaceCupRow& C, FName Course) { return C.Legs.ContainsByPredicate([Course](const FRaceCupRow::FLeg& L) { return L.Course == Course; }); }
	void Add(UProfile& P, const TCHAR* Key, int32 More = 1) { FRaceClub::SetMark(P, Key, FRaceClub::Mark(P, Key) + More); }
}

// ---------------------------------------------------------------- the tables

const TArray<FRaceCupRow>& FRaceCupRow::All()
{
	static const TArray<FRaceCupRow> Rows = []
	{
		TArray<FRaceCupRow> Out;
		for (const FDataRow& R : FGameData::Get().Table("race_cups").Rows)
		{
			FRaceCupRow& C = Out.AddDefaulted_GetRef();
			C.Name = R.Name("Name"); C.Title = R.Text("DisplayName"); C.Line = R.Text("Line"); C.Again = R.Int("Again");
			if (!R.Text("Needs").IsEmpty()) C.Needs = R.Name("Needs");
			C.Prize[1] = R.Int("Gold"); C.Prize[2] = R.Int("Silver"); C.Prize[3] = R.Int("Bronze");
			TArray<FString> Races; R.Text("Races").ParseIntoArray(Races, TEXT(" "));
			for (const FString& Race : Races)
			{
				FString Course = Race, Rule = TEXT("Classic");
				Race.Split(TEXT(":"), &Course, &Rule);
				C.Legs.Add({ FName(*Course), FName(*Rule) });
			}
		}
		return Out;
	}();
	return Rows;
}
const FRaceCupRow* FRaceCupRow::Of(FName Name) { return All().FindByPredicate([Name](const FRaceCupRow& C) { return C.Name == Name; }); }

const TArray<FRaceDuelRow>& FRaceDuelRow::All()
{
	static const TArray<FRaceDuelRow> Rows = []
	{
		TArray<FRaceDuelRow> Out;
		for (const FDataRow& R : FGameData::Get().Table("race_duels").Rows) Out.Add({ R.Name("Name"), R.Name("Course"), R.Name("Class"), R.Int("Stake"), R.Text("Dare"), R.Text("Won") });
		return Out;
	}();
	return Rows;
}
const FRaceDuelRow* FRaceDuelRow::Of(FName Rival) { return All().FindByPredicate([Rival](const FRaceDuelRow& D) { return D.Rival == Rival; }); }

const TArray<FRaceRankRow>& FRaceRankRow::All()
{
	static const TArray<FRaceRankRow> Rows = []
	{
		TArray<FRaceRankRow> Out;
		for (const FDataRow& R : FGameData::Get().Table("race_ranks").Rows) Out.Add({ R.Text("DisplayName"), R.Text("Line"), R.Int("Stamps"), R.Int("Prize") });
		return Out;
	}();
	return Rows;
}

// ---------------------------------------------------------------- the card

int32 FRaceClub::Mark(const UProfile& P, const FString& Key) { return FMath::RoundToInt(Number(P, TEXT("marks"), Key)); }
void FRaceClub::SetMark(UProfile& P, const FString& Key, int32 To) { SetNumber(P, TEXT("marks"), Key, To); }

float FRaceClub::Number(const UProfile& P, const TCHAR* Of, const FString& Key)
{
	const TSharedPtr<FJsonObject> O = Part(P, Of);
	double V = 0.;
	return O && O->TryGetNumberField(Key, V) && FMath::IsFinite(V) ? float(FMath::Clamp(V, 0., 1.e8)) : 0.f;
}
void FRaceClub::SetNumber(UProfile& P, const TCHAR* Of, const FString& Key, double To) { Make(P, Of)->SetNumberField(Key, To); }

static FString CupKey(FName Cup, FName Class) { return TEXT("cup.") + Cup.ToString() + TEXT(".") + Class.ToString(); }

int32 FRaceClub::Trophy(const UProfile& P, FName Cup, FName Class)
{
	if (!Class.IsNone()) return Mark(P, CupKey(Cup, Class));
	int32 Best = 0;
	for (const FRaceClassRow& C : FRaceClassRow::All()) Best = FMath::Max(Best, Mark(P, CupKey(Cup, C.Name)));
	return Best;
}
int32 FRaceClub::Medal(const UProfile& P, FName Course) { return Mark(P, TEXT("medal.") + Course.ToString()); }

/** A cup's best trophy, and one more stamp for gold in the hardest class. Every medal, and every rival beaten alone. */
int32 FRaceClub::Stamps(const UProfile& P)
{
	int32 Sum = 0;
	for (const FRaceCupRow& C : FRaceCupRow::All()) Sum += Trophy(P, C.Name) + (Trophy(P, C.Name, FRaceClassRow::All().Last().Name) == 3 ? 1 : 0);
	for (const FRaceTrackRow& T : FRaceData::Get().Tracks) Sum += Medal(P, T.Name);
	for (const FRaceDuelRow& D : FRaceDuelRow::All()) Sum += HasBeaten(P, D.Rival) ? 1 : 0;
	return Sum;
}
int32 FRaceClub::MostStamps() { return FRaceCupRow::All().Num() * 4 + FRaceData::Get().Tracks.Num() * 3 + FRaceDuelRow::All().Num(); }

int32 FRaceClub::RankOf(int32 Stamps)
{
	int32 Is = 0;
	for (int32 i = 0; i < FRaceRankRow::All().Num(); ++i) if (Stamps >= FRaceRankRow::All()[i].Stamps) Is = i;
	return Is;
}

void FRaceClub::PayRank(UProfile& P, FRaceClubPay& Pay)
{
	const int32 Is = RankOf(Stamps(P));
	for (int32 i = Mark(P, TEXT("rank")) + 1; i <= Is; ++i)
	{
		const FRaceRankRow& R = FRaceRankRow::All()[i];
		SetMark(P, TEXT("rank"), i);
		P.Earn(R.Prize);
		Pay.Points += R.Prize;
		Pay.Lines.Add({ TEXT("Promoted to ") + R.Title, R.Prize });
	}
}

// ---------------------------------------------------------------- what is open

bool FRaceClub::IsCupOpen(const UProfile& P, const FRaceCupRow& C)
{
	if (bAllOpen || C.Needs.IsNone() || Trophy(P, C.Name) || Trophy(P, C.Needs)) return true;
	// Whoever has won on all of its courses already doesn't have to start small.
	return !C.Legs.ContainsByPredicate([&](const FRaceCupRow::FLeg& L) { return !P.HasWonRace(L.Course); });
}

bool FRaceClub::IsDuelOpen(const UProfile& P, int32 Row)
{
	const TArray<FRaceDuelRow>& All = FRaceDuelRow::All();
	return All.IsValidIndex(Row) && (bAllOpen || Row == 0 || HasBeaten(P, All[Row - 1].Rival) || HasBeaten(P, All[Row].Rival));
}

bool FRaceClub::IsCourseOpen(const UProfile& P, FName Course)
{
	const FRaceTrackRow& T = FRaceData::Get().Track(Course);
	return bAllOpen || Course == FRaceData::Get().Tracks[0].Name || Mark(P, TEXT("seen.") + Course.ToString()) || P.Owns("Map", T.OpensMap) || P.HasWonRace(Course);
}

// ---------------------------------------------------------------- cups

bool FRaceCupRun::IsOver() const { const FRaceCupRow* C = FRaceCupRow::Of(Cup); return !C || Done >= C->Legs.Num(); }

FRaceCupRun FRaceClub::Run(const UProfile& P)
{
	FRaceCupRun Run;
	const TSharedPtr<FJsonObject> O = Part(P, TEXT("cup"));
	FString Name, Class;
	if (!O || !O->TryGetStringField(TEXT("name"), Name) || !O->TryGetStringField(TEXT("class"), Class)) return Run;
	const FRaceCupRow* Cup = FRaceCupRow::Of(*Name);
	const TSharedPtr<FJsonObject>* Places = nullptr;
	if (!Cup || !O->TryGetObjectField(TEXT("places"), Places)) return Run;
	double Done = 0., Again = 0.;
	O->TryGetNumberField(TEXT("done"), Done); O->TryGetNumberField(TEXT("again"), Again);
	Run.Done = FMath::Clamp(FMath::RoundToInt(Done), 0, Cup->Legs.Num());
	Run.Again = FMath::Clamp(FMath::RoundToInt(Again), 0, 9);
	TArray<FName> Everybody = { You };
	for (const FRaceRivalRow& R : FRaceData::Get().Rivals) Everybody.Add(R.Name);
	for (const FName Who : Everybody)
	{
		TArray<int32>& Theirs = Run.Places.Add(Who);
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		if ((*Places)->TryGetArrayField(Who.ToString(), List)) for (const TSharedPtr<FJsonValue>& V : *List) Theirs.Add(FMath::Clamp(V.IsValid() ? FMath::RoundToInt(V->AsNumber()) : 8, 1, 8));
		// A file with a race missing counts it as the last place, so no cup ever gets stuck on it.
		while (Theirs.Num() < Run.Done) Theirs.Add(8);
		Theirs.SetNum(Run.Done);
	}
	Run.Cup = Cup->Name; Run.Class = FRaceClassRow::Of(*Class).Name;
	return Run;
}

void FRaceClub::KeepRun(UProfile& P, const FRaceCupRun& Run)
{
	if (!Run.IsOn()) { P.Club()->RemoveField(TEXT("cup")); return; }
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>(), Places = MakeShared<FJsonObject>();
	O->SetStringField(TEXT("name"), Run.Cup.ToString()); O->SetStringField(TEXT("class"), Run.Class.ToString());
	O->SetNumberField(TEXT("done"), Run.Done); O->SetNumberField(TEXT("again"), Run.Again);
	for (const TPair<FName, TArray<int32>>& X : Run.Places)
	{
		TArray<TSharedPtr<FJsonValue>> List;
		for (const int32 Place : X.Value) List.Add(MakeShared<FJsonValueNumber>(Place));
		Places->SetArrayField(X.Key.ToString(), List);
	}
	O->SetObjectField(TEXT("places"), Places);
	P.Club()->SetObjectField(TEXT("cup"), O);
}

void FRaceClub::BeginCup(UProfile& P, FName Cup, FName Class)
{
	FRaceCupRun Run;
	Run.Cup = Cup; Run.Class = Class; Run.Again = MostAgain;
	SetMark(P, TEXT("shoes"), 0);
	KeepRun(P, Run);
	P.Keep();
}
void FRaceClub::DropCup(UProfile& P) { KeepRun(P, FRaceCupRun()); P.Keep(); }

/** Close at the top, so one bad race doesn't end a cup, and winning is still worth it. */
int32 FRaceClub::PointsFor(int32 Place) { static const int32 For[] = { 0, 10, 8, 6, 5, 4, 3, 2, 1 }; return For[FMath::Clamp(Place, 1, 8)]; }

TArray<FRaceStanding> FRaceClub::Standings(const FRaceCupRun& Run, int32 Races)
{
	TArray<FRaceStanding> Out;
	const int32 Count = Races < 0 ? Run.Done : FMath::Min(Races, Run.Done);
	// The player first and then the rivals as they stand in their table, so the order at the start is always the same.
	TArray<FName> Everybody = { You };
	for (const FRaceRivalRow& R : FRaceData::Get().Rivals) Everybody.Add(R.Name);
	for (const FName Who : Everybody)
	{
		FRaceStanding& S = Out.Add_GetRef({ Who });
		const TArray<int32>* Places = Run.Places.Find(Who);
		for (int32 i = 0; i < Count; ++i) { S.Last = Places && Places->IsValidIndex(i) ? (*Places)[i] : 8; S.Points += PointsFor(S.Last); }
	}
	// Equal points: whoever did better in the last race.
	Out.StableSort([](const FRaceStanding& A, const FRaceStanding& B) { return A.Points != B.Points ? A.Points > B.Points : A.Last < B.Last; });
	return Out;
}
int32 FRaceClub::PlaceIn(const FRaceCupRun& Run) { return Standings(Run).IndexOfByPredicate([](const FRaceStanding& S) { return S.Who == You; }) + 1; }

FRaceClub::FStart FRaceClub::CupRace(const FRaceCupRun& Run)
{
	FStart S;
	const FRaceCupRow* C = FRaceCupRow::Of(Run.Cup);
	if (!C || !C->Legs.IsValidIndex(Run.Done)) return S;
	S.For = ERaceFor::Cup; S.Name = C->Name;
	S.Setup.Course = C->Legs[Run.Done].Course; S.Setup.Rule = C->Legs[Run.Done].Rule; S.Setup.Class = Run.Class;
	return S;
}

void FRaceClub::LeaveRace(UProfile& P, const TArray<FName>& Order)
{
	FRaceCupRun Cup = Run(P);
	if (!Cup.IsOn() || Cup.IsOver()) return;
	if (Cup.Again > 0) --Cup.Again;
	else
	{
		int32 Place = 0;
		for (const FName Who : Order) if (Who != You) Cup.Places.FindOrAdd(Who).Add(++Place);
		Cup.Places.FindOrAdd(You).Add(Place + 1);
		++Cup.Done;
		if (bShoes) SetMark(P, TEXT("shoes"), 1);
	}
	KeepRun(P, Cup);
	P.Keep();
}

bool FRaceClub::DriveAgain(UProfile& P, bool bFinished)
{
	FRaceCupRun Cup = Run(P);
	if (!Cup.IsOn() || Cup.Again <= 0 || (bFinished && Cup.Done <= 0)) return false;
	--Cup.Again;
	if (bFinished) { --Cup.Done; for (TPair<FName, TArray<int32>>& X : Cup.Places) if (X.Value.Num()) X.Value.Pop(); }
	KeepRun(P, Cup);
	P.Keep();
	return true;
}

TOptional<FRaceClub::FPrize> FRaceClub::TakePrize(UProfile& P)
{
	const FRaceCupRun Cup = Run(P);
	const FRaceCupRow* C = FRaceCupRow::Of(Cup.Cup);
	if (!C || !Cup.IsOver()) return {};
	FPrize Out;
	Out.Cup = C->Name; Out.Class = Cup.Class; Out.Table = Standings(Cup); Out.Place = PlaceIn(Cup);
	Out.Trophy = FMath::Max(4 - Out.Place, 0);
	const float Times = FRaceClassRow::Of(Cup.Class).Prize;
	const int32 Had = Trophy(P, C->Name, Cup.Class);
	const auto Worth = [&](int32 Trophy) { return Trophy > 0 ? FMath::RoundToInt(C->Prize[4 - Trophy] * Times) : 0; };
	// A better trophy pays what it's worth more than the old one. So nobody gets more by being bad first.
	if (Out.Trophy > Had) { Out.bBetter = true; Out.Points = Worth(Out.Trophy) - Worth(Had); SetMark(P, CupKey(C->Name, Cup.Class), Out.Trophy); Add(P, TEXT("count.trophies")); }
	else if (Out.Trophy == 3) Out.Points = FMath::RoundToInt(C->Again * Times);
	if (Out.Place == 1 && Cup.Class != "Beach" && !Mark(P, TEXT("shoes"))) Barefoot::Win("Races", C->Name);
	P.Earn(Out.Points);
	FRaceClubPay Rank; PayRank(P, Rank);
	Out.Points += Rank.Points;
	Add(P, TEXT("count.cups"));
	KeepRun(P, FRaceCupRun());
	P.Keep();
	return Out;
}

// ---------------------------------------------------------------- the other races

FRaceClub::FStart FRaceClub::TrialRace(FName Course)
{
	FStart S;
	S.For = ERaceFor::Trial; S.Name = Course;
	S.Setup.Course = Course; S.Setup.Rule = "AgainstTheClock"; S.Setup.Rivals = 0; S.Setup.bFullCar = true;
	return S;
}

FRaceClub::FStart FRaceClub::Asked()
{
	FString Text, What, Of;
	FStart S;
	if (!FParse::Value(FCommandLine::Get(), TEXT("RaceClub="), Text)) return S;
	if (!Text.Split(TEXT(":"), &What, &Of)) { if (FRaceSetup::FromText(Text, S.Setup)) { S.For = ERaceFor::Free; S.Name = S.Setup.Course; } return S; }
	if (What == TEXT("Trial")) return TrialRace(*Of);
	if (const FRaceDuelRow* D = What == TEXT("Duel") ? FRaceDuelRow::Of(*Of) : nullptr) return DuelRace(*D);
	return S;
}

FName FRaceClub::TrialRecord(FName Course) { return FRaceFeel::RecordOf(Course); }

float FRaceClub::MedalSeconds(FName Course, int32 Medal)
{
	const FDataRow* R = FGameData::Get().Table("race_medals").Find(Course);
	if (!R || Medal < 1 || Medal > 3 || !FRaceFeel::FastFor(Course)) return 0.f; // the shorter versions have no medals
	static const float Times[] = { 0.f, 1.16f, 1.07f, 1.f };
	return FMath::RoundToFloat(R->Num("GoldLong") * Times[Medal] * MedalTime);
}

FRaceClub::FStart FRaceClub::DuelRace(const FRaceDuelRow& D)
{
	FStart S;
	S.For = ERaceFor::Duel; S.Name = D.Rival;
	S.Setup.Course = D.Course; S.Setup.Class = D.Class; S.Setup.Rule = "Duel"; S.Setup.Rivals = 1; S.Setup.Rival = D.Rival;
	return S;
}

int32 FRaceClub::Today() { return int32(FDateTime::Now().ToUnixTimestamp() / 86400); }

FRaceClub::FStart FRaceClub::DailyRace(int32 Day)
{
	FStart S;
	S.For = ERaceFor::Daily; S.Name = "Daily";
	const TArray<FRaceTrackRow>& Tracks = FRaceData::Get().Tracks;
	TArray<FName> Rules, Cars;
	for (const FRaceRuleRow& R : FRaceRuleRow::All()) if (R.Rivals == 7) Rules.Add(R.Name);
	for (const FDataRow& R : FGameData::Get().Table("cars").Rows) if (!FGameData::Get().Table("secret_cars").Find(R.Name("Name")) && FCarModel::Ready().Contains(R.Name("Name"))) Cars.Add(R.Name("Name"));
	const int32 Week = Day / 7;
	// No two days in a row have the same course, rules or car, and the three drift apart from week to week.
	S.Setup.Course = Tracks[(Day * 3 + Week) % Tracks.Num()].Name;
	S.Setup.Rule = Rules[(Day * 2 + Week * 3) % Rules.Num()];
	S.Setup.FixedCar = Cars.Num() ? Cars[(Day * 4 + Week) % Cars.Num()] : FName();
	S.Setup.bFullCar = true;
	S.Setup.Seed = Day;
	return S;
}

// ---------------------------------------------------------------- afterwards

FRaceClubPay FRaceClub::Settle(UProfile& P, const FStart& Of, const TArray<FName>& Order, bool bFinished, float Seconds, FName Record)
{
	FRaceClubPay Pay;
	const int32 Place = Order.Find(You) + 1;
	const bool bWon = bFinished && Place == 1;
	const auto Give = [&](const FString& Text, int32 Points) { P.Earn(Points); Pay.Points += Points; Pay.Lines.Add({ Text, Points }); };
	SetMark(P, TEXT("seen.") + Of.Setup.Course.ToString(), 1);
	Add(P, TEXT("count.races"));
	if (Of.Setup.Rivals > 0 && bWon) Add(P, TEXT("count.wins"));
	switch (Of.For)
	{
	case ERaceFor::Cup:
	{
		FRaceCupRun Cup = Run(P);
		if (!Cup.IsOn() || Cup.IsOver() || Cup.Cup != Of.Name) break;
		for (int32 i = 0; i < Order.Num(); ++i) Cup.Places.FindOrAdd(Order[i]).Add(i + 1);
		++Cup.Done;
		if (bShoes) SetMark(P, TEXT("shoes"), 1);
		KeepRun(P, Cup);
		Pay.Lines.Add({ FRaceCupRow::Of(Cup.Cup)->Title, 0, FString::Printf(TEXT("+%d"), PointsFor(Place)) });
		break;
	}
	case ERaceFor::Trial:
	{
		if (!bFinished) break;
		const FString Key = Record.ToString();
		if (const float Best = Number(P, TEXT("trials"), Key); Best <= 0.f || Seconds < Best) SetNumber(P, TEXT("trials"), Key, Seconds);
		int32 Medal = 0;
		for (int32 M = 1; M <= 3; ++M) if (const float Most = MedalSeconds(Of.Setup.Course, M); Most > 0.f && Seconds <= Most) Medal = M;
		static const int32 Worth[] = { 0, 40, 90, 160 };
		if (const int32 Had = FRaceClub::Medal(P, Of.Setup.Course); Medal > Had)
		{
			SetMark(P, TEXT("medal.") + Of.Setup.Course.ToString(), Medal);
			Give(FString(MedalWord(Medal)) + TEXT(" medal"), Worth[Medal] - Worth[Had]);
		}
		break;
	}
	case ERaceFor::Duel:
		if (bWon && !HasBeaten(P, Of.Name))
		{
			SetMark(P, TEXT("duel.") + Of.Name.ToString(), 1);
			if (const FRaceDuelRow* D = FRaceDuelRow::Of(Of.Name)) Give(TEXT("You beat ") + Of.Name.ToString() + TEXT(" alone"), D->Stake);
		}
		break;
	case ERaceFor::Daily:
	{
		// The day it was made for, even when it's past midnight by now. An old one from F1 pays nothing.
		if (!bFinished || FMath::Abs(Of.Setup.Seed - Today()) > 1) break;
		const bool bFirst = Mark(P, TEXT("daily.day")) != Of.Setup.Seed;
		if (bFirst) { SetMark(P, TEXT("daily.day"), Of.Setup.Seed); SetMark(P, TEXT("daily.place"), Place); SetNumber(P, TEXT("marks"), TEXT("daily.time"), Seconds); Add(P, TEXT("count.days")); Passport::DayDone("Races"); Give(TEXT("Race of the day"), 60); }
		else
		{
			SetMark(P, TEXT("daily.place"), FMath::Min(Mark(P, TEXT("daily.place")), Place));
			SetNumber(P, TEXT("marks"), TEXT("daily.time"), FMath::Min(Number(P, TEXT("marks"), TEXT("daily.time")), Seconds));
		}
		if (bWon && Mark(P, TEXT("daily.won")) != Of.Setup.Seed) { SetMark(P, TEXT("daily.won"), Of.Setup.Seed); Give(TEXT("And you won it"), 60); }
		break;
	}
	default: break;
	}
	PayRank(P, Pay);
	return Pay;
}

// ---------------------------------------------------------------- words

FString FRaceClub::TitleOf(const FStart& S)
{
	switch (S.For)
	{
	case ERaceFor::Cup: { const FRaceCupRow* C = FRaceCupRow::Of(S.Name); return C ? C->Title : FString(); }
	case ERaceFor::Trial: return TEXT("Time trial");
	case ERaceFor::Duel: return TEXT("You against ") + S.Name.ToString();
	case ERaceFor::Daily: return TEXT("Race of the day");
	case ERaceFor::Free: return S.Setup.Rules().Title;
	default: return FString();
	}
}
FString FRaceClub::ClockText(float T) { T = FMath::RoundToFloat(T * 10.f) / 10.f; return FString::Printf(TEXT("%d:%04.1f"), (int32)T / 60, FMath::Fmod(T, 60.f)); }
const TCHAR* FRaceClub::MedalWord(int32 Medal) { static const TCHAR* Words[] = { TEXT("No"), TEXT("Bronze"), TEXT("Silver"), TEXT("Gold") }; return Words[FMath::Clamp(Medal, 0, 3)]; }
