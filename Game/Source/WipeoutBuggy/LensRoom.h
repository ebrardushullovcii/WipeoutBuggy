#pragma once

#include "WeaponShow.h"

/**
 * Nothing but the player's own car fills the picture of a phone. A thing may come as close to the camera as it likes, but once it takes this much of the picture it doesn't look any bigger.
 * It gets smaller by just as much as it comes closer, so nothing pops, and it grows back the same way. Only what is drawn: hits and ways stay as they are.
 * The big wave and the whales stay whole, they are the round's big moments, and so does everything flat on the ground.
 */
struct FLensRoom
{
	/** The most of the picture one thing takes, 0 to 1. 0 is no limit, as on the PC. */
	static inline float Most = 0.f;
	/** Giants may take so many times as much. A boss who is small would look beaten. */
	static inline float Giants = 1.7f;
	/** Where the player's car is. What is mounted on it never changes. */
	static inline FVector Car = FVector::ZeroVector;

	/** The size that is left of a thing with this middle and half as big as that, in cm. 1 for nearly everything. */
	static float Fit(const FVector& Mid, const FVector& Half, float Times = 1.f)
	{
		if (Most <= 0.f) return 1.f;
		const double Far = FMath::Max(FVector::Dist(Mid, FWeaponShow::Eye) - 0.4 * Half.GetMax(), 60.);
		// From any side a box shows a quarter of its surface on average, and models fill about half of that.
		const double Takes = (Half.X * Half.Y + Half.Y * Half.Z + Half.X * Half.Z) / (Far * Far * FWeaponShow::Frame), Share = Most * Times;
		return Takes <= Share ? 1.f : float(FMath::Sqrt(Share / Takes));
	}
	/** The same for a piece of a weapon. */
	static float Fit(FName Piece, const FBox& Box, const FTransform& At)
	{
		if (Most <= 0.f) return 1.f;
		const FVector Half = Box.GetExtent() * At.GetScale3D().GetAbs(), Mid = At.TransformPosition(Box.GetCenter());
		const float Size = Fit(Mid, Half);
		if (Size >= 1.f || Half.Z < 0.12 * FMath::Min(Half.X, Half.Y)) return 1.f;
		if (Half.GetMax() < 250. && FVector::DistSquared(Mid, Car) < FMath::Square(350.)) return 1.f;
		static TMap<FName, bool> Stays;
		const bool* Known = Stays.Find(Piece);
		if (!Known)
		{
			const FString Name = Piece.ToString();
			Known = &Stays.Add(Piece, Name.Contains(TEXT("Wave")) || Name.StartsWith(TEXT("Big")) || Name.Contains(TEXT("Whale")));
		}
		return *Known ? 1.f : Size;
	}
	/** How wide a beam may be that runs past the camera. */
	static float Beam(const FVector& From, const FVector& To, float Width)
	{
		return Most <= 0.f ? Width : FMath::Min(Width, FMath::Max(float(FMath::PointDistToSegment(FWeaponShow::Eye, From, To)) * Most * 0.4f, 4.f));
	}
};
