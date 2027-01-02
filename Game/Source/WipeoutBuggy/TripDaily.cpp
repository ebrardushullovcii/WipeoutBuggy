// The trip of the day: the date picks the route, the car, the driver and the rules, the same for everybody.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripDaily : FTripExtra
{
	virtual FName Name() const override { return "Daily"; }
};

FTripExtra& TheTripDaily() { static FTripDaily Only; return Only; }
