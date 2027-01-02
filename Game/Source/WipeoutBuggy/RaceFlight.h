#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RaceFlight.generated.h"

class ACameraActor;
class APlayerController;
class ARaceDirector;
struct FRacer;
namespace Sign { class FPainter; }

/**
 * Two short camera flights: over the start grid before the first countdown, and around the winner behind the result.
 * It only watches the director and never tells it anything, so restarting, starting midway or leaving at any moment ends a flight by itself.
 * A paused game stops it in the air, like everything else.
 */
UCLASS()
class ARaceFlight : public AActor
{
	GENERATED_BODY()

public:
	ARaceFlight();
	/** Once per level, when the director is there and everyone stands on the grid. */
	static void Begin(ARaceDirector* Race);
	static ARaceFlight* Of(const UWorld* World);
	/** Back to the car at once, for a race that starts anew. */
	static void End(const UWorld* World) { if (ARaceFlight* F = Of(World)) F->Stop(); }
	/** It flies over the grid before the start, and a tap ends that. */
	static bool OverGrid(const UWorld* World) { const ARaceFlight* F = Of(World); return F && F->Flight == EFlight::Grid; }
	/** Paints the flight's own words. True while the signs for driving should stay away. */
	static bool Paint(const Sign::FPainter& P, const UWorld* World, float W, float H);

	virtual void Tick(float Dt) override;

	/** For the F1 menu: back to the grid and over it once more. */
	void Again();
	/** For the F1 menu: around whoever is in front, without finishing first. Once more stops it. */
	void CircleLeader();

	// From the F1 menu
	static inline bool bGrid = true, bWinner = true, bRoom = true;
	static inline float GridSeconds = 4.f, Turn = 16.f, Distance = 6.5f, Height = 2.2f;

private:
	enum class EFlight : uint8 { None, Grid, Winner, Leader };

	void StartGrid();
	void StartCircle(EFlight Kind, int32 Who);
	void Stop();
	void FlyGrid(float Dt);
	void FlyAround(float Dt);
	/** Finished rivals drive through each other, so nobody blocks the line, and come to rest on the same few metres. Whoever stands in the winner stays out of the picture until this flight ends. */
	void MakeRoom(const AActor& Who);
	bool Skipped() const;
	/** Puts the camera there and looks through it. */
	void Place(const FVector& Eye, const FQuat& Turned, float Fov);
	/** The same spot, but in front of whatever stands between it and what it looks at, and above the ground. */
	FVector Free(const FVector& Eye, const FVector& Look) const;
	APlayerController* Player() const;

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	UPROPERTY() TObjectPtr<ACameraActor> Eyes;
	EFlight Flight = EFlight::None;
	bool bCircled = false, bFromCar = false;
	int32 Star = -1;
	TArray<TWeakObjectPtr<AActor>> Away;
	float Age = 0.f, Angle = 0.f, Reach = 0.f, Aside = 0.f;
};
