#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FTripTile;

/** What is collected over many trips: a license plate for every car and level that was finished, and letters from the drivers. In TripScrapbook.cpp. */
namespace TripScrapbook
{
	struct FPlate
	{
		FName Car;
		/** What is stamped on it for medium, hard and wipeout. */
		FString Words[3];
		/** Where it sits on the car, in the art's own axes: this far behind, left of and above the middle of the ground under the car, in cm. */
		float Back = 0.f, Left = 0.f, Up = 0.f, Scale = 1.f;
	};
	struct FLetter
	{
		FName Name, Driver, Count;
		int32 Number = 1, Money = 0;
		FString Title, Text, Ask;
		float Need = 1.f;
		/** All trips with this driver together, or one alone. */
		bool bTotal = true;
	};
	const TArray<FPlate>& Plates();
	const TArray<FLetter>& Letters();
	constexpr int32 PlateLevels = 3;
	extern const FName PlateLevel[PlateLevels];
	bool HasPlate(FName Car, int32 Level);
	int32 PlatesFound();
	/** The plate on this car, from 0, or -1 for none: the best one until somebody picks another. */
	int32 Worn(FName Car);
	/** How many letters of this driver are answered. All four make a friend, who sends parcels. */
	int32 Answered(FName Driver);
	int32 LettersAnswered();
	TArray<FName> Friends();
	/** The letter that waits for an answer, or null. */
	const FLetter* Open(FName Driver);
	/** How far the open letter is. Trip may be null. */
	float Progress(FName Driver, const ARoadTrip* Trip);
	/** Things that came since somebody last looked at the page. */
	int32 News();
	void Seen();
	/** The photos of bosses, from TripBossPhotos.cpp. */
	TArray<FTripTile> PhotoTiles();
	void Reload();

	// ---- for F1 and the tests
	inline bool bPlates = true, bLetters = true, bParcels = true;
	inline float PlateSize = 1.f, ParcelMinute = 4.f;
	/** -1 is the one that was earned. */
	inline int32 ShowPlate = -1;
	inline int32 Parcels = 0;
	void Parcel(ARoadTrip& Trip, FName From);
	/** What the plate on the car says right now, or nothing. */
	FString OnCar();
}
