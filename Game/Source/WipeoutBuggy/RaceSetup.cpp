#include "RaceSetup.h"
#include "CarModels.h"
#include "GameData.h"
#include "NameSpelling.h"
#include "RaceData.h"
#include "RaceFeel.h"

const TArray<FRaceRuleRow>& FRaceRuleRow::All()
{
	static const TArray<FRaceRuleRow> Rows = []
	{
		TArray<FRaceRuleRow> Out;
		for (const FDataRow& R : FGameData::Get().Table("race_modes").Rows)
		{
			FRaceRuleRow& X = Out.AddDefaulted_GetRef();
			X.Name = R.Name("Name"); X.Title = R.Text("DisplayName"); X.Line = R.Text("Line"); X.Items = R.Name("Items");
			X.Health = R.Num("Health"); X.Fight = R.Num("Fight"); X.Pace = R.Num("Pace"); X.Tank = R.Num("Tank"); X.OutSeconds = R.Num("OutSeconds"); X.OutFirst = R.Num("OutFirst"); X.Rivals = R.Int("Rivals");
		}
		return Out;
	}();
	return Rows;
}

const FRaceRuleRow& FRaceRuleRow::Of(FName Name)
{
	static const FRaceRuleRow Usual;
	const FRaceRuleRow* R = All().FindByPredicate([Name](const FRaceRuleRow& X) { return X.Name == Name; });
	return R ? *R : Usual;
}

const TArray<FRaceClassRow>& FRaceClassRow::All()
{
	static const TArray<FRaceClassRow> Rows = []
	{
		TArray<FRaceClassRow> Out;
		for (const FDataRow& R : FGameData::Get().Table("race_classes").Rows)
		{
			FRaceClassRow& X = Out.AddDefaulted_GetRef();
			X.Name = R.Name("Name"); X.Title = R.Text("DisplayName"); X.Line = R.Text("Line"); X.Pace = R.Num("Pace"); X.Fight = R.Num("Fight"); X.Prize = R.Num("Prize");
		}
		return Out;
	}();
	return Rows;
}

const FRaceClassRow& FRaceClassRow::Of(FName Name)
{
	static const FRaceClassRow Usual;
	const FRaceClassRow* R = All().FindByPredicate([Name](const FRaceClassRow& X) { return X.Name == Name; });
	return R ? *R : Usual;
}

FString FRaceSetup::Level() const { return FRaceData::Get().Track(Course).LevelOf(bLong && FRaceFeel::bFast && FRaceFeel::HasLong(Course)); }

FString FRaceSetup::ToText() const
{
	const auto Word = [](FName N) { return N.IsNone() ? FString(TEXT("Any")) : N.ToString(); };
	return FString::Printf(TEXT("WB%d-%s-%s-%d-%s-%d-%s-%s-%s-%s"), Version, *Word(Course), bLong ? TEXT("L") : TEXT("S"), Rivals, *Word(Rival), Seed, *Word(Rule), *Word(Class), *Word(FixedCar), bFullCar ? TEXT("F") : TEXT("O"));
}

bool FRaceSetup::FromText(const FString& Text, FRaceSetup& Out)
{
	TArray<FString> P;
	Text.TrimStartAndEnd().ParseIntoArray(P, TEXT("-"));
	// A seed is never negative in a code, so nothing in it holds a dash of its own.
	if (P.Num() != 10 || !P[0].StartsWith(TEXT("WB")) || FCString::Atoi(*P[0].Mid(2)) != Newest || !P[3].IsNumeric() || !P[5].IsNumeric()) return false;
	if ((P[2] != TEXT("L") && P[2] != TEXT("S")) || (P[9] != TEXT("F") && P[9] != TEXT("O"))) return false;
	const auto Name = [](const FString& S) { return S == TEXT("Any") ? FName() : FName(*S); };
	FRaceSetup S;
	S.Course = Name(P[1]); S.bLong = P[2] == TEXT("L"); S.Rivals = FCString::Atoi(*P[3]); S.Rival = Name(P[4]); S.Seed = FCString::Atoi(*P[5]); S.Rule = Name(P[6]); S.Class = Name(P[7]); S.FixedCar = Name(P[8]); S.bFullCar = P[9] == TEXT("F");
	const FRaceData& D = FRaceData::Get();
	const bool bKnown = D.Tracks.ContainsByPredicate([&](const FRaceTrackRow& T) { return T.Name == S.Course; })
		&& FRaceRuleRow::All().ContainsByPredicate([&](const FRaceRuleRow& R) { return R.Name == S.Rule; })
		&& FRaceClassRow::All().ContainsByPredicate([&](const FRaceClassRow& R) { return R.Name == S.Class; })
		&& (S.Rival.IsNone() || D.Rivals.ContainsByPredicate([&](const FRaceRivalRow& R) { return R.Name == S.Rival; }))
		&& (S.FixedCar.IsNone() || FCarModel::Ready().Contains(S.FixedCar))
		&& S.Rivals >= 0 && S.Rivals <= D.Rivals.Num() && S.Seed >= 0;
	if (bKnown) Out = S;
	return bKnown;
}
