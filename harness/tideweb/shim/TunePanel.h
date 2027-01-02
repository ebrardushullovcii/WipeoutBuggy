#pragma once
#include "TuneMenu.h"
/** F1 in the browser: page.js draws the lines, and this only knows whether it is open. */
class UTunePanel
{
public:
	static inline bool bOpen = false;
	bool IsOpen() const { return bOpen; }
	UWorld* World() const { return nullptr; }
	void Say(const FString&, float = 1.6f) {}
};
