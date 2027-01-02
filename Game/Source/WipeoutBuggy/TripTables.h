#pragma once

#include "GameData.h"
#include "Misc/FileHelper.h"
#include "Serialization/Csv/CsvParser.h"

// Optional modes stay independent of the tables which every normal round must have.
namespace TripTables
{
	struct FTripTable
	{
		TMap<FName, int32> Columns;
		TArray<FDataRow> Rows;
	};

	/** Every table that was read. The garage asks for them while it is drawn, so each file is opened only once. */
	inline TMap<FString, TSharedPtr<FTripTable>>& Kept() { static TMap<FString, TSharedPtr<FTripTable>> Tables; return Tables; }

	/** An edited table counts from the next trip on. */
	inline void Forget() { Kept().Reset(); }

	inline void Read(const TCHAR* File, TFunctionRef<void(const FDataRow&)> Visit)
	{
		const FString Path = FGameData::Folder() / File;
		TSharedPtr<FTripTable> Table = Kept().FindRef(Path); // a copy of the pointer, because a visitor may read another table
		if (!Table)
		{
			FString Text;
			if (!FFileHelper::LoadFileToString(Text, *Path)) return;
			const FCsvParser Csv(MoveTemp(Text));
			const auto& Rows = Csv.GetRows();
			if (Rows.Num() < 2) return;
			Table = MakeShared<FTripTable>();
			for (int32 i = 0; i < Rows[0].Num(); ++i) Table->Columns.Add(FName(Rows[0][i]), i);
			for (int32 i = 1; i < Rows.Num(); ++i)
			{
				if (Rows[i].Num() != Table->Columns.Num()) continue;
				FDataRow Row;
				Row.Columns = &Table->Columns;
				for (const TCHAR* C : Rows[i]) Row.Cells.Add(FString(C).TrimStartAndEnd());
				if (!Row.Cells[0].IsEmpty()) Table->Rows.Add(MoveTemp(Row));
			}
			Kept().Add(Path, Table);
		}
		for (const FDataRow& Row : Table->Rows) Visit(Row);
	}

	/** Every land of the trip, in the table's order. */
	inline TArray<FName> Lands()
	{
		TArray<FName> Out;
		Read(TEXT("trip_zones.csv"), [&Out](const FDataRow& R) { Out.Add(FName(*R.Cells[0])); });
		return Out;
	}
}
