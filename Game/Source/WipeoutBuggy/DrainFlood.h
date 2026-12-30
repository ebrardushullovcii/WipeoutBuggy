#pragma once

#include "CoreMinimal.h"

class ARaceDirector;
class ARaceTrack;
struct FRacer;
class AStaticMeshActor;

/**
 * The race "Down the Drain": the flood pushes every car along, and the finish line floats away. See art/race-drain/README.md.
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
	/** Updates Limit and the physics-thread copy under Guard. */
	static void SetLimit(double To);

	/** How the water looks, in percent: how fast it runs, how white and how rough it is, and how fast the drain's toys go round. */
	static double Speed, Whites, Ripple, Spin;
	static bool bSpray;
	/** Whether this car drives on the flood, so its wheels throw up water instead of dust. */
	static bool Wets(const AActor* Car);

	/** Once per race frame, including drives with no window or F1 menu. */
	static void Tick(const ARaceDirector& Race, float Dt);
	/** Forget this course's actors before another level can reuse their addresses. */
	static void Clear();
	/** Looks up the funnel under every toy that circles in the drain, if that hasn't been done for this track. When says where it was asked from, for the log. */
	static void MeasureToys(const ARaceTrack& Track, const TCHAR* When);
	/** The finish floats off now, or goes back to where it was moored. */
	static void LetGo();
	static void PutBack();
	/** For the menu: how much the flood adds to the player's speed, and where the finish is. */
	static FString FlowText();
	static FString FinishText();

private:
	friend struct FRaceMoment;
	struct FCurrent { FVector Way = FVector::ZeroVector; float Extra = 0.f; };
	static FCriticalSection Guard;
	static TMap<const AActor*, FCurrent> Currents;
	static double PushLimit;
	static TWeakObjectPtr<AStaticMeshActor> Arch;
	static FTransform Home;
	static double Moored, At, Shown;
	static bool bLoose;

	/** Something that circles in the drain: the ferry, the piano, the boots. Its height comes from the funnel under it, looked up once. */
	struct FToy { TWeakObjectPtr<AStaticMeshActor> Actor; FTransform Home; double Radius = 0, Angle = 0; TArray<float> High, Slope; };
	static TArray<FToy> Toys;
	static double Turned;
	static void MoveToys(const ARaceTrack& Track, const TArray<FRacer>& Racers, float Dt);
	static void LookAt(UWorld* World);
};
