#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/**
 * One zip on the desktop that a friend can send by themselves: what F3 kept, the round so far, the last crashes and which computer it was.
 * Folder paths, the Windows user name and the computer's name are taken out of every text in it. Crash dumps (.dmp) never go in, because they hold a piece of the computer's memory.
 * Nothing is ever sent anywhere. docs/play-log.md explains it, and "python harness/harness.py problemzip" tests it.
 */
class FProblemZip
{
public:
	/** F3 also makes a zip. On by itself only in the copy that Game/Tools/make_zip.py packed for friends. For the F1 menu. */
	static bool& On();

	/** What goes in. Whatever is empty or missing is left out. */
	struct FParts
	{
		FString Problem;        // the folder F3 made
		FString Round;          // that round's file in Runs
		FString Settings;       // Settings.json
		FString Log;            // the game's log. A Shipping build has none
		FString Crashes;        // the folder with ShippingCrash_*.txt and Unreal's own crash folders
		FString Computer;       // see Facts
		TArray<FString> People; // how the person is called on this computer
		FString Machine;        // how the computer is called
	};
	static bool Make(const FParts& Parts, const FString& File);

	/** All of it for one of F3's folders, onto the desktop. Gives back the file, or nothing if it couldn't be written. bElsewhere: the desktop didn't work, so it's in Saved/Reports. */
	static FString ForFriend(const FString& Problem, bool& bElsewhere);

	/** Without folder paths, and without the names. In game data (bData) a short name could just as well be a tower or a driver, so there only paths and long computer names go. */
	static FString Clean(const FString& Text, const FParts& Who, bool bData);
	/** Processor, memory, graphics card and driver, Windows, screen and quality. No names and no numbers that belong to one computer only. */
	static FString Facts();
	static FString Desktop();
};
