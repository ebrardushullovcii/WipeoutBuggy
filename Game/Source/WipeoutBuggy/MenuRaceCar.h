#pragma once

#include "RaceBonuses.h"

class UTunePanel;

/** Garage card and the comparison before buying. Speeds in km/h, boost in seconds. */
struct FMenuRaceCar
{
	float Top, Boost, Seconds, Pull, Kick, Health;
	FRaceBonuses Bonuses;
	static FMenuRaceCar Preview(FName Race, FName Car, FName Driver, const TMap<FName, int32>& Levels, const UTunePanel* Panel);
	FString EngineOffer(const FMenuRaceCar& Next) const;
};
