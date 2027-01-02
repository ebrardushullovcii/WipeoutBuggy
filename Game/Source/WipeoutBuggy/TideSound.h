#pragma once

#include "CoreMinimal.h"

class USoundBoard;
class SMenuScreens;
struct FTideBoard;
namespace Tide { struct Effect; struct Structure; }

/**
 * What Tower Defense sounds like. All choices of sounds for the mode belong in TideSound.cpp, so the board only says what happened.
 * Shots and falling surfers stay underneath and get quieter the more of them there are. What the player has to know comes through: a leak, a boss about to do something, a crate, the end of a wave, a legend.
 */
struct FTideSound
{
	/** The island level's own sound board: how many of a sound at once, how close together and how different each time come from sounds.csv, as in a round. Null in the browser and on the page for the modes. */
	static inline USoundBoard* Ears = nullptr;
	/** Every sound this mode plays, by its name in sounds.csv, to have them here before the first wave. */
	static const TSet<FName>& Used();
	/** The same with the number of versions this file believes in, or 0 where the table alone knows. For the test. */
	static void Each(TFunctionRef<void(const FString& Name, int32 Versions)> Do);

	// ---- what the board says
	/** Something from the rules that has just begun. */
	static void Hear(FTideBoard& B, SMenuScreens& M, const Tide::Effect& E);
	/** Every picture, also on pause: what has changed since the last one, and everything that goes on for longer. */
	static void Follow(FTideBoard& B, SMenuScreens& M, float Dt);
	/** What a button did, for functions that know nothing of the menus. Heard with the next picture. */
	enum class EDid : uint8 { Nothing, Refused, Sold, Merged };
	static inline EDid Did = EDid::Nothing;
	static void Built(SMenuScreens& M, int Type);
	static void Better(SMenuScreens& M, const Tide::Structure& Was, const Tide::Structure& Now);
	static void Crowned(SMenuScreens& M, int Type);
	/** A tower's ability, by its path: twice the kind, plus one for the right one. */
	static void Ability(SMenuScreens& M, int Which);
	static void HeroAbility(SMenuScreens& M, const Tide::Structure& Hero, int Slot);
	/** Something from the beach bag, one of Tide::Helper. */
	static void Helps(SMenuScreens& M, int Which);
	/** A legend does its trick. False when another one was heard a moment ago, so it can try again. */
	static bool Legend(SMenuScreens& M, int Type);
	/** A boss walks in, counted from the van. */
	static void Enters(SMenuScreens& M, int Boss);
	/** A driver's talent at work, by what one sees of it. They go off all the time, so few are heard at once. */
	enum class EWork : uint8 { Throw, Slam, Crate, Grow, Help, Pays };
	static void Works(EWork Kind);
	/** The journey: what the next step is, and how it went. */
	enum class EStep : uint8 { SetsOut, Ashore, Shop, Garage, Event, Well, Badly, Buys, Won };
	static void Travels(SMenuScreens& M, EStep Step);
	/** One of the driver's lines: start, boost, jump, ouch, win or lose. */
	static void Say(SMenuScreens& M, int Hero, const TCHAR* What);

	// ---- what the music asks
	/** From 1 down to what is left of the music and the shots while something important is heard. */
	static float Quiet();
	/** What every part of the music is multiplied with. */
	static float Song();

	// ---- in MenuTide.cpp, and in the browser's own file
	/** A loop, and how loud it should be now. */
	static void Hum(const TCHAR* Name, float Want, float Dt);
	/** How loud the drivers talk. Zero if the player wants none of it. */
	static float Talk();

	// ---- F1
	/** The menus the board is open in, to play something from there. Only good while FTideBoard::Live is. */
	static inline SMenuScreens* Menu = nullptr;
	/** How much quieter a sound gets that was heard again and again in the last minute. 0 is not at all. */
	static inline float Tired = .5f;
	static inline float Islands = 1, Below = 1, Alerts = 1, Voices = 1, Loops = 1, Talents = 1, Ducks = .3f, Again = 14, Gone = .35f;
	/** Single moments to try. */
	struct FMoment { const TCHAR* Label; const TCHAR* Name; int32 Versions; float Volume; };
	static const TArray<FMoment>& Moments();
};
