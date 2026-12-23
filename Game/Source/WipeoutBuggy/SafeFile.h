#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/**
 * A small JSON file that survives a crash, a full disk and a broken file. It lives outside the game's folder, so a new version never touches it.
 * Every save is written beside the old file, read back, and only then swapped in. The one before it stays as "previous", and three older ones
 * from other days stay as well. A broken file is set aside and never thrown away.
 */
class FSafeFile
{
public:
	enum class EFound : uint8 { Nothing, Good, Backup, Lost };

	/** In memory only, tests can play without touching the player's files. */
	FSafeFile(const FString& InName, bool bInMemory) : Name(InName), bMemory(bInMemory) {}

	TSharedRef<FJsonObject> Load(EFound& Found);
	bool Save(const TSharedRef<FJsonObject>& Root);
	/** Keeps today's file under another name for good, before something like a fresh start. */
	void SetAside(const TCHAR* Why) const;

	/** %LOCALAPPDATA%\WipeoutBuggy\Saved, or -ProfileDir=. */
	static FString Folder();
	/** True when this run must not read or write what belongs to the player. */
	static bool IsTest();
	/** For tests: every try to write fails, like on a full disk. */
	static inline bool bPretendFull = false;

private:
	FString Path(const TCHAR* Extra = TEXT("")) const { return Folder() / Name + Extra + TEXT(".json"); }
	static TSharedPtr<FJsonObject> Read(const FString& File);

	FString Name;
	bool bMemory = false, bMainGood = false;
};
