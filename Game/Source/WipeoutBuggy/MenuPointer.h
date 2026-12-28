#pragma once

#include "CoreMinimal.h"

/** Releasing the cursor after driving reveals where it was parked, even without a mouse event. */
struct FMenuPointer
{
	static inline bool bKeepPadFocus = true;
	FVector2D Position = FVector2D::ZeroVector;

	void Open(bool bPad) { bFirst = bPad && bKeepPadFocus; }

	/** Call only when the viewport has a position. The next movement can take over immediately. */
	bool Moved(FVector2D At)
	{
		if (bFirst)
		{
			bFirst = false;
			Position = At;
			return false;
		}
		if (FVector2D::Distance(Position, At) <= 1.5) return false;
		Position = At;
		return true;
	}

private:
	bool bFirst = false;
};
