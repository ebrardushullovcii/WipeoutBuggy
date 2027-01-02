// Every car and every driver grows with use: a ladder of steps for each of them, kept in the book.
#include "TripExtras.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"

struct FTripLadders : FTripExtra
{
	virtual FName Name() const override { return "Ladders"; }
};

FTripExtra& TheTripLadders() { static FTripLadders Only; return Only; }
