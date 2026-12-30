#pragma once

#include "CoreMinimal.h"

class ARaceDirector;

/**
 * For race tests: how often and for how long the player's car can't be seen, and what is in the way. Two ways at once, because each misses something:
 * six points on the car, with rivals, their riders and everything solid in between, and what the graphics card says, which also knows leaves and whatever else nothing bumps into.
 * -RaceSight also saves a picture when the car has been gone for a tenth of a second.
 */
class FRaceSight
{
public:
	/** Once a frame. True when this is the moment for a picture. */
	bool Look(const ARaceDirector& Race, float Dt);
	/** Writes down how it was, and starts again. */
	void Tell(int32 Race);

private:
	struct FWay { float Now = 0.f, All = 0.f, Longest = 0.f, From = 0.f; int32 Times = 0; FString By; };
	FWay Covered, Unseen;
	float Clock = 0.f;
	int32 Pictures = 0;
	bool Count(FWay& Way, bool bIs, float Dt, float Station, const TCHAR* What);
};
