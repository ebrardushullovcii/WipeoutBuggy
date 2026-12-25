#pragma once

#include "CoreMinimal.h"

class UWorld;
struct FKeyEvent;

/**
 * F3: something is wrong, annoying or great. Keeps a picture, the last 15 seconds in numbers and the moment itself, asks for a few words, and puts it all into one folder:
 * %LOCALAPPDATA%\WipeoutBuggy\Saved\Problems. Game/Tools/problems.py lists them, docs/play-log.md explains them. Nothing is ever sent anywhere.
 */
class FProblems
{
public:
	/** Keys come here before the F1 menu and the game. While somebody is typing, all of them are for the text. */
	static bool Key(UWorld* World, const FKeyEvent& E);
	/** Every frame, also while the world stands still. */
	static void Tick(UWorld* World, float Real);
	/** Writes one down right now and returns its folder. */
	static FString Report(UWorld* World, const FString& Kind, const FString& Words);
	/** Goes back to a kept moment: one from here, or a file somebody put into Saved\Moments. Opens its map first if it has to. */
	static bool GoTo(UWorld* World, const FString& File, FString& Why);

	// ---- for the F1 menu
	static inline bool bAsks = true;
	static void Press(UWorld* World);
	/** All moments to go back to, the newest first, and what to call them. */
	static const TArray<TPair<FString, FString>>& Moments();
	static void LookAgain() { bOld = true; }

	/** How smoothly the last minute ran, in words. */
	static FString LastMinute();
	/** Version, map, wave and so on, as they were at most a second ago. For the crash file. */
	static inline TCHAR Where[512] = {};

private:
	static void Show(UWorld* World);
	static void Finish(UWorld* World, bool bWords);
	static inline bool bOld = true;
};
