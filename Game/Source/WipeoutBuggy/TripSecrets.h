#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** Live state of the active land's secret, for tests and F1. */
struct FTripSecretSpot
{
	FName Name, Zone, Kind;
	FString Title, Status;
	FVector Anchor = FVector::ZeroVector;
	TArray<FVector> Points;
	int32 Step = 0;
	float Meter = 0.f, Need = 1.f, Timer = 0.f;
	bool bActive = false, bSolved = false;
};

namespace TripSecrets
{
	FTripSecretSpot Current();
	int32 SolvedCount();
	bool IsSolved(FName Zone);
	int32 Visits(FName Zone);
	FString HintFor(FName Zone);
	void Reload();
	void TeleportTo(ARoadTrip& Trip);
	void CompleteNow(ARoadTrip& Trip);
}
