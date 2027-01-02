// Detours: whoever wins a route on hard can go on there, each step with one more rule.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripDetours : FTripExtra
{
	virtual FName Name() const override { return "Detours"; }
};

FTripExtra& TheTripDetours() { static FTripDetours Only; return Only; }
