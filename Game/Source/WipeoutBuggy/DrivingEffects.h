#pragma once

#include "ViewCull.h"

/** Drawing only. Keep both endpoints and the full show on either side of the driving line. */
struct FDrivingEffects
{
	static inline bool bOn = true;
	static inline bool bTowerBeams = true;
	static inline bool bWeaponBeams = true;
	static inline bool bNearJets = true;
	static inline bool bWarnings = true;
	static inline bool bHitSource = true;

	/** Width multiplier where a bright stroke crosses the middle of the picture.
	 * Use the same scale for its core and its glow, and for the entire life of a fading bolt. */
	static float Beam(const FViewCull& View, const FVector& From, const FVector& To, float Width)
	{
		if (!View.bHasCamera || Width <= 0.f) return 1.f;
		FVector Start = From - View.Eye, End = To - View.Eye;
		double A = Start | View.Forward, B = End | View.Forward;
		constexpr double Lens = 20.;
		if (FMath::Max(A, B) <= Lens || FMath::Min(A, B) > 4800.) return 1.f;
		// Clip before projecting, so a beam coming from behind the car can't flip sides.
		if (A < Lens) { Start += (End - Start) * ((Lens - A) / (B - A)); A = Lens; }
		if (B < Lens) { End += (Start - End) * ((Lens - B) / (A - B)); B = Lens; }

		// Find the point closest to screen centre. Interpolate inverse depth in screen space.
		const FVector P = Start / A - View.Forward, D = End / B - Start / A;
		const double T = D.SizeSquared() < 1.e-8 ? (A < B ? 0. : 1.) : FMath::Clamp(-(P | D) / D.SizeSquared(), 0., 1.);
		const double Depth = 1. / FMath::Lerp(1. / A, 1. / B, T);
		const double HalfScreen = Depth * View.TanH;
		// About ten pixels at 720p. Distant or already fine beams are unchanged.
		const double Slim = FMath::Clamp(HalfScreen * .014 / Width, .045, 1.);
		if (Slim >= 1. || Depth >= 4800.) return 1.f;
		const double Edge = ((P + D * T).Size() - .5 * Width / Depth) / View.TanH;
		const double Clear = FMath::Max(FMath::SmoothStep(.20, .50, Edge), FMath::SmoothStep(3000., 4800., Depth));
		return float(FMath::Lerp(Slim, 1., Clear));
	}

	static float TowerBeam(const UWorld* World, bool bBuilding, const FVector& From, const FVector& To, float Width)
	{
		return bOn && bTowerBeams && !bBuilding ? Beam(FViewCull::Current(World), From, To, Width) : 1.f;
	}
};
