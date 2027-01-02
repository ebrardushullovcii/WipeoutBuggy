#pragma once

#include "RaceBonuses.h"

class UTunePanel;

/** Garage card and the comparison before buying. Speeds in km/h, boost in seconds. */
struct FMenuRaceCar
{
	float Top, Boost, Seconds, Pull, Kick, Health;
	float Grip, Steering, Brakes, Drift, SandSpeed, SandGrip, Damping, Tricks, AirSteer, Gravity;
	FRaceBonuses Bonuses;
	float HitTaken() const { return Bonuses.RamTaken * Bonuses.DamageTaken; }
	static FMenuRaceCar Preview(FName Race, FName Car, FName Driver, const TMap<FName, int32>& Levels, const UTunePanel* Panel, bool bFullCar = false);
	FString UpgradeOffer(const FMenuRaceCar& Next) const;
};
