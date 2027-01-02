// What souvenirs do that is more than a number in data/trip_cards.csv.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripCurios : FTripExtra
{
	virtual FName Name() const override { return "Curios"; }
};

FTripExtra& TheTripCurios() { static FTripCurios Only; return Only; }
