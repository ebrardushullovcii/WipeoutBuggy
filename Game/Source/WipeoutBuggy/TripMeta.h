#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** What stays between trips and what somebody chose before one: cars, unlocks, challenges, records. ARoadTrip holds one as Meta, and Meta may look at everything in the trip. The code is in TripMeta.cpp. */
struct FTripMeta
{
	/** Once, when a trip begins: after the car and its first weapon are there. */
	void Start(ARoadTrip& Trip);
	/** Every step while the trip runs. */
	void Step(ARoadTrip& Trip, float Dt);
	/** At the end of a trip, wrecked, won or left, right before it is saved. Whoever wins and drives on ends a second time. */
	void End(ARoadTrip& Trip);
};
