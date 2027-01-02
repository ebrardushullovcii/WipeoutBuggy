#pragma once

#include "CoreMinimal.h"

/** Game-side controls for Plugins/WildPicture's single-pass mobile spatial upscaler (SGSR 1 & FSR 1). */
struct FSharpUpscale
{
	/** 0 = Unreal default (off), 1 = SGSR 1 (Snapdragon), 2 = FSR 1 (EASU + RCAS). */
	static int32 Method();
	static void SetMethod(int32 To);

	/** Sharpening strength, 0.0 to 1.0 (default 0.45). */
	static float Strength();
	static void SetStrength(float To);
};
