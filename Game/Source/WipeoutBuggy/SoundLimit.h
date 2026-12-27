#pragma once

#include "CoreMinimal.h"

/** Keeps the finished mix just under the loudest a file or a speaker can take, so the wildest moments don't crackle. Quieter moments pass through as they are. */
struct FSoundLimit
{
	/** From the F1 menu. */
	static inline bool bOn = true;
	/** Puts it at the very end of everything this world plays. Calling it again is fine. */
	static void Begin(const UObject* World);
	static void Set(bool b);
};
