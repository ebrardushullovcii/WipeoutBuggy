// The numbers, places and big events of the maps' tricks. What every column means is in docs/map-tricks.md.
#include "MapTables.h"
#include "GameData.h"
#include "Misc/FileHelper.h"
#include "RoadMap.h"
#include "Serialization/Csv/CsvParser.h"
#include "TuneMenu.h"

namespace
{
	struct FMapBook { TArray<FMapNumber> Numbers; TArray<FMapZone> Zones; TArray<FMapEventPlan> Events; };

	/** Calls Do for every line of a table. Do gets a function that reads a cell by the name of its column. */
	void ReadTable(const TCHAR* Table, TFunctionRef<void(TFunctionRef<FString(const TCHAR*)>)> Do)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / Table + TEXT(".csv")))) { UE_LOG(LogTemp, Error, TEXT("Map tricks: %s.csv is missing"), Table); return; }
		const FCsvParser Csv(MoveTemp(Text));
		const FCsvParser::FRows& Rows = Csv.GetRows();
		for (int32 i = 1; i < Rows.Num(); ++i)
		{
			if (Rows[i].Num() < 2) continue;
			Do([&](const TCHAR* Column)
			{
				const int32 C = Rows[0].IndexOfByPredicate([Column](const TCHAR* Head) { return FCString::Stricmp(Head, Column) == 0; });
				return Rows[i].IsValidIndex(C) ? FString(Rows[i][C]).TrimStartAndEnd() : FString();
			});
		}
	}

	FMapBook& Book()
	{
		static FMapBook B;
		static bool bRead = false;
		if (bRead) return B;
		bRead = true;
		const auto Num = [](const FString& S) { return FCString::Atof(*S); };
		ReadTable(TEXT("map_tricks"), [&](TFunctionRef<FString(const TCHAR*)> C)
		{
			FMapNumber& N = B.Numbers.AddDefaulted_GetRef();
			N.Map = FName(*C(TEXT("Map"))); N.Name = FName(*C(TEXT("Number"))); N.Line = C(TEXT("Line")); N.Unit = C(TEXT("Unit"));
			if (N.Unit == TEXT("None")) N.Unit.Reset();
			N.Value = N.Start = FCString::Atod(*C(TEXT("Value"))); N.Step = FCString::Atod(*C(TEXT("Step")));
			N.Least = FCString::Atod(*C(TEXT("Least"))); N.Most = FCString::Atod(*C(TEXT("Most"))); N.Digits = FCString::Atoi(*C(TEXT("Digits")));
		});
		ReadTable(TEXT("map_zones"), [&](TFunctionRef<FString(const TCHAR*)> C)
		{
			FMapZone& Z = B.Zones.AddDefaulted_GetRef();
			Z.Map = FName(*C(TEXT("Map"))); Z.Kind = FName(*C(TEXT("Kind"))); Z.Name = FName(*C(TEXT("Label")));
			Z.At = ToGame(Num(C(TEXT("X"))), Num(C(TEXT("Y"))));
			Z.To = ToGame(Num(C(TEXT("ToX"))), Num(C(TEXT("ToY"))));
			Z.Width = Num(C(TEXT("Width"))) * 100.f; Z.Road = FCString::Atoi(*C(TEXT("Road")));
			Z.From = Num(C(TEXT("FromM"))); Z.Until = Num(C(TEXT("ToM")));
		});
		ReadTable(TEXT("map_events"), [&](TFunctionRef<FString(const TCHAR*)> C)
		{
			// The storm tide and Redwater's Drop are in the same table. AMovingWater reads those.
			if (C(TEXT("Kind")) != TEXT("Show")) return;
			FMapEventPlan& E = B.Events.AddDefaulted_GetRef();
			E.Name = FName(*C(TEXT("Name"))); E.Map = FName(*C(TEXT("Map"))); E.Title = C(TEXT("Title")); E.Wave = FCString::Atoi(*C(TEXT("Wave")));
			E.Warning = FCString::Atoi(*C(TEXT("WarningWaves"))); E.Start = Num(C(TEXT("StartSecond"))); E.Seconds = Num(C(TEXT("Seconds")));
			E.EndlessEvery = FCString::Atoi(*C(TEXT("EndlessEvery"))); E.Chests = FCString::Atoi(*C(TEXT("Chests")));
		});
		return B;
	}
}

FMapNumber* FMapTables::Number(FName Map, FName Name)
{
	FMapNumber* N = Book().Numbers.FindByPredicate([&](const FMapNumber& X) { return X.Map == Map && X.Name == Name; });
	if (!N) UE_LOG(LogTemp, Error, TEXT("Map tricks: map_tricks.csv has no line %s for %s"), *Name.ToString(), *Map.ToString());
	return N;
}

TArray<const FMapZone*> FMapTables::Zones(FName Map, FName Kind)
{
	TArray<const FMapZone*> Out;
	for (const FMapZone& Z : Book().Zones) if (Z.Map == Map && Z.Kind == Kind) Out.Add(&Z);
	return Out;
}

const FMapZone* FMapTables::Zone(FName Map, FName Kind) { return Book().Zones.FindByPredicate([&](const FMapZone& Z) { return Z.Map == Map && Z.Kind == Kind; }); }
FMapEventPlan* FMapTables::Event(FName Map) { return Book().Events.FindByPredicate([&](const FMapEventPlan& E) { return E.Map == Map; }); }

void FMapTables::Lines(FTunePage& P, FName Map, std::initializer_list<const TCHAR*> Names)
{
	for (const TCHAR* Name : Names)
	{
		FMapNumber* N = Number(Map, FName(Name));
		if (!N) continue;
		const FName Key(*(Map.ToString() + Name));
		if (N->Unit == TEXT("switch")) P.Switch(*N->Line, Key, [N] { return N->Value > .5; }, [N](bool b) { N->Value = b ? 1. : 0.; }).Starts(N->Start).EveryCar();
		else P.Number(*N->Line, *N->Unit, Key, N->Step, N->Least, N->Most, N->Digits, [N] { return N->Value; }, [N](double V) { N->Value = V; }).Starts(N->Start).EveryCar();
	}
}
