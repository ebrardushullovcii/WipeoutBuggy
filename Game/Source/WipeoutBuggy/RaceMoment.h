#pragma once

#include "CoreMinimal.h"

class ARaceDirector;
class ARacePlane;
class FJsonObject;

/** F3 races share the moment file and the Problems picker, never the player's round slot. */
struct FRaceMoment
{
	static TSharedPtr<FJsonObject> Take(ARaceDirector& Race, const FString& What);
	static bool Restore(ARaceDirector& Race, const TSharedRef<FJsonObject>& From, FString& Why);
	static bool Travel(UWorld* World, const TSharedRef<FJsonObject>& From, FString& Why);
	static int32 GridRivals(FName Course, int32 Usual);
	static bool Arrive(ARaceDirector& Race);
	static void RestorePlane(ARacePlane& Plane);

private:
	static void State(ARaceDirector& Race, FJsonObject& Data, bool bRead);
	static void PlaneState(ARacePlane& Plane, FJsonObject& Data, bool bRead);
};
