#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FSurfer;

/** What the enemies and bosses of Road Trip remember during one trip. ARoadTrip holds one as Foes, and Foes may look at everything in the trip. The code is in TripHunt.cpp. */
struct FTripFoes
{
	/** Once, when a trip begins. */
	void Start(ARoadTrip& Trip);
	/** Every step while the trip runs, right before the crowd moves. */
	void Step(ARoadTrip& Trip, float Dt);
	/** Somebody was sent, before he is seen. */
	void Sent(ARoadTrip& Trip, FSurfer& Who);
};
