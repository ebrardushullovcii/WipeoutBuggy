#pragma once

#include "CoreMinimal.h"

class SMenuScreens;
namespace Sign { class FPainter; }

/**
 * Barefoot: one switch for all four modes. Everything that was bought stays at home, and a win leaves a footprint on that map, route, island or cup.
 * Somebody who wins with nothing bought leaves one without the switch too, because it's the same thing. Only Survival needs the switch: there the steps and trophies make everybody stronger by themselves. On Easy and on Beach Day there are none.
 * Cars, drivers and towers can still be chosen: a car comes as it left the shop.
 * Footprints lie with the achievements, so the cloud brings them along, and a round with changed F1 rules leaves none.
 */
namespace Barefoot
{
	/** The switch before a game. It stays as it is until somebody presses it again or closes the game. */
	inline bool bOn = false;
	bool Has(FName Mode, FName Place);
	/** How many there are, in one mode or in all of them. */
	int32 Count(FName Mode = NAME_None);
	/** A win with nothing bought. */
	void Win(FName Mode, FName Place);
	/** For F1. */
	void TakeBack();
	/** The switch, with a footprint on it. Place is where it would leave one, and then it says whether there is one. */
	void Button(SMenuScreens& M, const Sign::FPainter& P, FVector2f At, FVector2f Size, FName Mode, FName Place, bool bNoteUp = false);
	/** Its parts, for pages with buttons of their own. The note says what it does, below At or above it. */
	void Face(const Sign::FPainter& P, FVector2f At, FVector2f Size, bool bFocus, FName Mode, FName Place);
	void Note(const Sign::FPainter& P, FVector2f At, float Wide, bool bUp, FName Mode, FName Place);
	void Press();
	bool JustPressed();
	/** One footprint. Full size is 100 high. */
	void Print(const Sign::FPainter& P, FVector2f Middle, float High, const FLinearColor& Color, float Degrees = 0.f);
}
