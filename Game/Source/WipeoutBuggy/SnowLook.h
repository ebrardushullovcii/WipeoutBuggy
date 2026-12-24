// Snowy ground: what the wheels throw up there, and its page in the F1 menu.
#pragma once
#include "CoreMinimal.h"

class UWorld;

namespace SnowLook
{
	/** Whether this level's ground is the snow of Tools/ski_ground.py. Looked up once for every level. */
	bool IsOn(const UWorld* World);
	/** The dust and clods of a wheel: white on snow, otherwise the colour they had. */
	FLinearColor Dust(const UWorld* World, const FLinearColor& Usual);
}
