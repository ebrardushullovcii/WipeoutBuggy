// F1 lines to hear single sounds right now, for the ones that are hard to come by while playing.
#include "Misc/PackageName.h"
#include "RoundGame.h"
#include "TowerTry.h"
#include "TunePanel.h"

namespace SoundTry
{
	struct FOne { const TCHAR* Label; FName Sound; };
	static const TArray<FOne>& Rare()
	{
		static const TArray<FOne> All = {
			{ TEXT("A weapon evolves"), "evolve" }, { TEXT("Pinball: jackpot"), "jackpot" },
			{ TEXT("Coast: the tide rises"), "tide_rises" }, { TEXT("Coast: the tide falls"), "tide_falls" },
			{ TEXT("Redwater: the flood comes"), "flood_rises" }, { TEXT("Redwater: the flood drains"), "flood_slurps" } };
		return All;
	}
	static int32 Which = 0;

	static FTunePageMaker Lines(TEXT("Sound"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Hear a rare sound now (Enter)"), NAME_None, [] { TArray<FString> Names; for (const FOne& O : Rare()) Names.Add(O.Label); return Names; }, [] { return Which; }, [](int32 I) { Which = I; }).Starts(0)
			.OnEnter([Me]
			{
				ARoundGame* R = TowerTry::Round(Me->World());
				if (!R || !Rare().IsValidIndex(Which)) return;
				const FName Sound = Rare()[Which].Sound;
				if (FPackageName::DoesPackageExist(TEXT("/Game/Art/Sound/") + Sound.ToString())) R->Noise2D(Sound); else Me->Say(TEXT("This one isn't imported yet"));
			});
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
