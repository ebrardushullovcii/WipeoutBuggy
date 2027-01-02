#pragma once

#include "CoreMinimal.h"
#include "TitleCar.h"

class ABuggyPawn;
class ARoadTrip;
class FPropArt;

/** Things for the car that only look good: on the antenna, in the air beside it, on a string behind it, what flies about when a boss falls, and its horn. Bought with gas money, in TripTrims.cpp. */
namespace TripTrims
{
	enum class EKind : uint8 { Top, Air, Tow, Fall, Horn, Count };
	enum class EMove : uint8 { Still, Fly, Hover, Bump, Roll, Wheels, Walk };
	struct FTrim
	{
		FName Name, Piece, Clip;
		/** For a horn. */
		FName Sound;
		EKind Kind = EKind::Top;
		EMove Move = EMove::Still;
		FString Title, What, Icon;
		/** Up is how far above its place the middle of the model has to be, and Gap how far one is from the next, in cm. */
		float Scale = 1.f, Up = 0.f, Gap = 0.f;
		int32 Many = 1, Price = 0;
	};
	const TArray<FTrim>& All();
	const FTrim* Find(FName Name);
	bool Has(const FTrim& T);
	/** What the car wears of this kind, or null. */
	const FTrim* Worn(EKind Kind);
	void Wear(const FTrim& T, bool bOn);
	/** False when it isn't open or costs too much. */
	bool Buy(const FTrim& T);
	int32 Owned();
	void Reload();
	/** Whoever has a horn can use it with the key of the driver's special while that isn't ready. False without one. */
	bool Honk(ARoadTrip& Trip);
	/** This is on the string instead of whatever is worn, or null again. Whoever gives it keeps it. */
	void Haul(const FTrim* What);
	/** What flies about when a boss falls. */
	void Party(ARoadTrip& Trip);
	/** Puts it all on a car that only stands for a picture. Look is what would be worn with this one thing changed. */
	void Dress(ABuggyPawn& Car, FPropArt& Art, FName Look);
	/** The same for the garage, seen from where the thing can be seen best. */
	FTitleCar::FDress Picture(FName Look);

	// ---- for F1 and the tests
	inline bool bTrims = true, bHonks = true;
	inline float Size = 1.f, Bend = 1.f, StringLong = 1.f;
	/** F1 tries one without having it. None is what is worn. */
	inline FName Try[int32(EKind::Count)];
	inline int32 Honked = 0, Drawn = 0, Flying = 0;
	/** How far the antenna leans in degrees, and where the first thing on the string and in the air is. */
	struct FNow { float Lean = 0.f, Rope = 0.f; FVector Tow = FVector::ZeroVector, Air = FVector::ZeroVector, Top = FVector::ZeroVector; };
	const FNow& Now();
}
