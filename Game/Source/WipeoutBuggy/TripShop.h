#pragma once

#include "TripExtras.h"

/** The shop's page in the garage. What was bought is in FTripBook. */
namespace TripShop
{
	FTripTilePage& Page();
	/** Reads data/trip_shop.csv again. */
	void Reload();
}
