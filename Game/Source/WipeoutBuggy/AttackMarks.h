#pragma once

#include "CoreMinimal.h"

// Positions along a hit in cm. Keep both ends symmetric even for a short
// peck or a round stomp. Sample the floor separately at each spot.
namespace AttackMarks
{
	// Keep the warning above the water even when the road is submerged.
	double Surface(double Floor);

	template<typename F>
	void Along(float From, float To, float Radius, F Put)
	{
		if (Radius <= 0.f || To <= From) return;
		const float Span = To - From - 2.f * Radius;
		if (Span <= 0.f) { Put((From + To) * .5f); return; }
		const int32 Steps = FMath::CeilToInt(Span / FMath::Max(Radius * 1.1f, 120.f));
		for (int32 i = 0; i <= Steps; ++i) Put(From + Radius + Span * i / Steps);
	}
}
