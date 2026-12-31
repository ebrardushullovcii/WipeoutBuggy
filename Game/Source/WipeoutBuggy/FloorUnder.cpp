// The weapons' floor below bridges and roofs.
#include "Arsenal.h"
#include "PhoneCpu.h"
#include "Engine/World.h"

namespace
{
	/** Whoever asks from more than this below a deck isn't standing on it. The round's shared heights draw the same line. */
	constexpr float Reach = 150.f;
	/** The room between a floor and the ceiling above it that makes it a place to drive. */
	constexpr float Room = 150.f;
	/** A deck's height is the middle of three points up to half a metre apart. On a slanted roof its underside can lie this much higher at one of them. */
	constexpr float Slope = 100.f;
	constexpr float NoFloor = -1e30f;
}

void AArsenal::SampleFloorQuad(const FVector2f& At, float FromZ, float& OutH00, float& OutH10, float& OutH01, float& OutH11, float& OutFx, float& OutFy) const
{
	SampleLevelQuad(At, FromZ, OutH00, OutH10, OutH01, OutH11, OutFx, OutFy);
	// A level is looked at from its top, up to 5 m above whoever asks. Below a bridge that finds the deck, and the escort sharks swam in the air.
	const float Above = FromZ + Reach;
	if (OutH00 <= Above && OutH10 <= Above && OutH01 <= Above && OutH11 <= Above) return;
	const int32 X = FMath::FloorToInt(At.X / 100.f), Y = FMath::FloorToInt(At.Y / 100.f);
	if (OutH00 > Above) OutH00 = FloorUnder(X, Y, OutH00);
	if (OutH10 > Above) OutH10 = FloorUnder(X + 1, Y, OutH10);
	if (OutH01 > Above) OutH01 = FloorUnder(X, Y + 1, OutH01);
	if (OutH11 > Above) OutH11 = FloorUnder(X + 1, Y + 1, OutH11);
}

float AArsenal::FloorUnder(int32 X, int32 Y, float Deck) const
{
	const FIntVector Key(X, Y, FMath::RoundToInt(Deck));
	if (const float* Known = FloorsUnder.Find(Key)) return *Known > NoFloor ? *Known : Deck;
	const UWorld* World = GetWorld();
	const FCollisionObjectQueryParams Solid(ECC_WorldStatic);
	const FCollisionQueryParams Exact(SCENE_QUERY_STAT(WeaponFloorUnder), true);
	// The same three points off the grid as for the level, and again the middle one counts.
	static const FVector2f Points[3] = { { 11.f, 7.f }, { 31.f, 23.f }, { -17.f, 37.f } };
	float Found[3];
	const bool bLightQ = FPhoneCpu::Queries();
	const int32 RayCount = bLightQ ? 1 : 3;
	for (int32 i = 0; i < RayCount; ++i)
	{
		// The median is fixed if both samples agree, including two misses.
		if (i == 2 && Found[0] != 0.f && Found[0] == Found[1]) { Found[2] = Found[0]; break; }
		const double PX = X * 100. + Points[i].X, PY = Y * 100. + Points[i].Y;
		Found[i] = Deck;
		// A hillside or a rock has nothing below that anybody could stand on. Only a floor with a ceiling over it, and room between the two, is one.
		// Rays see a face from its front only, so from inside a rock there's no ceiling, and from below a deck there is.
		float From = Deck - 5.f;
		for (int32 Try = 0; Try < 4; ++Try)
		{
			FHitResult Down, Up;
			if (!World->LineTraceSingleByObjectType(Down, FVector(PX, PY, From), FVector(PX, PY, -1200.), Solid, Exact)) break;
			const float Here = (float)Down.ImpactPoint.Z;
			if (World->LineTraceSingleByObjectType(Up, FVector(PX, PY, Here + 20.f), FVector(PX, PY, Deck + Slope), Solid, Exact) && Up.ImpactPoint.Z - Here >= Room)
			{
				Found[i] = Here;
				break;
			}
			From = Here - 5.f;
		}
	}
	if (bLightQ) Found[1] = Found[2] = Found[0];
	const float Mid = FMath::Max(FMath::Min(Found[0], Found[1]), FMath::Min(FMath::Max(Found[0], Found[1]), Found[2]));
	const bool bFloor = Mid < Deck - 1.f;
	FloorsUnder.Add(Key, bFloor ? Mid : NoFloor);
	return bFloor ? Mid : Deck;
}
