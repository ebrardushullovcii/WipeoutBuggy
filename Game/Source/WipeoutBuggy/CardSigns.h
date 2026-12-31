#pragma once

#include "CoreMinimal.h"

namespace Sign { class FPainter; }
struct FOffer;
class FLoadout;

/**
 * The small signs on every card of a chest: does it work by itself or do you do something, is it strong now or does it grow, and does it hit flyers.
 * They come from the numbers the game plays with: the trigger and flyer damage in weapons.csv and the levels in effects.csv. What no number says is a row of
 * data/card_signs.csv, and harness/card_signs_check.py plays every row against the game and fails when one isn't true. Something without a fact gets no sign.
 */
struct FCardSigns
{
	enum class ESays : uint8
	{
		// ---- what you do for it
		Itself, Drive, Boost, Drift, Jump, Ram, Fast, Tricks, Towers,
		// ---- when it is strong
		Strong, Grows, Grown,
		// ---- surfers in the air. Few: it hits them, but for less than half of its damage
		Flyers, FewFlyers, NoFlyers,
	};
	/** Two or three of them, in this order. */
	static TArray<ESays, TInlineAllocator<3>> Of(const FLoadout& Load, const FOffer& O);
	/** The two short lines beside the picture. The second one can be empty. */
	static void Words(ESays S, FString& First, FString& Second);

	/** The row of signs, this wide and High tall. */
	static void Paint(const Sign::FPainter& P, const FLoadout& Load, const FOffer& O, FVector2f At, float Wide);
	static constexpr float High = 64.f;

	/** F1, page Loot. */
	static inline bool bShow = true, bBefore = true;
};
