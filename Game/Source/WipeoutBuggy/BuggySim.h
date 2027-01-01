#pragma once

#include "CoreMinimal.h"
#include "BossForces.h"
#include "BuggyTuning.h"
#include "MapForces.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

enum class EBuggyGround : uint8 { Air, Dirt, Grass, Sand, Mud, Water, Wood };

struct FBuggyInput
{
	float Throttle = 0.f; // -1 brake or reverse, 1 gas
	float Steer = 0.f;
	bool bBoost = false;
	/** Handbrake on the ground, and a drift together with steering. Does nothing in the air. */
	bool bDrift = false;
};

// Track the button, not fuel availability. Refilling an empty tank while holding boost isn't a new press.
struct FFlipBoost
{
	bool bHeld = false, bDive = false;

	bool Update(bool bPressed, bool bTurningDown, bool bTight, int32 Mode, bool bAllowDive)
	{
		bDive = bTurningDown && bPressed && (bDive || !bHeld);
		bHeld = bPressed;
		return !bTurningDown || Mode == 0 || (Mode == 1 && (!bTight || (bAllowDive && bDive)));
	}
};

struct FBuggyWheelState
{
	/** Height of the wheel above its fully drooped position, in cm. */
	float Lift = 0.f;
	float SpinSpeed = 0.f;
	float Load = 0.f;
	bool bGrounded = false;
	FVector Contact = FVector::ZeroVector;
	FVector Normal = FVector::UpVector;
	EBuggyGround Ground = EBuggyGround::Air;
};

/** One finished jump, sent to the game when the wheels touch down. */
struct FBuggyLanding
{
	float AirTime = 0.f;
	float Impact = 0.f;
	float Distance = 0.f; // horizontal displacement, metres
	static inline float BigAirMetres = 15.f;
	bool BigAir() const { return AirTime >= 1.4f && Distance >= BigAirMetres; }
	float Flips = 0.f; // turns, positive is a front flip
	float Spins = 0.f; // turns
	bool bClean = false;
	bool bTrickHeld = false;
};

struct FBuggyState
{
	FBuggyWheelState Wheels[4];
	FVector Velocity = FVector::ZeroVector;
	FVector AngularVelocity = FVector::ZeroVector;
	FVector GroundNormal = FVector::UpVector;
	EBuggyGround Ground = EBuggyGround::Air;
	float SteerAngle = 0.f;
	float ForwardSpeed = 0.f;
	/** Sideways angle between where the car points and where it goes, in degrees. */
	float SlipAngle = 0.f;
	float Boost = 0.f;
	float AirTime = 0.f;
	float AirFlips = 0.f;
	float AirSpins = 0.f;
	float HighUp = 0.f;
	float WaterDepth = 0.f;
	/** How much of its top speed the ground allows. In the air it stays what it was. */
	float GroundPace = 1.f;
	int32 GroundedWheels = 0;
	bool bBoosting = false;
	bool bDrifting = false;
	bool bSpinning = false;
	uint32 Steps = 0;
};

/** The driving model. Runs on the physics thread at a fixed rate, one step per call. */
class FBuggySim
{
public:
	// Set up once
	FVector Mounts[4]; // wheel centres at rest, in body space, cm
	float Radii[4] = { 49.f, 49.f, 57.f, 57.f };
	const UWorld* World = nullptr;
	const AActor* Self = nullptr;
	/** Other racers. Their roofs don't count as ground for the wheels. */
	TArray<const AActor*> Others;
	float WaterLevel = 0.f;

	void Step(float Dt, Chaos::FRigidBodyHandle_Internal& Body, const FBuggyInput& In, const UBuggyTuning& T);

	/** Hands over landings since the last call. */
	bool TakeLanding(FBuggyLanding& Out);
	void AddBoost(float Amount) { State.Boost = FMath::Clamp(State.Boost + Amount, 0.f, 1.f); }
	void ClearAir();
	/** Clears transient motion, suspension, drift, spin and wall state on teleport/place, keeping boost and round modifiers. */
	void ResetMotion(const FVector& Vel, float SignedForward, bool bKeepSteering = false);
	/** Full reset for a fresh round or race start in the same process. */
	void ResetAll(bool bForRound = false);
	/** Hit by something: whole turns on the spot while it keeps sliding forward, with no control until it ends. */
	void SpinOut(float Seconds, int32 Turns, float Side) { SpinTime = SpinLength = Seconds; SpinTurn = Turns * 2.f * PI * (Side < 0 ? -1.f : 1.f); }
	bool IsSpinning() const { return SpinTime > 0.f; }
	/** Multiplies the car's speed along the ground, for running into things. */
	void ScaleSpeed(float By, float Least) { SpeedScale *= By; SpeedFloor = Least; }
	/** The body touched something. The normal points away from what it hit. */
	void Scrape(const FVector& Away) { bScraped = true; WallNormal = Away; WallTime = 0.12f; }
	/** In rounds the car keeps sliding along a wall unless it hits nearly head-on. In races steering always chooses the way round. */
	static constexpr float RoundHeadOn = 15.f;
	static inline float HeadOn = RoundHeadOn;
	float SlideAngle() const { return bInRound ? HeadOn : 90.f; }

	/** For the F1 menu: a flip only starts if there is time to finish it. */
	static inline bool bOnlyWhatFits = true;
	/** Boost while the nose of a flipping car points down. 0 pushes, 1 waits only if the flip is short on time, 2 always waits, which flies a lot farther. */
	static inline int32 BoostInFlips = 1;
	static inline bool bTapToDive = true;

	/** Along and Into are speeds along the road and into it at touchdown, in m/s.
	 * Keep the bounce of a shallow jump, even when the car is slow. At high
	 * speed leave the suspension alone even after a steep fall. */
	static inline float CalmLanding = 1.f, CalmFrom = 5.f, CalmUntil = 14.f;
	static float CalmAt(float Along, float Into)
	{
		const float Full = FMath::Min(CalmFrom, Into * .6f);
		const float End = FMath::Min(CalmUntil, Into * 1.6f);
		return FMath::Clamp(CalmLanding, 0.f, 2.f) * (1.f - FMath::SmoothStep(Full, FMath::Max(End, Full + .1f), Along));
	}

	FBuggyState State;
	/** Share of gravity that counts while no wheel touches the ground. */
	float AirGravity = 1.f;
	/** The flying circus: gas pushes, steering turns, and the car keeps this height. */
	bool bFly = false;
	float FlyZ = 0.f;
	/** A little help with steering, for example onto a ramp. Turns in radians a second, on top of the wheels. */
	float Guide = 0.f;
	/** From a boss: butter under the wheels, wind, a mouse that breathes in. Does nothing as long as no boss does. */
	FBossForces Boss;
	/** Driving through something thick, like standing corn: the share of its top speed and push that is left, also with boost. 1 is nothing in the way. */
	float Through = 1.f;
	/** From the big tank: seconds on top of the tuning, and how much more every reward gives. */
	float ExtraBoostSeconds = 0.f, BoostGain = 1.f;
	/** Share of a full tank a second for driving at good speed, and for each metre of a clean jump beyond JumpFrom. Only defence rounds set them, so races stay as they are. */
	float DriveRefill = 0.f, JumpRefill = 0.f;
	/** Good speed: the refill starts at the first share of the car's own top speed and is full from the second. */
	static constexpr float RefillFrom = 0.5f, RefillFull = 0.9f, JumpFrom = 8.f, JumpMost = 0.3f;
	/** What a clean jump of so many metres fills. Suspension is the car's AirReward against the usual one. */
	static float ForJump(float Far, float Each, float Suspension) { return FMath::Min(FMath::Max(Far - JumpFrom, 0.f) * Each * Suspension, JumpMost); }
	/** From a trick: this many times its top speed and push. Boost gets half of it. 1 for as long as no trick asks. */
	float Pace = 1.f;
	/** From the map: a ship that leans, belts, the moon. Does nothing on all other maps. */
	FMapForces Place;
	/** Metres above whatever is below. Measured a few times a second while the car is in the air. */
	float MetresUp() const { return HighUp; }
	/** Seconds until the car comes down, as far as its flight path tells. 10 when nothing is in sight. */
	float LandsIn() const { return GroundEta; }
	/** With fingers: a first flip may still start with so many seconds left. 0 as with keys. */
	float FlipLate = 0.f;
	/** How fast the first flip of a jump may turn, at most, to still be allowed to start. */
	float FirstFlip(const UBuggyTuning& T) const
	{
		const float Usual = FMath::Max(T.FlipRate, 2.f * PI / FMath::Max(FMath::Max(T.FlipMinAir, Place.FlipMinAir) - 0.2f, 0.3f) * 1.04f);
		return FlipLate > 0.f ? FMath::Max(Usual, 2.f * PI / FMath::Max(FlipLate - 0.2f, 0.6f)) : Usual;
	}
	/** So many seconds must be left for a flip to start. The same numbers as in Air(). */
	float FlipNeeds(const UBuggyTuning& T) const
	{
		return 2.f * PI / FirstFlip(T) + 0.2f;
	}

private:
	friend struct FRaceMoment;
	friend struct FBuggyMoment;
	bool bInRound = false;
	void Air(float Dt, Chaos::FRigidBodyHandle_Internal& Body, const FBuggyInput& In, const UBuggyTuning& T);
	const FBuggySurface& Surface(EBuggyGround G, const UBuggyTuning& T) const;

	float PrevLift[4] = {};
	float RumblePhase = 0.f;
	float ClimbSpeed = 0.f;
	float LandGrace = 0.f;
	/** Seconds since the last landing, for the grip that helps back on the line. */
	float SinceLanding = 100.f;
	/** SideGrip with what a landing adds right now. */
	float GripNow(const UBuggyTuning& T) const
	{
		if (T.LandingGrip <= 0.f || SinceLanding >= T.LandingGripSeconds) return T.SideGrip;
		return T.SideGrip * (1.f + T.LandingGrip * (1.f - SinceLanding / T.LandingGripSeconds));
	}
	/** Seconds after a landing in which the springs may still throw the car up again. */
	float CalmTime = 0.f, LandingCalm = 0.f;
	FVector Takeoff = FVector::ZeroVector;
	float GroundEta = 10.f, HighUp = 0.f; // metres above whatever is below, while in the air
	FVector EtaNormal = FVector::UpVector;
	int32 EtaCountdown = 0;
	bool bAirborne = false;
	bool bTrickHeld = false, bHurry = false;
	FFlipBoost FlipBoost;
	bool bScraped = false;
	bool bBailed = false;
	float DriftSide = 1.f;
	float DriftExit = 0.f;
	float SpinTime = 0.f, SpinLength = 1.f, SpinTurn = 0.f;
	float OtherWay = 0.f; // seconds the player has steered against the slide
	float DriftLean = 1.f; // where the weight is while sliding, from -1 left to 1 right
	FVector WallNormal = FVector::ZeroVector;
	float WallTime = 0.f;
	float WallSide = 0.f;
	float SpeedScale = 1.f, SpeedFloor = 0.f;
	TArray<FBuggyLanding> Landings;
};
