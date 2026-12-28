#pragma once

#include "CoreMinimal.h"

namespace Sign { class FPainter; }
class ARoundGame;

/**
 * Which towers hit surfers that fly, and how the game tells you: a small kite on those towers, and a tip before the first flyers come.
 * The facts are the rows of data/tower_flyers.csv, and nothing else. A harness check (harness/flyer_check.py) sets every tower on every path
 * against kite surfers and fails when a row isn't true. Nothing here changes what a tower or a surfer does.
 */
struct FFlyerFacts
{
	enum class EHits : uint8 { Never, Always, Path };
	struct FFact
	{
		EHits Hits = EHits::Never;
		/** For Path: which of the tower's two paths, 0 or 1, and from which tier on. */
		int32 Path = -1, FromTier = 0;
	};
	/** What the table says about this kind of tower. A tower without a row never hits them. */
	static FFact Of(FName Tower);
	/** Whatever paths it takes, it hits them: the kite on its tile and its card. */
	static bool Always(FName Tower) { return Of(Tower).Hits == EHits::Always; }
	/** A tower with these tiers hits them right now. */
	static bool HitsNow(FName Tower, int32 TierA, int32 TierB);
	/** This path of this tower is the one that brings it, and the tier it starts at. 0 when it isn't. */
	static int32 TierOnPath(FName Tower, int32 Path);

	/** The symbol: a small kite with its tail, about Size wide and a bit taller, around Center. */
	static void Kite(const Sign::FPainter& P, FVector2f Center, float Size);

	/** The next wave is the round's first with flyers, the round is waiting for it, and no tower that stands hits them. */
	static bool WantsTip(const ARoundGame& Round);
	/** What the tip says: up to two kinds of tower the player brought that hit flyers, or that the car's weapons do. */
	static FString TipText(const ARoundGame& Round, bool bShort = false);
	/** Paints the tip with its lower left corner at this place, when it's due or F1 asked for it. Returns the height it took. */
	static float PaintTip(const Sign::FPainter& P, const ARoundGame& Round, FVector2f LowerLeft, double Now);

	// ---- the F1 page "Flyers"
	static inline bool bSymbol = true, bTip = true;
	/** F1: show the tip until this time, whatever the round is doing. */
	static inline double ShowUntil = 0.;
	static inline bool bShowNow = false;
};
