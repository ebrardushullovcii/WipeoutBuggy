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
	/** True when a touch starts in the camera island or rounded side bezel where no menu, modal, or build button lives. */
	bool InBezel(FVector2f Pixels, int32 ViewW);
	/** Whether there is an F1 menu in this copy at all. Not in the one from the App Store or for friends. */
	bool MayF1();
	/** The F1 menu, from a button or three fingers. */
	void OpenF1(const APlayerController* Who);
	/** Three fingers held for a second open and close F1. Every touch of a controller comes by here first. True while three are down: then they mean nothing else. */
	bool Three(const APlayerController& Who, int32 Index, ETouchType::Type Type);
	/** Drop tracked touches (call, lock screen, app switch) so no phantom finger stays stuck. */
	void Reset();
	/** False on an iPhone when iOS no longer reports this touch pointer active (cancelled by system gesture, screenshot, or palm rejection). */
	bool IsTouchActive(int32 Index);
	/** A short vibration of the phone: Tick for a button, Bump for a landing or somebody rammed, Thump for a hard one, Cheer for a chest. Governed by tbuzz. */
	enum class EBuzz : uint8 { Tick, Bump, Thump, Cheer };
	bool CanBuzz();
	void Buzz(EBuzz How);
	inline void Tick() { Buzz(EBuzz::Tick); }
	/** How many of the round buttons can be moved, and the names their places have in the settings: how far to the right and down. */
	constexpr int32 Movable = 9;
	FName PlaceKey(int32 Which, int32 Axis);
	/** The controllers say what was used last. */
	void Note(bool bPad);
}
