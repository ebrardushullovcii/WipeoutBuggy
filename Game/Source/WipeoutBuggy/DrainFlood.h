#pragma once

#include "CoreMinimal.h"

class ARaceDirector;
class ARaceTrack;
class AStaticMeshActor;

/**
 * The race "Down the Drain": the flood pushes every car along, and the finish line floats away. Never compiled in the game yet, see art/race-drain/README.md.
 * On every other map there is no push, so the line that asks for it can stay in for all of them.
 */
class FDrainFlood
{
public:
	/** The flood's push on this car in cm/s2, along the road. Asked by FBuggySim::Step on the physics thread. */
	static FVector Push(const AActor* Car, const FVector& Velocity);

	/** In percent, except the limit (km/h) and the lead (m). */
	static double Strength, ForTheLast, Limit, Lead;
	static bool bFloats;

	/** Once a frame. */
	static void Tick(UWorld* World, float Dt);
	/** The finish floats off now, or goes back to where it was moored. */
	static void LetGo();
	static void PutBack();
	/** For the menu: how much the flood adds to the player's speed, and where the finish is. */
	static FString FlowText();
	static FString FinishText();

private:
	struct FCurrent { FVector Way = FVector::ZeroVector; float Extra = 0.f; };
	static FCriticalSection Guard;
	static TMap<const AActor*, FCurrent> Currents;
	static TWeakObjectPtr<AStaticMeshActor> Arch;
	static FTransform Home;
	static double Moored, At, Shown;
	static bool bLoose;
};
