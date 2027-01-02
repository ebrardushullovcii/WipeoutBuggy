#pragma once

#include "CoreMinimal.h"

/** The stamps somebody has, and where they come from. */
struct FPassportCount
{
	/** One for every ten minutes of play, for achievements, and for games of the day. */
	int32 Play = 0, Trophies = 0, Days = 0;
	int32 PerPage = 10, MostGifts = 0;
	int32 Stamps() const { return Play + Trophies + Days; }
	/** Full ones, and how many stamps the open one has. */
	int32 Pages() const { return Stamps() / PerPage; }
	int32 OnPage() const { return Stamps() % PerPage; }
	/** Later pages are golden and bring nothing more. */
	int32 Gifts() const { return FMath::Min(Pages(), MostGifts); }
};

/**
 * One passport for all four modes: whatever somebody plays fills it. docs/four-modes.md says why it is this way, and data/passport.csv has its numbers.
 * It never makes anybody stronger and takes nothing from any mode.
 *
 * It has no file of its own. What it counts lies with the achievements (FTrophies), so the cloud adds two computers up by itself and a round with changed F1 rules doesn't count.
 * A stamp is never written down as such: it's worked out from the minutes, the days and the achievements every time. So what was earned before there was a passport is in it from the start.
 */
namespace Passport
{
	FPassportCount Count();
	float Number(FName Name);
	/** A seed from a number that only goes up by one. Dice that begin with neighbours roll nearly the same. */
	inline int32 Stir(int32 Number)
	{
		uint32 M = uint32(Number) * 2654435761u;
		for (int32 i = 0; i < 2; ++i) { M ^= M >> 16; M *= 0x45d9f3bu; }
		return int32(M ^ (M >> 16));
	}
	/** What an achievement worth so many points brings. */
	int32 StampsFor(int32 Points);
	/** Every frame, from the achievements' desk. Finds out by itself what is being played. Dt is real time. */
	void Watch(UWorld* World, float Dt);
	/**
	 * So much was played. Progress is any number that goes on with the game, such as surfers beaten or metres driven. Time only counts once it has moved,
	 * and never more than MostPause minutes at once, so a game that stands around brings nothing.
	 */
	void Play(FName Mode, double Progress, float Seconds);
	/** A game of the day or the week is finished. Only the first one of a day brings stamps. */
	void DayDone(FName Mode);
	/** Whether today has brought its stamps already. */
	bool DidToday();
	/** What is running right now, for F1. Nothing in the menus. */
	FName Running();
	/** F1: pretend a game of the day is finished, on a day of its own. */
	void PretendDay();
	void PretendPlay(float Minutes);
}
