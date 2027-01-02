#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
enum class ETripCard : uint8;

/**
 * What a trip takes along. The more cards somebody has opened, the rarer two of them would fit together, so every trip packs about as many as a new player has:
 * weapons in pairs that merge, and the effects those need. What is pinned or brand new always comes along.
 */
namespace TripPacking
{
	/** So many of a kind come along, 0 for all that are open. */
	inline int32 Weapons = 10, Effects = 10, Souvenirs = 0;
	/** So many of a kind can be pinned, and so many that were never on the car come along by themselves. */
	inline int32 Pins = 3, Fresh = 2;
	/** How often what the car starts with brings a partner to merge with. Always would end every trip with the same merge. */
	inline float OwnPartner = .5f;
	int32 Most(ETripCard Kind);
	bool IsPinned(FName Card);
	/** False when enough of its kind are pinned. */
	bool Pin(FName Card, ETripCard Kind, bool bPin);
	int32 Pinned(ETripCard Kind);
	/** Of this trip. Empty when everything that is open came along. */
	const TSet<FName>& Packed();
}
