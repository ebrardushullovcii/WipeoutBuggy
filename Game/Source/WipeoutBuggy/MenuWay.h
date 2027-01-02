#pragma once

#include "CoreMinimal.h"

class SMenuScreens;
namespace Sign { class FPainter; }

/**
 * One way to play: a sign on the title, and a postcard beside it while it is chosen. The usual rounds are one of them, so no mode is a side door.
 * Names and lines stand in data/modes.csv, and nowhere else.
 * Whoever has a way to play says so with one static line in a file of their own:
 *   static FMenuDoor Mine({ "Races", 20, TEXT("race-start"), ... });
 */
struct FMenuDoor
{
	FName Name;
	/** From top to bottom. 0 is the usual game. */
	int32 Order = 0;
	FString Picture;
	/** Whether it is there at all. Empty: always. */
	TFunction<bool()> Shown;
	/** How far the player is, in a few words: "9 of 48 stars". Asked once each time the page opens. */
	TFunction<FString()> Status;
	/** What waits to go on there: "Wave 12 on Lazy River". Empty for nothing. */
	TFunction<FString()> Waits;
	/** Goes there. False when that isn't possible right now. */
	TFunction<bool(SMenuScreens&)> Go;
	/** With these, its postcard grows over the whole screen on the way there, with one of them on it. Something useful, in one sentence. */
	TArray<FString> Hints;
	/** Which of the car's honks goes with it: 1 HONK!, 2 QUACK!, 3 HONK HONK! */
	int32 Honk = 1;
	/** What is there for today only and still to be won: the name of an island, a course or a trip. Empty for nothing. */
	TFunction<FString()> Today;
};

/** The signs of all ways to play on the title, and the way from there into one of them. */
struct FMenuWay
{
	struct FMake { FMake(FMenuDoor Door); };
	/** Those that are there now, in their order. The usual rounds come first. */
	static TArray<const FMenuDoor*> Doors();
	/** What players read, from data/modes.csv. "Maps" is the usual game. */
	static FString NameOf(FName Door);
	/** One sign below the other, each with a picture and how far you are there. Returns where the next sign hangs. */
	static float Signs(SMenuScreens& M, Sign::FPainter& P, float X, float Y, float Wide, float Step);
	/** The postcard of the chosen one, at the right edge. False when none of them is chosen. */
	static bool Card(SMenuScreens& M, const Sign::FPainter& P);
	/** The postcard over the whole screen, once somebody has pressed. */
	static void OnTheWay(SMenuScreens& M, Sign::FPainter& P);
	static void Leave(SMenuScreens& M, const FMenuDoor& Door);
	/** Every frame of the title: leaves once the postcard fills the screen, because loading holds the picture still. */
	static void Tick(SMenuScreens& M);
	/** On the way, so nothing can be pressed any more. */
	static bool Leaving();
	/** The same postcard once more in the level it led to, until the first pictures there run smoothly. Shown goes from 1 to 0, and at 0 it is forgotten. False when nobody came by a postcard. */
	static bool Arrives(const Sign::FPainter& P, FName Door, float W, float H, float Shown);
	/** The words of every loading screen of a mode: where it goes, and something worth knowing about it. */
	static void Words(const Sign::FPainter& P, FName Door, const FString& Title, float W, float H, float Says);
	/** The one that was taken last, so that the title chooses it when you come back. None for the usual game. */
	static FName LastTaken();
	static void Forget();
};
