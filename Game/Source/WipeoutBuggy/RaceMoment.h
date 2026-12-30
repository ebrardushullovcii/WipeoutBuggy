#pragma once

#include "CoreMinimal.h"

class ARaceDirector;
class ARacePlane;
class FJsonObject;
class ABuggyPawn;
class FBuggySim;

/** Shared rigid body and suspension fields for defense checkpoints and race reports. */
struct FBuggyMoment
{
	static void Drive(ABuggyPawn& Car, FJsonObject& Data, bool bRead, bool bWrecked);
	static void Suspension(FBuggySim& Sim, FJsonObject& Data, bool bRead);
};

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
