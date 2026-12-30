// The player's settings own these values. F1 edits the same rows, including their reset values.
#include "GameSettings.h"
#include "TunePanel.h"

namespace PcComfortPage
{
	static FTunePageMaker Page(TEXT("PC comfort"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Group = ETuneGroup::Picture;
		for (const FName Key : { FName("fps"), FName("sync"), FName("calm"), FName("danger"), FName("level") })
		{
			const FSettingRow* R = FGameSettings::Get().Row(Key);
			const auto Index = [R](int32 V) { return R->Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; }); };
			P.Choice(R->Label, NAME_None, [R]
			{
				TArray<FString> Names;
				for (const auto& O : R->Options) Names.Add(O.Value);
				return Names;
			}, [Key, Index] { return Index(FGameSettings::Get().Num(Key)); }, [Key, R, Me](int32 I)
			{
				if (R->Options.IsValidIndex(I)) FGameSettings::Get().Set(Key, R->Options[I].Key, Me->World());
			}).Starts(Index(R->Default));
		}
		for (const FName Key : { FName("shake"), FName("hud") })
		{
			const FSettingRow* R = FGameSettings::Get().Row(Key);
			P.Number(R->Label, R->Unit, NAME_None, R->Step, R->Least, R->Most, 0,
				[Key] { return double(FGameSettings::Get().Num(Key)); },
				[Key, Me](double V) { FGameSettings::Get().Set(Key, FMath::RoundToInt(V), Me->World()); }).Starts(R->Default);
		}
	});
}
