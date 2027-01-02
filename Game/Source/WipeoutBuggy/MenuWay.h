#pragma once

#include "CoreMinimal.h"

class SMenuScreens;
namespace Sign { class FPainter; }

/**
 * One way to play, as a postcard on the page "Where to?". The usual maps are one of them, so no mode is a side door.
 * Whoever has a way to play says so with one static line in a file of their own:
 *   static FMenuDoor Mine({ "Races", 20, TEXT("Races"), TEXT("Eight drivers, one finish line, no manners."), TEXT("race-start"), TEXT("To the start"), ... });
 */
struct FMenuDoor
{
	FName Name;
	/** From left to right. */
	int32 Order = 0;
	FString Title, Line, Picture;
	/** On the sign that drops down below the chosen card. */
	FString Verb;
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
};

/** The page that leads to every way to play, and its sign on the title. */
struct FMenuWay
{
	struct FMake { FMake(FMenuDoor Door); };
	/** Those that are there now, in their order. */
	static TArray<const FMenuDoor*> Doors();
	/** More than one way to play. */
	static bool Offered() { return Doors().Num() > 1; }
	/** What the sign on the title says below its name: what waits, or else what there is. */
	static FString TitleLine();
	/** Small postcards beside the title's sign, while it is chosen. */
	static void Preview(SMenuScreens& M, const Sign::FPainter& P);
	static void Paint(SMenuScreens& M, Sign::FPainter& P);
	/** Every frame of the page: leaves once the postcard fills the screen, because loading holds the picture still. */
	static void Tick(SMenuScreens& M);
	/** On the way, so nothing can be pressed any more. */
	static bool Leaving();
	/** The same postcard once more in the level it led to, until the first pictures there run smoothly. Shown goes from 1 to 0, and at 0 it is forgotten. False when nobody came by a postcard. */
	static bool Arrives(const Sign::FPainter& P, FName Door, float W, float H, float Shown);
	/** The words of every loading screen of a mode: where it goes, and something worth knowing about it. */
	static void Words(const Sign::FPainter& P, FName Door, const FString& Title, float W, float H, float Says);
	/** The last one that was taken, so that its card is chosen when the page opens. */
	static FName LastTaken();
private:
	static void OnTheWay(SMenuScreens& M, Sign::FPainter& P);
};
