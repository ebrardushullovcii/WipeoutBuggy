#pragma once
#include "CoreMinimal.h"
class FJsonObject;
/** Saves in the browser's own storage. */
class FSafeFile
{
public:
	enum class EFound : uint8 { Nothing, Good, Backup, Partial, Lost };
	FSafeFile(const FString& InName, bool) : Name(InName) {}
	TSharedRef<FJsonObject> Load(EFound& Found);
	bool Save(const TSharedRef<FJsonObject>& Root);
	static bool IsTest() { return false; }
private:
	FString Name;
};
