#pragma once

#include "CoreMinimal.h"

/** F1 experiments for the two crowd loops. The game thread always takes part. */
struct FCrowdWorkers
{
	static inline int32 Step = INDEX_NONE;
	static inline int32 Draw = INDEX_NONE;

	/** Keep the normal schedule across a break and on the first picture back. */
	void BeginFrame(bool bFighting, float Dt, double RealDt)
	{
		const bool bFast = bFighting && Dt > 0.f && Dt < 1.f / 65.f && RealDt > 0.0 && RealDt < 1.0 / 65.0;
		bAllow = bFast && bPreviousFast;
		bPreviousFast = bFast;
	}

	/** UE 5.9 rounds Count / MinBatchSize to choose helpers, then adds the calling thread.
	 * It divides the work again into up to six batches per participant. */
	int32 Minimum(int32 Count, int32 Helpers) const
	{
		if (Count < 64) return 0;
		if (!bAllow || Helpers < 0) return 1;
		return Helpers == 0 ? 0 : FMath::DivideAndRoundUp(Count, Helpers);
	}

	void Run(const TCHAR* Name, int32 Count, int32 Helpers, TFunctionRef<void(int32)> Body) const;

private:
	bool bPreviousFast = false;
	bool bAllow = false;
};
