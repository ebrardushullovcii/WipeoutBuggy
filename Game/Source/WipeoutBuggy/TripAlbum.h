#pragma once

#include "TripExtras.h"

/** Two pages of the garage: the album with everything there is to find, and the cards that stay at home. */
namespace TripAlbum
{
	FTripTilePage& Album();
	FTripTilePage& Home();
	/** Whatever a challenge can open, with its picture and what it does. Kind is that of the challenge. */
	FTripTile TileOf(FName Kind, FName Name);
	/** So many things are in the album, and so many of them were found. */
	void Count(int32& Found, int32& Of);
}
