#pragma once

#include "CoreMinimal.h"

/** Tells the F1 pages of the newest cars that a car can say how many gears it has. */
#define WB_CAR_GEARS 1

/** One sound file, as plain samples. */
struct FSoundClip
{
	TArray<float> Samples;
	float Rate = 48000.f;
	/** Between two samples, going round at the end. */
	float Loop(double At) const { const int32 N = Samples.Num(), i = (int32)At % N; const float T = float(At - FMath::FloorToDouble(At)); return FMath::Lerp(Samples[i], Samples[(i + 1) % N], T); }
};

/** The recorded engine of a car, from art/sound. How it is mixed is in art/sound/README.md under Engines, with every number in engines.csv. */
struct FCarVoice
{
	float FiresBase = 20.f, FiresPerRpm = 60.f;
	/** Standing, driving, flat out: the loops and the speed each was made for. */
	FSoundClip Loops[3], Boost;
	float LoopRpm[3] = { 0.18f, 0.55f, 1.f };
	float From[2] = { 0.24f, 0.66f }, To[2] = { 0.42f, 0.9f };
	float VolumeNoGas = 0.55f, LowPassNoGas = 1400.f, LowPassGas = 9000.f;
	/** One of each plays at a time: boost starts, a landing, the truck's weight coming down, and exhaust lids or pops. */
	enum ECue { BoostStart, Land, Weight, Lid, NumCues };
	TArray<FSoundClip> Cues[NumCues];

	float Fires(float Rpm) const { return FiresBase + FiresPerRpm * Rpm; }
	/** By the car's name in data/cars.csv. Null when it has no recordings, like the buggy, whose engine EngineSound.cpp makes itself. */
	static TSharedPtr<const FCarVoice, ESPMode::ThreadSafe> Of(FName Car);
	/** How many gears you hear, from the last column of engines.csv. 0 is none: the engine just follows the speed. The F1 menu changes it. Only for the game's own thread. */
	static float& Gears(FName Car);
};
