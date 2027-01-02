// The endless part after the win, in laps that each bring something new.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripLaps : FTripExtra
{
	virtual FName Name() const override { return "Laps"; }
};

FTripExtra& TheTripLaps() { static FTripLaps Only; return Only; }
