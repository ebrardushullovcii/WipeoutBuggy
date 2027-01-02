#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "TideRace.h"
#include "TideRaceWorld.generated.h"

class ABuggyPawn;
class ACameraActor;
class ATideCrew;
class UCapsuleComponent;
struct FTideBoard;

/**
 * The races between the waves, in 3D: the gates, and a real car at its real size. The toy car of the board is three times as big and drives by the rules of the match.
 * This one is the car from the driving maps, with its physics, its camera and its sound. It stands at the start when a race begins and is gone when the camera is back above the island.
 * The player's keys go to the board as always, and the board passes them on. Nobody takes over the player or the menus for it.
 */
UCLASS()
class ATideRace : public AActor
{
	GENERATED_BODY()

public:
	ATideRace();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;
	/** After the camera above the island has found its place: from there down behind the car, or back up. */
	void See(ACameraActor& Eye, float Dt);
	/** Something real drives right now, or the camera is still on its way back. */
	bool Busy() const { return Near > 0.f || Buggy != nullptr; }
	/** Where the camera behind the real car is, once it is down there. */
	bool Sees(FVector& From) const { From = Lens.GetLocation(); return Near > .7f && Buggy; }
	ABuggyPawn* Car() const { return Buggy; }
	/** Of the match's crew, whose effects light up the gates. */
	TWeakObjectPtr<ATideCrew> Crew;

	// For F1
	static inline float FlySeconds = 1.5f, Lingers = 1.8f, ArchHigh = 7.5f, Thick = .62f, PopSeconds = .2f;
	static inline bool bRealCar = true, bColumn = true, bFenders = true;

private:
	void Arrive(FTideBoard& B);
	void Leave(FTideBoard& B);
	void PutBack(const FTideBoard& B);
	void Report(FTideBoard& B);
	/** A round wall as wide as the stage of every tower, only for the car and only for as long as it drives. It slides along them as along every wall of the main game. */
	void Fence(const FTideBoard* B);
	void Gates(const FTideBoard& B);
	FVector Ground(Tide::Point At, double Up = 0) const;
#if !UE_BUILD_SHIPPING
	void Test(FTideBoard& B, float Dt);
	struct FTest { bool bOn = false; int32 Island = 0, Last = 0, Course = 0, Wait = 0, Shot = 0; float Time = 0.f, NextShot = 0.f; FString Tag; } Try;
#endif
	UPROPERTY() TObjectPtr<ABuggyPawn> Buggy;
	UPROPERTY() TArray<TObjectPtr<UCapsuleComponent>> Fenders;
	/** 0 is above the island and 1 behind the car. */
	float Near = 0.f, After = 0.f, Clock = 0.f;
	FVector Focus = FVector::ZeroVector;
	FTransform Lens;
	float LensFov = 75.f;
	enum { Mustard, Glowing, White, Teal, Green, Black, Colors };
	FInstancePool Balls[Colors], Tubes[Colors];
	bool bPools = false;
	/** The last gate that has burst. */
	int32 Popped = 0;
};
