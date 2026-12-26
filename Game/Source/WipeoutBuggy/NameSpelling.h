#pragma once

#include "CoreMinimal.h"

/**
 * How the data spells a name.
 *
 * Unreal's names don't tell upper from lower case, and a packaged game shows a name the way it was written first, by anybody. A timer called "flood"
 * in code turned the path "Flood" of data/towers.csv into "flood" on the screen. The editor's game keeps both spellings, so pictures from it never show this.
 *
 * Every name a table is asked for is noted here the way the table spells it. To show a name, or to take it apart at its capital letters, ask Of() and not ToString().
 */
struct FSpelled
{
	/** The name this text stands for, with a note of how the data spells it. The first table to say a name wins. */
	static FName Note(const FString& Text);
	/** The way the data spells it. A name no table has comes the way ToString() gives it. */
	static FString Of(FName Name);
	/** Whether a table was asked for a name with exactly this spelling. */
	static bool IsNoted(const FString& Text);
	/** What a packaged game shows for this name where it isn't what the text says, or nothing where it is. Looks only, and adds no name. */
	static FString ShownAs(const FString& Text);
	/** Every noted name that a packaged game would show differently, as "Flood shows as flood". */
	static TArray<FString> Wrong();
	/** Writes those to the log, one NAME: line each, and says how many there were. */
	static int32 Report();
};
