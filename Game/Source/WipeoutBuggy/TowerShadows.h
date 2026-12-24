#pragma once

#include "CoreMinimal.h"
#include "Misc/App.h"

/** How the shadows of towers are drawn. Both work live, in F1 > What costs speed. */
struct FTowerShadows
{
	/** How often a second the shadow of a moving tower is drawn again (wb.TowerShadowRate). 0 is in every picture. */
	static inline float Rate = 0.f;
	/** Merged towers up close throw the shadow of their lighter version (wb.MergedLightShadows). */
	static inline bool bLightMerged = false;

	/** One shadow's clock. Each starts at its own moment, so that they don't all come in the same picture. */
	struct FClock
	{
		double Next = 0;
		bool Due(int32 Index)
		{
			if (Rate <= 0.f) return true;
			const double Now = FApp::GetCurrentTime(), Step = 1.0 / Rate;
			if (Now < Next) return false;
			Next = Next == 0 ? Now + Step * FMath::Frac(Index * 0.618) : FMath::Max(Next + Step, Now);
			return true;
		}
	};
};
