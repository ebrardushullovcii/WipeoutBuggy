#pragma once

#include "CoreMinimal.h"
#include "InputCoreTypes.h"
#include "Layout/Margin.h"

class APlayerController;

/** Playing with fingers, on the iPhone or on the PC with -faketouches. Everywhere else all of this is off, and the game stays as it is. */
namespace Fingers
{
	/** This device has a touch screen, or pretends to. */
	bool Has();
	/** The player uses fingers right now: Has(), and the last thing pressed wasn't on a gamepad. Hints show no keys then. */
	bool Used();
	/** Fingers drive: Used(), and no gamepad is connected. */
	bool Drive();
	/** What the camera island, the round corners and the home bar cover, in pixels of the viewport. Nothing without a touch screen. */
	FMargin Safe();
	/** Three fingers held for a second open and close F1. Every touch of a controller comes by here first. True while three are down: then they mean nothing else. */
	bool Three(const APlayerController& Who, int32 Index, ETouchType::Type Type);
	/** The controllers say what was used last. */
	void Note(bool bPad);
}
