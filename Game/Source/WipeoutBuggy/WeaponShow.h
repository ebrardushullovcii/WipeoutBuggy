#pragma once

#include "CoreMinimal.h"

/**
 * How much show the weapon that's acting right now may make. At level 1 it's nearly none, so every shot and every hit can be made out one by one,
 * and it grows with every level until the mini evolutions and merges put on more than everything.
 *
 * AArsenal opens a scope around whatever a weapon does or draws. AFxField, AFxStrips, Show() and Shake() ask for it by themselves, so a weapon has to do nothing for it.
 * Outside of a scope everything looks as it always did, so towers, bosses and the car aren't touched.
 */
struct FWeaponShow
{
	/** 0 is nothing but the shot and a small hit, 1 the whole show, more is for mini evolutions and merges. */
	static inline float Share = 1.f;
	static inline FName Of;

	struct FScope
	{
		FScope(FName InOf, float InShare) : WasShare(Share), WasOf(Of) { Of = InOf; Share = InShare; }
		~FScope() { Share = WasShare; Of = WasOf; }
		FScope(const FScope&) = delete;
		FScope& operator=(const FScope&) = delete;
	private:
		float WasShare;
		FName WasOf;
	};

	/** The same for the foam when somebody from the crowd falls over. It grows over the round. AArsenal sets it. */
	static inline float Falls = 1.f;

	/** What stays of something that is AtNothing times as big without any show. Above 1 it grows half as fast. */
	static float Part(float AtNothing) { return Share <= 1.f ? FMath::Lerp(AtNothing, 1.f, FMath::Max(Share, 0.f)) : 1.f + (Share - 1.f) * 0.5f; }
	/** Little extras come with level 3. */
	static bool Extras() { return Share >= 0.4f; }

	// ---- how much of the picture it takes, for the tests
	static inline bool bMeter = false;
	static inline FVector Eye = FVector::ZeroVector, Forward = FVector::ForwardVector;
	/** Width times height of the picture, one unit away from the camera. */
	static inline float Frame = 1.474f;
	/** Share of the picture times seconds. */
	static inline TMap<FName, double> Metered;
	/** So much of the picture something takes that covers this many cm2. 0 behind the camera. */
	static float Covers(const FVector& At, double Area)
	{
		const FVector To = At - Eye;
		const double Far = FMath::Max(To.SizeSquared(), 10000.);
		return (To | Forward) < 0.45 * FMath::Sqrt(Far) ? 0.f : float(FMath::Min(Area / (Far * Frame), 1.));
	}
	static void Meter(const FVector& At, double Area, double Seconds) { if (bMeter && !Of.IsNone()) Metered.FindOrAdd(Of) += Covers(At, Area) * Seconds; }
};
