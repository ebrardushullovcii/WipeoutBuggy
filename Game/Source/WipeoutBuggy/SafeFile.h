#pragma once

#include "CoreMinimal.h"
#include <atomic>

class FJsonObject;

/**
 * A small JSON file that survives a crash, a full disk and a broken file. It lives outside the game's folder, so a new version never touches it.
 * Every save is written beside the old file, read back, and only then swapped in. The one before it stays as "previous", and three older ones
 * from other days stay as well. A broken file is set aside and never thrown away.
 */
class FSafeFile
{
public:
	enum class EFound : uint8 { Nothing, Good, Backup, Partial, Lost };

	/** In memory only, tests can play without touching the player's files. */
	FSafeFile(const FString& InName, bool bInMemory) : Name(InName), bMemory(bInMemory) {}

	/** Optional field check. If every copy is damaged it can still salvage the readable fields. */
	using FCheck = bool (*)(const TSharedPtr<FJsonObject>&);
	TSharedRef<FJsonObject> Load(EFound& Found, FCheck Check = nullptr);
	/** Found a file from a newer version of the game. Somebody went back to an older one. */
	bool bFromNewer = false;
	bool Save(const TSharedRef<FJsonObject>& Root) { return SaveText(MakeText(Root)); }
	/** The two halves of that. A detached snapshot can do both on the writer thread, see SaveWriter.h. */
	static FString MakeText(const TSharedRef<FJsonObject>& Root);
	bool SaveText(const FString& Text);
	/** Keeps today's file under another name for good, before something like a fresh start. */
	void SetAside(const TCHAR* Why) const;

	/** The desktop or friends profile in local app data, or the explicit -ProfileDir=. A test without one gets a folder beside its logs. */
	static FString Folder();
	static const TCHAR* ProfileName();
	/** True when this run must not read or write what belongs to the player: every test, and whatever runs unattended or without a picture. -ProfileDir= gives it a save of its own. */
	static bool IsTest();
	/** For tests: every try to write fails, like on a full disk. */
	static inline std::atomic<bool> bPretendFull{ false };
	/** For tests: rests this many seconds before every step of a save, with half a file or none at all lying there meanwhile. Also -SlowSaves=0.5. */
	static std::atomic<float>& PretendSlow();

private:
	static bool Slowly();
	TSharedRef<FJsonObject> Find(EFound& Found, FCheck Check);
	/** Never overwrite a rejected file before keeping its original bytes. */
	TArray<FString> Rejected;
	bool KeepRejected();
	FString Path(const TCHAR* Extra = TEXT("")) const { return Folder() / Name + Extra + TEXT(".json"); }
	static TSharedPtr<FJsonObject> Read(const FString& File);

	FString Name;
	bool bMemory = false, bMainGood = false;
};
