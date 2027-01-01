#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"

class ARoadTrip;

/** A real drive with the usual car physics, contact, weapons, upgrades and streaming. */
class FTripTest
{
public:
	static TSharedPtr<FTripTest> Begin(ARoadTrip& Trip);
	void Drive(ARoadTrip& Trip);
	int32 Crowd = 0;

private:
	struct FParts { TArray<float> Ms; double Alive = 0., Game = 0., Render = 0., Gpu = 0., Move = 0., Draw = 0.; } Parts[2];
	int32 Levels = 0;
	float Ready = 0.f;
	bool bBoss = false, bSent = false;
	float Seconds = 0.f, Stuck = 0.f, WorstBelow = 0.f;
	int32 Frames = 0, LastBuilt = 0, Zones = 0, WasZone = -1, FirstMinute = 1, Stalls = 0;
	bool bDone = false, bUploaded = false;
	FVector LastAt = FVector::ZeroVector;
	double Last = 0., Metres = 0.;
	TArray<float> Times, WithTile;
	FFilmTape Tape;
	void Finish(ARoadTrip& Trip);
};
