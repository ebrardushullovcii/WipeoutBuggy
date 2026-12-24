#pragma once

#include "CoreMinimal.h"

class UWorld;

/** Keeps Unreal from clearing memory in the middle of a race. RaceMemory.cpp says how. */
namespace RaceMemory
{
	/** When memory was last cleared and how long that took, as a line for the screen. */
	FString Told(UWorld* World);
}
