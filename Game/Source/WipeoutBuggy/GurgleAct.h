#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Gurgle, and what test drives want to know. */
struct FGurgle
{
	static inline bool bFinishFlush = true;
	/** How hard his whirlpools pull and how fast surfers go round in them, in percent. How often he burps after a meal, in percent. */
	static inline float Pull = 100.f, Turn = 100.f, Burps = 25.f;
	/** How many more whirlpools he opens at once than his level says, and how much slower surfers wade through them, in percent of the table. */
	static inline float More = 0.f, Wade = 100.f;
	/** Does everything he can do right away, once. */
	static inline bool bNow = false;
	/** Whirlpools so far, how many went down the drain, and how many seconds you have stirred. */
	static inline int32 Pools = 0, Flushed = 0;
	static inline float Stirred = 0.f;
};
