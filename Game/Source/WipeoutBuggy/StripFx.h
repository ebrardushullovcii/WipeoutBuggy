#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"

class ABuggyPawn;
class ASea;
enum class EFxLook : uint8;

/**
 * What the game shows with picture strips instead of little balls. Every function that takes the place of balls returns true when it did,
 * so the caller can leave them out: if (!StripFx::Splash(...)) { the balls }. Without imported pictures they all return false and nothing changes.
 */
namespace StripFx
{
	/** AFxField::Splash: shots that land, waves that roll by, surfers who get hit. Heat stays with the balls. */
	bool Splash(const UObject* Where, const FVector& At, float Power, EFxLook Look, const FVector& Drift, TOptional<float> KnownGroundZ = {});
	/** The car drives into water. At is on its surface. */
	bool CarHitsWater(const ABuggyPawn* Car, const FVector& At, const FVector& Velocity, float Power);
	/** The personal wave has run as far as it gets and breaks. Reach in cm, Yaw and Arc in degrees. Floor finds the ground at a place. */
	bool WaveBreaks(const UObject* Where, const FVector& Middle, float Yaw, float Arc, float Reach, TFunctionRef<float(const FVector2f&)> Floor);

	// ---- Ready to use for weapons and towers. Size 1 is a strike 12 m tall, an explosion about 5 m wide, a fire of 2 m.
	void Strike(const UObject* Where, const FVector& At, float Size = 1.f, FName Paint = "Storm");
	void Explode(const UObject* Where, const FVector& At, float Size = 1.f);
	void Burn(const UObject* Where, const FVector& At, float Size = 1.f, float Seconds = 3.f, FName Paint = "Fire");
	/** For one frame, like AFxField::Bolt. Clock keeps it moving. */
	void Bolt(const UObject* Where, const FVector& From, const FVector& To, float Clock, FName Paint = "Teal", float Size = 1.f);
	/** So many cm long is a boost jet of size 1, from the pipe to its tip. */
	constexpr float JetLength = 173.f;
	void Boost(const UObject* Where, const FVector& Pipe, const FVector& Way, float Clock, float Blue, float Size = 1.f, float Width = 1.f);
}

/** Spray, sand and mud from the wheels. The car keeps one of these. */
struct FWheelStrips
{
	/** Every frame, also in the air, so the spray can fade. */
	void Advance(const ABuggyPawn* Car, const ASea* Sea, float Dt);
	/** True when strips take the place of the balls on this ground. */
	static bool Covers(const UObject* Where, EBuggyGround Ground);

private:
	float Wet[4] = {};
	FVector Spot[4] = { FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector };
	float Rest[4] = {};
	float Clock = 0.f;
};
