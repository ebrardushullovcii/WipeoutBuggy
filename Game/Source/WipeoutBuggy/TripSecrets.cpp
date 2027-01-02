// One secret in every land, to be worked out while driving.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripSecrets : FTripExtra
{
	virtual FName Name() const override { return "Secrets"; }
};

FTripExtra& TheTripSecrets() { static FTripSecrets Only; return Only; }
