#pragma once

#include "CoreMinimal.h"

/** What falls from the sky on moving day, from light to heavy. Half is how high the middle of the model is above the ground, in cm. */
struct FFurniture
{
	FName Piece;
	float Half;
	/** What it sounds like when it lands. */
	FName Lands;
	static const TArray<FFurniture>& All()
	{
		static const TArray<FFurniture> List = { { "Fridge", 120.f, "trip_move_fridge" }, { "Piano", 95.f, "runaway_piano_land" }, { "Sofa", 72.f, "trip_move_sofa" }, { "OldBathtub", 85.f, "trip_move_tub" }, { "TelephoneBox", 175.f, "trip_phone_lands" } };
		return List;
	}
};
