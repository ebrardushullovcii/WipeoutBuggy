// One honest line per upgrade path: the rows of data/path_lines.csv and the F1 page "Path lines". See PathLines.h.
#include "PathLines.h"
#include "GameData.h"
#include "NameSpelling.h"
#include "TunePanel.h"

FString FPathLines::DisplayName(FName Path)
{
	FString Out;
	for (const TCHAR C : FSpelled::Of(Path))
	{
		if (Out.Len() && FChar::IsUpper(C)) { Out += TEXT(' '); Out += FChar::ToLower(C); }
		else Out += C;
	}
	return Out;
}

FString FPathLines::Of(FName Tower, FName Path)
{
	const FDataRow* R = FGameData::Get().Table("path_lines").Find(FName(*(Tower.ToString() + TEXT("_") + Path.ToString())));
	return R ? R->Text("Line") : FString();
}

namespace PathLinesPage
{
	static FTunePageMaker Page(TEXT("Path lines"), 46, [](FTunePage& P, UTunePanel&)
	{
		P.Switch(TEXT("A line beside each upgrade path that says what it is for"), "PathLines", [] { return FPathLines::bOn; }, [](bool b) { FPathLines::bOn = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How large these lines are"), TEXT("px"), "PathLinesSize", 1, 20, 30, 0, [] { return double(FPathLines::Size); }, [](double V) { FPathLines::Size = float(V); }).Starts(28).EveryCar();
		// The table, one tower at a time, so the words can be read here without opening a tower.
		static int32 Shown = 0;
		P.Action(TEXT("What the table says, next path (Enter)"), [] { ++Shown; }, []
		{
			const FDataTableFile& T = FGameData::Get().Table("path_lines");
			if (!T.Rows.Num()) return FString(TEXT("data/path_lines.csv is empty"));
			const FDataRow& R = T.Rows[Shown % T.Rows.Num()];
			const FTowerInfo* I = FGameData::Get().Tower(R.Name("Tower"));
			return FString::Printf(TEXT("%s, %s: %s"), I ? *I->DisplayName : *R.Text("Tower"), *R.Text("Path"), *R.Text("Line"));
		});
	});
}
