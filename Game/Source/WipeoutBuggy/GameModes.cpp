#include "GameModes.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace GameModesList
{
	/** Filled before the game starts, by the static lines of the modes. So it has to exist when the first of them asks. */
	static TMap<FName, FGameModes::FStart>& Starters() { static TMap<FName, FGameModes::FStart> S; return S; }

	static TArray<FModeInfo> Read()
	{
		TArray<FModeInfo> Out;
		TripTables::Read(TEXT("modes.csv"), [&](const FDataRow& Row)
		{
			Out.Add(FModeInfo{ Row.Name("Name"), Row.Text("Title"), Row.Text("Line"), Row.Name("Level"), Row.Flag("Ready") });
		});
		return Out;
	}

	static FTunePageMaker Page(TEXT("Game modes"), 43, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Rounds;
		P.Switch(TEXT("The menu also shows game modes that aren't finished"), "ShowUnfinishedModes", [] { return FGameModes::bShowUnfinished; }, [](bool b) { FGameModes::bShowUnfinished = b; }).Starts(0).EveryCar();
	});
}

FGameModes::FStarter::FStarter(FName Mode, FStart Start) { GameModesList::Starters().Add(Mode, MoveTemp(Start)); }

const TArray<FModeInfo>& FGameModes::All()
{
	static const TArray<FModeInfo> Modes = GameModesList::Read();
	return Modes;
}

const FModeInfo* FGameModes::Find(FName Mode) { return All().FindByPredicate([Mode](const FModeInfo& M) { return M.Name == Mode; }); }

TArray<const FModeInfo*> FGameModes::Shown()
{
	TArray<const FModeInfo*> Out;
	for (const FModeInfo& M : All()) if ((M.bReady || bShowUnfinished) && GameModesList::Starters().Contains(M.Name)) Out.Add(&M);
	return Out;
}

bool FGameModes::Start(UWorld* World, FName Mode)
{
	const FStart* How = GameModesList::Starters().Find(Mode);
	return World && Find(Mode) && How && *How && (*How)(World);
}
