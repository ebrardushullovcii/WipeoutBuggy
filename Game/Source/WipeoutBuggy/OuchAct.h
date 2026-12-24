#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Auntie Ouch, and what test drives want to know. */
struct FOuch
{
	/** In percent of what her tier gives: how many urchins lie around at once, how long they sleep, and how long people hop. */
	static inline float Many = 100.f, Sleep = 100.f, Hop = 100.f;
	/** Circles where they may lie down, and around everybody who sleeps. */
	static inline bool bShow = false;
	/** How often somebody stepped on one, how many lie there right now, and how often your car gave them a lift. */
	static inline int32 Steps = 0, Lying = 0, Lifts = 0;
	/** Which of her moves the menu plays next. */
	static inline int32 Move = 0;
};
