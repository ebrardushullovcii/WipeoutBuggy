#pragma once
#include "Engine.h"
/** A clipboard of its own for every run, so that tests can copy and paste. */
struct FPlatformApplicationMisc
{
	static inline FString Held;
	static void ClipboardCopy(const TCHAR* Text) { Held = Text; }
	static void ClipboardPaste(FString& Out) { Out = Held; }
};
