// Dares: odd trips with rules of their own, and things to switch on before a trip that make it harder and pay more.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripDares : FTripExtra
{
	virtual FName Name() const override { return "Dares"; }
};

FTripExtra& TheTripDares() { static FTripDares Only; return Only; }
