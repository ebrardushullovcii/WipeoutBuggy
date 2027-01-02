#pragma once

#include "CoreMinimal.h"

/** What falls from the sky on moving day, from light to heavy. Half is how high the middle of the model is above the ground, in cm. */
struct FFurniture
{
	FName Piece;
	float Half;
	static const TArray<FFurniture>& All()
	{
		static const TArray<FFurniture> List = { { "Fridge", 120.f }, { "Piano", 95.f }, { "Sofa", 72.f }, { "OldBathtub", 85.f }, { "TelephoneBox", 175.f } };
		return List;
	}
};
