// Deals at the roadside: something good now for something bad.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripDeals : FTripExtra
{
	virtual FName Name() const override { return "Deals"; }
};

FTripExtra& TheTripDeals() { static FTripDeals Only; return Only; }
