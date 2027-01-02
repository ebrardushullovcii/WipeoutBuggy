#pragma once

#include "CoreMinimal.h"

class SMenuScreens;

/**
 * Something that is new every day or every week, in any mode. The title's page "Today" shows all of them.
 * Whoever has one says so with one static line: static Today::FMake Mine({ "Races", 40, false, ... });
 * A mode tells Passport::DayDone itself when somebody has finished one.
 */
struct FTodayGame
{
	/** As in data/modes.csv, "Maps" for the usual game. */
	FName Mode;
	int32 Order = 0;
	bool bWeek = false;
	/** Whether it's there at all. Empty: always. */
	TFunction<bool()> Shown;
	TFunction<FString()> Picture, Title, What;
	/** How far somebody is, in a few words. */
	TFunction<FString()> Status;
	TFunction<bool()> Done;
	TFunction<void(SMenuScreens&)> Go;
};

namespace Today
{
	struct FMake { FMake(FTodayGame Game); };
	TArray<const FTodayGame*> List();
}
