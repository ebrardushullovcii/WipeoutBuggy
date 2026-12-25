#pragma once
#include "CoreMinimal.h"

/**
 * One game at a time. Somebody impatient double-clicks the icon twice while the first start still loads, and then two games write the same save.
 * The second one says that the game already runs, and closes before it opens any save. Tests and unattended runs never ask, so several of them can run side by side.
 */
struct FOneGame
{
	/** True for the first one who asks under this name, until that process ends, however it ends. False while somebody else holds it. */
	static bool Claim(const TCHAR* Name);
	/** A person starts the real game: no test, no editor, nothing unattended. */
	static bool Asks();
};
