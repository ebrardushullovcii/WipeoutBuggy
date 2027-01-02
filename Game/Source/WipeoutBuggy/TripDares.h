#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** What the end of a trip, the book and the pages have to know about dares. The dares themselves are in TripDares.cpp and data/trip_dares.csv. */
namespace TripDares
{
	struct FOver { FName Name; FString Title, Line; bool bMet = false, bLate = false; };
	/** The dare this trip is, or false on an ordinary one. */
	bool Is(FOver& Out);
	/** The next trip is this one. None is an ordinary trip again. */
	void Want(FName Dare);
	/** "Once more" means the same dare. */
	void SameAgain();
	/** What is packed on top: so much more pay, 0.85 for 85%. */
	float ExtraPay();
	/** The same for the trip on the road, which keeps what it was packed with. */
	float Packed();
	/** What the trophy of a dare is called and what it's good for. */
	FString Icon(FName Dare);
	bool Trophy(FName Dare, FString& Title, FString& What);
}
