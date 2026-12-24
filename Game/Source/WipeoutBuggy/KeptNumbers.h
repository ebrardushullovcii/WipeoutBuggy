#pragma once

#include "CoreMinimal.h"

/**
 * Numbers from a table that code asks for by name in every picture, read once.
 *
 * The shrines, Gnorman and Abandon Ship's leaning ship ask like this: Num("CastleSeconds"). Each such call made a name out of the text, and the shrines'
 * then looked the table up by another name, looked the row up, looked the column up and turned the cell's text into a number: dozens of times per picture.
 * Here the first call does that, and every later one finds the answer by where its text stands in the program. The same line of code always asks with the same text,
 * so that is one small lookup.
 *
 * A number is read again when the tables are: when a round starts, and when the F1 menu switches between the old and the new numbers. Changed() says so.
 * What the F1 menu made of a number still counts at once, because that is looked up every time, by the name that was kept.
 *
 * Only for texts written in the code itself ("CastleSeconds"), never for one that is put together while the game runs. Only the game's own thread keeps anything,
 * any other one reads the slow way.
 *
 * F1, "What costs speed": "Table numbers by name (shrines, Gnorman, leaning ship)". "Every time" reads them from the table every time, as before, to measure the difference.
 */
struct FKeptNumbers
{
	struct FOne
	{
		FName Name;
		float Value = 0.f;
		/** Which reading of the tables Value is from. */
		int32 Read = -1;
		bool IsFresh() const { return Read == Reading; }
		void Keep(float Now) { Value = Now; Read = Reading; }
	};

	/** What is known about this text, or nothing when it has to be read the slow way this time. */
	FOne* One(const ANSICHAR* Text);

	/** The tables were read again, so every number kept from them is old. */
	static void Changed() { ++Reading; }

	/** From the F1 menu and -SpeedOff=TableNumbersOnce: ask the table every time, as before. */
	static inline bool bEveryTime = false;
	/** How often a number was asked for by its text, in the picture before this one. */
	static inline int32 AskedBefore = 0;

	/** Once per picture. */
	static void NextPicture() { AskedBefore = Asked; Asked = 0; }

private:
	static inline int32 Reading = 0, Asked = 0;
	/** By where the text stands in memory, not by what it says. */
	TMap<const ANSICHAR*, FOne> Seen;
};
