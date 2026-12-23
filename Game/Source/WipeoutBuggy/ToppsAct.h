#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Tank Topps, and what test drives want to know. */
struct FTopps
{
	/** In percent of what his tier gives: how many are on the team at once, how long a shirt lasts, and how hard the team hits. */
	static inline float Team = 100.f, Long = 100.f, Power = 100.f;
	/** One of the team never changes back, as long as there is somebody left to fight. */
	static inline bool bForever = false;
	/** So many at once on the whole map, however many of him there are. */
	static inline float Most = 30.f;
	/** Which of his moves the menu plays next, and who it drops in with a shirt on. */
	static inline int32 Move = 0;
	static inline FName Wearer = "Surfer";
	/** Shirts put on, enemies beaten by the team, and bosses signed. */
	static inline int32 Shirts = 0, Beaten = 0, Signed = 0;
};
