#pragma once

#include "WeaponCalm.h"

/**
 * A fight with a hundred surfers stays colourful. White flashes, ice and foam used to lie on top of each other until everybody looked like milk.
 *
 * 1. Whoever gets hit still turns white, but then keeps their own colours for a moment, however many hits follow. And when many get hit at once, each of them flashes less.
 * 2. Ice only tints a surfer. That they are frozen shows because they stand still.
 * 3. The more splashes and rings there already are, the smaller and fainter the next one gets. A single one looks as it always did.
 * 4. What only waits for its turn stays out of the picture: the octopus lowers its arms until somebody comes, and the water hands only rise to grab.
 * 5. Whatever has faded and is right in front of the camera disappears. It used to leave a curtain of dots there.
 * 6. Whatever is in the way gets smaller instead of turning into dots, see Smaller().
 *
 * Only what you see changes. The numbers are in data/rules.csv, and in the F1 menu on the page "Driver's view".
 */
struct FClearFight
{
	/** F1 and tests: off is how it was before. */
	static inline bool bOn = true;
	/** F1: arms and hands that have nothing to do get out of the way. */
	static inline bool bRests = true;
	/** F1: what's faded and right in front of the camera disappears, instead of leaving dots. */
	static inline bool bNoDots = true;
	/** How white somebody gets when they are hit again right after a hit, and for how many seconds they keep their own colours in between. */
	static inline FCalmNumber Again = FCalmNumber(TEXT("ViewFlashAgain")), Rest = FCalmNumber(TEXT("ViewFlashRest"));
	/** So many may flash at the same time until everybody flashes less. */
	static inline FCalmNumber Flashes = FCalmNumber(TEXT("ViewFlashMost"));
	/** How much of the ice blue somebody gets who is frozen, and who is only slow from the cold. */
	static inline FCalmNumber Ice = FCalmNumber(TEXT("ViewIce")), Cold = FCalmNumber(TEXT("ViewCold"));
	/** So many splashes in a second stay as big as they are. */
	static inline FCalmNumber Splashes = FCalmNumber(TEXT("ViewSplashes"));

	static bool Now() { return bOn && FCalmView::bOn && FCalmView::bGrows; }
	static bool Rests() { return bRests && Now(); }

	/** How white a hit makes somebody. Until is theirs: before that time they have just been hit. Time is the crowd's own clock. */
	static float Flash(double Time, double& Until)
	{
		if (!Now()) return 1.f;
		if (Time < Until) return 0.f;
		const bool bAgain = Time < Until + 1.;
		Until = Time + Rest.Now();
		if (Time < Told) { Many = 0.f; Told = Time; } // a new round. With the old time the next line gave 0 times infinity, and nobody flashed less ever again
		Many = Many * FMath::Exp(float(Told - Time) * 5.f) + 1.f;
		Told = Time;
		return (bAgain ? Again.Now() : 1.f) * FMath::Clamp(FMath::Max(Flashes.Now(), 1.f) / Many, 0.3f, 1.f);
	}
	/** What a hit adds to the white somebody still has. */
	static void Hit(float& White, double Time, double& Until) { White = FMath::Max(White, Flash(Time, Until)); }

	/** How icy somebody looks. The crowd asks once a frame, not for everybody. */
	static float Frozen() { return Now() ? Ice.Now() : 1.f; }
	static float Chilled() { return Now() ? Cold.Now() : 0.35f; }

	/** How much of its size the next splash keeps. Recent: how many there were in about the last second. */
	static float Splash(float Recent) { return Now() ? FMath::Clamp(FMath::Sqrt(FMath::Max(Splashes.Now(), 1.f) / FMath::Max(Recent, 1.f)), 0.3f, 1.f) : 1.f; }
	/** The same for what's inside a ring. The line around it stays. */
	static float Ring(int32 Others) { return Now() ? FMath::Clamp(5.f / (Others + 1.f), 0.15f, 1.f) : 1.f; }

	/** 1: what's in the way gets smaller and stays solid. 0: it keeps its size and turns into dots, which only look smooth with an expensive anti-aliasing. */
	static inline FCalmNumber Solid = FCalmNumber(TEXT("ViewSolid"));
	static bool Whole() { return FCalmView::bOn && Solid.Now() > 0.5f; }
	/** The size of something that should only be seen this much. It covers as much of the picture as the dots would, and below 0.3 it shrinks away. */
	static float Smaller(float Left) { return Left >= 1.f ? 1.f : FMath::Sqrt(FMath::Max(Left, 0.3f)) * FMath::Clamp((Left - 0.1f) / 0.2f, 0.f, 1.f); }

	/** 1: surfers who are beaten, animals, bosses' things and the finale shrink when they go, and grow when they come. 0: they turn into dots. Its own switch, because it's needed however weapons fade. */
	static inline FCalmNumber Leaving = FCalmNumber(TEXT("ViewShrinkAway"));
	static bool Shrinks() { return Leaving.Now() > 0.5f; }
	/** For whatever comes and goes. Turns the see-through part into size, for its place now and for the one before. */
	static void Shrink(float& Left, FTransform& At, FTransform* Was = nullptr)
	{
		const float Size = FMath::Max(Left, 0.001f);
		At.SetScale3D(At.GetScale3D() * Size);
		if (Was) Was->SetScale3D(Was->GetScale3D() * Size);
		Left = 1.f;
	}

	/** How much is left of a piece that has faded to Left. What's still clear stays, however close it is. */
	static float Close(const FBox& Box, const FTransform& At, float Left)
	{
		if (Left <= 0.f || Left >= 0.75f || !bNoDots || !Now()) return Left;
		const double Away = FVector::Dist(FWeaponShow::Eye, At.TransformPosition(Box.GetClosestPointTo(At.InverseTransformPosition(FWeaponShow::Eye))));
		return Left * FMath::Lerp(FMath::SmoothStep(200.f, 700.f, float(Away)), 1.f, FMath::SmoothStep(0.25f, 0.75f, Left));
	}

private:
	/** How many have flashed in about the last fifth of a second, and when the last one did. */
	static inline float Many = 0.f;
	static inline double Told = 0.;
};
