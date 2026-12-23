#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "BuggyTuning.generated.h"

/** How one kind of ground drives, relative to packed dirt. */
USTRUCT()
struct FBuggySurface
{
	GENERATED_BODY()

	UPROPERTY() float Grip = 1.f;
	UPROPERTY() float Accel = 1.f;
	UPROPERTY() float TopSpeed = 1.f;
	/** Rolling slowdown in m/sÂ² when coasting. */
	UPROPERTY() float Drag = 1.5f;
	/** Small bumps felt through the wheels, in cm. */
	UPROPERTY() float Rumble = 0.f;
};

/** Every number that shapes the driving. Lives in Config/DefaultBuggy.ini, so tuning needs no compile. Metres and seconds. */
UCLASS(Config = Buggy, DefaultConfig)
class UBuggyTuning : public UObject
{
	GENERATED_BODY()

public:
	// Engine
	UPROPERTY(Config) float TopSpeed = 21.f;
	UPROPERTY(Config) float ReverseSpeed = 9.f;
	UPROPERTY(Config) float EngineAccel = 13.f;
	UPROPERTY(Config) float BrakeAccel = 24.f;
	/** Space while driving straight. With steering it becomes a drift. */
	UPROPERTY(Config) float HandbrakeAccel = 15.f;
	/** How much of a hill's pull the engine cancels while on the throttle. */
	UPROPERTY(Config) float HillHelp = 0.6f;

	// Boost
	UPROPERTY(Config) float BoostTopSpeed = 26.4f;
	UPROPERTY(Config) float BoostAccel = 19.f;
	UPROPERTY(Config) float BoostSeconds = 3.2f;
	UPROPERTY(Config) float BoostAirAccel = 5.f;
	UPROPERTY(Config) float StartBoost = 0.5f;

	// Steering and grip
	UPROPERTY(Config) float SteerAngleSlow = 38.f;
	UPROPERTY(Config) float SteerAngleFast = 15.f;
	UPROPERTY(Config) float SteerResponse = 13.f;
	/** How quickly the body swings to follow the wheels. Zero leaves it all to the tyres. */
	UPROPERTY(Config) float TurnIn = 8.f;
	UPROPERTY(Config) float SideGrip = 29.f;
	UPROPERTY(Config) float GripStiffness = 11.f;
	/** How far below the centre of mass tyre forces act. Zero never leans, one leans like a real car. */
	UPROPERTY(Config) float LeanAmount = 0.28f;

	// Drift
	/** Slide angle with the stick held fully into the turn, in degrees. */
	UPROPERTY(Config) float DriftAngle = 40.f;
	/** How hard the path curves in a full drift, in m/s². */
	UPROPERTY(Config) float DriftTurn = 32.f;
	/** How eagerly the tail swings to its angle. */
	UPROPERTY(Config) float DriftSnap = 0.075f;
	/** The slide slows the car to this speed while the gas is down, and how eagerly it gets there. Higher brakes harder. */
	UPROPERTY(Config) float DriftHoldSpeed = 16.f;
	UPROPERTY(Config) float DriftBrake = 1.2f;
	UPROPERTY(Config) float DriftBoostPerSecond = 0.087f;

	// Suspension
	UPROPERTY(Config) float SpringHz = 1.65f;
	UPROPERTY(Config) float DampingIn = 0.32f;
	UPROPERTY(Config) float DampingOut = 0.26f;
	UPROPERTY(Config) float TravelUp = 0.24f;
	UPROPERTY(Config) float TravelDown = 0.27f;
	UPROPERTY(Config) float LandingAbsorb = 0.16f;
	UPROPERTY(Config) float AntiRoll = 0.35f;
	/** Tipping over sideways: the car leans freely up to FreeLean degrees, then gets pulled back onto its wheels. 0 turns the pull off. */
	UPROPERTY(Config) float RollGuard = 1.f;
	UPROPERTY(Config) float FreeLean = 16.f;

	// Air
	UPROPERTY(Config) float Gravity = 9.81f;
	/** True: gas flips forward and reverse flips backward. False: the other way round, like Hill Climb Racing. */
	UPROPERTY(Config) bool bGasFlipsForward = true;
	/** Fastest flip, in radians per second, how quickly holding the key builds up to it, and how quickly the other key stops it. */
	UPROPERTY(Config) float FlipRate = 6.8f;
	UPROPERTY(Config) float FlipBuild = 15.f;
	UPROPERTY(Config) float FlipStop = 30.f;
	/** Shorter jumps than this never flip, because a whole turn doesn't fit. In seconds. */
	UPROPERTY(Config) float FlipMinAir = 1.1f;
	UPROPERTY(Config) float RightingRate = 5.5f;
	/** A and D in the air: how fast the nose turns and how fast the flight path bends, in radians per second. */
	UPROPERTY(Config) float AirLean = 0.9f;
	UPROPERTY(Config) float AirTurn = 0.4f;

	// Rewards, as a share of a full boost bar
	UPROPERTY(Config) float FlipReward = 0.13f;
	UPROPERTY(Config) float SpinReward = 0.10f;
	UPROPERTY(Config) float AirReward = 0.03f;
	UPROPERTY(Config) float ComboPower = 1.75f;

	// Ground
	UPROPERTY(Config) FBuggySurface Dirt;
	UPROPERTY(Config) FBuggySurface Grass;
	UPROPERTY(Config) FBuggySurface Sand;
	UPROPERTY(Config) FBuggySurface Mud;
	UPROPERTY(Config) FBuggySurface Water;
	UPROPERTY(Config) FBuggySurface Wood;

	// Camera
	UPROPERTY(Config) float CamDistance = 6.6f;
	UPROPERTY(Config) float CamHeight = 2.9f;
	UPROPERTY(Config) float CamFov = 78.f;
	UPROPERTY(Config) float CamFovFast = 94.f;
	UPROPERTY(Config) float CamFovBoost = 104.f;
	UPROPERTY(Config) float CamTurn = 4.2f;
	UPROPERTY(Config) float CamShake = 1.f;

	/** How many dust, splash and flame bits may exist at once. Lower it for weaker machines. */
	UPROPERTY(Config) int32 MaxPuffs = 420;

	static const UBuggyTuning& Get() { return *GetDefault<UBuggyTuning>(); }
};
