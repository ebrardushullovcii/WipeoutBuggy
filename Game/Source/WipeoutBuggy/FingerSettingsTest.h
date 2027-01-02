#pragma once

#include "CoreMinimal.h"

class APlayerController;
class FFingerSettings;
class UWorld;

/**
 * -FingerTrip -faketouches -PhoneHeat -ProfileDir=<empty folder>, on the coast: one finger goes from a round's settings into a race, through every page there, and back.
 * It compares every setting, and what the picture really does with it, on both sides. It also scrolls from every place on every page, which must not change anything.
 * Every line in the log starts with "FingerTrip:". Pictures go to Saved/FingerTrip.
 */
class FFingerSettingsTest
{
public:
	/** Does nothing without -FingerTrip. */
	static void Start(UWorld* World);

private:
	friend class FFingerTrip;
	static FFingerSettings* Pages(APlayerController* Who);
	static FVector2f ToPixels(APlayerController* Who, FVector2f Sheet);
	static FVector2f PixelsOf(APlayerController* Who, FName Id);
	static void Where(const FFingerSettings& P, FName Id, float& Y, float& Low);
	static int32 Tab(const FFingerSettings& P);
	static float Scroll(const FFingerSettings& P);
	static bool Covered(const FFingerSettings& P);
	static FVector2f SliderAt(const FFingerSettings& P, FName Key, float Share);
	static void StartRound(APlayerController* Who);
	static void LeaveRound(APlayerController* Who);
	static FName ShownRace(APlayerController* Who);
	static FName RaceTo(FName Map);
	static FName RaceSpot(FName Race);
};
