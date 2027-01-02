#pragma once

#include "TripExtras.h"

/** Two pages of the garage: the album with everything there is to find, and the cards that stay at home. */
namespace TripAlbum
{
	FTripTilePage& Album();
	FTripTilePage& Home();
	/** So many things are in the album, and so many of them were found. */
	void Count(int32& Found, int32& Of);
}
