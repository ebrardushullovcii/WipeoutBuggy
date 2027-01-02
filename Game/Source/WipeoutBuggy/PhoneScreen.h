#pragma once

#include "CoreMinimal.h"

/**
 * How many pictures a second the iPhone's screen really gives, measured, and what follows from it when 120 is chosen.
 *
 * iOS promises nobody a rate: the game asks, and the screen answers with 120, 80 or 60, as heat, Low Power Mode, "Limit Frame Rate" and its own rules want it.
 * With only 60 from the screen, making up every second picture left 30 drawn ones, worse than choosing 60. So pictures are only made up while the screen is
 * measured at 100 or more. If that doesn't come for two seconds, or the phone can't keep up, all 60 are really drawn, the settings say so, and it tries again later.
 *
 *   F1, "Real 120"          everything about the last drive on one page, for one screenshot, with other ways to ask the screen
 *   -PhoneScreen=60         not in Shipping: pretends this is what the screen gives
 *   -PhoneTrustScreen       for tests: makes up pictures without asking how fast the screen is. Films with a fixed step do so by themselves
 */
struct FPhoneScreen
{
	/** How the screen is asked for more than 60. Apple names 80 to 120 for fast games; Plain leaves the range unset so only Unreal's own rate applies. */
	enum class EAsk : int32 { From80, Exactly, Plain };
	static inline EAsk Ask = EAsk::From80;
	/** Pictures a second from the screen over the last half second. 0 while it isn't known. */
	static double Hz();
	/** What becomes of this many: 120 stays 120, or is 60 while the screen or the phone can't do it. */
	static int32 Allow(int32 Wanted);
	/** Whether pictures may be made up right now. */
	static bool MayMakeUp();
	/** 120 was asked for and didn't come. Stays until it is tried again. */
	static bool Failed();
	/** Why there is no 120, for the settings. */
	static const TCHAR* Why();
	/** Four times a second from FPhoneHeat. What is asked for, whether pictures are being made up, and whether the world moves. */
	static void Look(float Dt, int32 Pictures, bool bMakesUp, bool bDrives);
	/** The counter at the bottom of the picture. While 120 is chosen it also says what the screen gives and how many were made up: "118, screen 120, 59 made up". */
	static FString Counter(float FrameTime);
	/** Forget what was and try 120 again right now. */
	static void TryAgain();

	// What PhoneDisplay.cpp knows. Nothing on a computer.
	/** Every call of the display link, from its own thread. */
	static void Tick(double Target);
	/** Count anew, after another rate was asked for. */
	static void Fresh();
	/** "80 to 120, best 120" */
	static FString Asked();
	/** What the link itself says it was told, read back: "80 to 120, best 120". */
	static FString Link();
	/** The pace the game wants. The link's own thread makes sure that it arrives. */
	static void Wish(int32 Fps);
	/** How many pictures may wait for the screen, 2 or 3. 0 isn't known. */
	static int32 Waiting();
	static void SetWaiting(int32 Num);
	/** Skip the extra post-present frame-pacer wait at 120 so the present commits at once and Metal's swapchain paces directly. */
	static bool NoDoubleWait();
	static void SetNoDoubleWait(bool bOn);
	/** Keep a main-thread scene display link in common run-loop modes while 120 is wanted, and report its own measured Hz. */
	static bool MainLink();
	static void SetMainLink(bool bOn);
	static double MainHz();
	/** Toggle CAMetalLayer.framebufferOnly so Core Animation can use its direct display path. */
	static bool DirectLayer();
	static void SetDirectLayer(bool bOn);
	/** Readback of the Metal layer's live properties (waiting drawables, framebufferOnly, drawsAsynchronously, screen max Hz). */
	static FString LayerInfo();
	/** Readback of the legacy preferredFramesPerSecond on the pacer link (-1 if never asked). */
	static int32 OldNumber();
	/** Sync any secondary main-thread display link after F1 changes the asking mode. */
	static void SyncDisplay();
};
