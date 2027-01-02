#include "GameModes.h"
#include "Fingers.h"
#include "TripTables.h"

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
	for (const FModeInfo& M : All())
	{
		// Survival can't be played with fingers yet, not even Back works there: no door to it on a touch screen.
		if (M.Name == "RoadTrip" && Fingers::Has()) continue;
		if (M.bReady && GameModesList::Starters().Contains(M.Name)) Out.Add(&M);
	}
	return Out;
}

bool FGameModes::Start(UWorld* World, FName Mode)
{
	const FStart* How = GameModesList::Starters().Find(Mode);
	return World && Find(Mode) && How && *How && (*How)(World);
}
