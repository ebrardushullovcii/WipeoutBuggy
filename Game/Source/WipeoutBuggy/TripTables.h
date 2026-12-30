#pragma once

#include "GameData.h"
#include "Misc/FileHelper.h"
#include "Serialization/Csv/CsvParser.h"

// Optional modes stay independent of the tables which every normal round must have.
namespace TripTables
{
	inline void Read(const TCHAR* File, TFunctionRef<void(const FDataRow&)> Visit)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / File))) return;
		const FCsvParser Csv(MoveTemp(Text));
		const auto& Rows = Csv.GetRows();
		if (Rows.Num() < 2) return;
		TMap<FName, int32> Columns;
		for (int32 i = 0; i < Rows[0].Num(); ++i) Columns.Add(FName(Rows[0][i]), i);
		for (int32 i = 1; i < Rows.Num(); ++i)
		{
			if (Rows[i].Num() != Columns.Num()) continue;
			FDataRow Row;
			Row.Columns = &Columns;
			for (const TCHAR* C : Rows[i]) Row.Cells.Add(FString(C).TrimStartAndEnd());
			if (!Row.Cells[0].IsEmpty()) Visit(Row);
		}
	}
}
