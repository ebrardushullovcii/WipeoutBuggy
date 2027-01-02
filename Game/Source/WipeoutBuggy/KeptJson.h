#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/**
 * The lists of models and movements from Content/Data. Some have more than a megabyte, and the crowd, the weapons and the shows all want the same one
 * when a round begins. So each is read once and stays for a few seconds, until all of them have looked. Nobody may change what it gets.
 */
class FKeptJson
{
public:
	/** Nothing if the file is missing or broken. File is its name in Content/Data. */
	static TSharedPtr<FJsonObject> Read(const FString& File);
	/** Reads them on the side, for somebody who will want them soon. They stay until then. */
	static void Ahead(TConstArrayView<const TCHAR*> Files);
};
