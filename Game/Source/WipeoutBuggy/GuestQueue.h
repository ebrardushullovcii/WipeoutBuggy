#pragma once

#include "CoreMinimal.h"

/** Keeps the guests in the ship's buffet queue out of each other, also when they step aside for the car or walk past each other. Seen from above, in cm. */
struct FGuestQueue
{
	/** From the middle of one guest to the next, at the size the ship draws them: a rubber ring and a plate fit in between. */
	static constexpr float Apart = 170.f;
	/** So much room they make for the car. */
	static constexpr float CarRoom = 420.f;

	/** Moves whoever stands too close to the car or to another guest. Two who are too close each go half of the way. Car: null if none is near. */
	static void MakeRoom(TArray<FVector2f>& At, const FVector2f* Car, int32 Rounds)
	{
		const auto Way = [](const FVector2f& D, float Long) { return Long > 1.f ? D / Long : FVector2f(1.f, 0.f); };
		for (int32 r = 0; r < Rounds; ++r)
		{
			if (Car) for (FVector2f& P : At)
			{
				const FVector2f D = P - *Car;
				if (const float Long = D.Size(); Long < CarRoom) P = *Car + Way(D, Long) * CarRoom;
			}
			for (int32 i = 0; i < At.Num(); ++i) for (int32 k = i + 1; k < At.Num(); ++k)
			{
				const FVector2f D = At[k] - At[i];
				const float Long = D.Size();
				if (Long >= Apart) continue;
				const FVector2f Half = Way(D, Long) * ((Apart - Long) * .5f);
				At[i] -= Half;
				At[k] += Half;
			}
		}
	}
};
