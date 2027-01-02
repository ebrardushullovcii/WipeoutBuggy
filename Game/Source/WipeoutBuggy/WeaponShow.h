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

	/** Around what's only there for a moment and beside the road: it's never faded. Half gone it would only be a cloud of dots that nobody can make out. */
	static inline bool bSolid = false;

	/** The same for the foam when somebody from the crowd falls over. It grows over the round. AArsenal sets it. */
	static inline float Falls = 1.f;

	/** What stays of something that is AtNothing times as big without any show. Above 1 it grows half as fast. */
	static float Part(float AtNothing) { return Share <= 1.f ? FMath::Lerp(AtNothing, 1.f, FMath::Max(Share, 0.f)) : 1.f + (Share - 1.f) * 0.5f; }
	/** Road Trip: so many cm around the car everything of the player's stays calm, so the car never disappears in its own effects. 0 in rounds and races. ARoundGame::CalmAround says how far. */
	static inline float CalmWithin = 0.f, CalmLeast = 0.4f;
	static inline FVector Car = FVector::ZeroVector;
	/** What stays of an effect at this place. 1 beyond that distance. */
	static float Near(const FVector& At) { return CalmWithin <= 0.f ? 1.f : FMath::Lerp(CalmLeast, 1.f, FMath::SmoothStep(CalmWithin * 0.5f, CalmWithin, float(FVector::Dist2D(At, Car)))); }
	/** The same, but only for what a weapon, a stunt or a set does. The car's own dust and spray stay as they are. */
	static float NearMine(const FVector& At) { return CalmWithin <= 0.f || Of.IsNone() ? 1.f : Near(At); }

	/** Road Trip: one thing of the player's may fill this share of the picture, then it gets smaller. 0 in rounds and races: no limit. ARoundGame::MostOfView says how much. */
	static inline float MostOfView = 0.f;
	/** What stays of something this big so close to the camera. A giant duck flying past the lens would hide the whole fight. Beside the car and beyond it three times as much is fine, and flat things stay. */
	static float Fits(const FVector& Mid, const FVector& Half)
	{
		if (MostOfView <= 0.f || Half.Z < 0.2 * FMath::Max(Half.X, Half.Y)) return 1.f;
		const float Most = FVector::DistSquared(Mid, Eye) < FVector::DistSquared(Car, Eye) ? MostOfView : MostOfView * 3.f;
		const float Fills = Covers(Mid, 4. * FMath::Max(Half.X, Half.Y) * Half.Z);
		return Fills <= Most ? 1.f : FMath::Max(Most / Fills, 0.2f);
	}

	/** Road Trip: the same for something that hangs on a boss, like a ball that bounces on his head. It stays small enough to see him. Tall is 330 cm for a boss of size 1. */
	static float Beside(const FVector& Mid, const FVector& Half, const FVector& Boss, double Tall)
	{
		const double Big = FMath::Max(Half.X, FMath::Max(Half.Y, Half.Z)), Most = Tall * .25, Up = Mid.Z - Boss.Z;
		if (MostOfView <= 0.f || Big <= Most || Half.Z < 0.2 * Big || Up < 0. || Up > Tall * 2.5 || FVector::DistSquared2D(Mid, Boss) > FMath::Square(Tall * .8 + Big)) return 1.f;
		return FMath::Max(float(Most / Big), 0.2f);
	}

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
	static void Meter(const FVector& At, double Area, double Seconds) { if (bMeter && !Of.IsNone()) Metered.FindOrAdd(Of) += Covers(At, Area) * Seconds; if (bReach) Seen(At, FVector2f(0.5f * FMath::Sqrt(float(Area))), 0.f); }

	// ---- whether what gets hit is also seen to be hit, for the tests
	static inline bool bReach = false;
	/** Something a weapon showed, from above: a box, or a disc. Yaw in degrees, sizes in cm. */
	struct FSeen { FVector2f At, Half; float Yaw = 0.f; bool bRound = false; FName Of; double When = 0.; };
	struct FStruck { FVector2f At; FName Of; double When = 0.; };
	static inline TArray<FSeen> Sights;
	static inline TArray<FStruck> Struck;
	/** Seconds of the test. */
	static inline double Clock = 0.;
	static void Seen(const FVector& At, const FVector2f& Half, float Yaw, bool bRound = false) { if (bReach && !Of.IsNone()) Sights.Add({ FVector2f(At.X, At.Y), Half, Yaw, bRound, Of, Clock }); }
	static void Hit(FName Weapon, const FVector& At) { if (bReach) Struck.Add({ FVector2f(At.X, At.Y), Weapon, Clock }); }
	/** How far a place is from the edge of something, in cm. 0 inside it. */
	static float Beyond(const FSeen& S, const FVector2f& At)
	{
		if (S.bRound) return FMath::Max(FVector2f::Distance(S.At, At) - S.Half.X, 0.f);
		// Models are rather round than square.
		const FVector2f D = (At - S.At).GetRotated(-S.Yaw), H(FMath::Max(S.Half.X, 1.f), FMath::Max(S.Half.Y, 1.f));
		const float K = (D / H).Size();
		return K <= 1.f ? 0.f : D.Size() * (1.f - 1.f / K);
	}
};
