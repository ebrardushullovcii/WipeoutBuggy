#pragma once

#include "CoreMinimal.h"
#include <atomic>

/**
 * The cruise ship leans: gravity turns, the ground stays as it is. Never compiled in the game yet, see art/map-ship/README.md.
 * Everything here is zero on every other map, so the lines that ask for it can stay in for all of them.
 */
class FShipLean
{
public:
	/** Degrees right now. Above zero port is the low side: +Y on the map, -Y in the game. */
	static float Angle() { return Now.load(std::memory_order_relaxed); }
	/** Sideways pull along the game's Y, in cm/s2, for whatever has no wheels of its own to hold on with. Any thread may ask. */
	static float Pull() { return -981.f * FMath::Sin(FMath::DegreesToRadians(Angle())); }
	/** How much faster somebody walks who goes this way, 1 on level ground. Way is a direction in the game's X and Y. */
	static float Walk(const FVector2f& Way) { return 1.f - Crowd / 100.0 * FMath::Clamp(Angle() / 6.f, -1.f, 1.f) * Way.Y; }
	/** How far the picture tilts, in degrees, for a camera that looks along this direction. */
	static float Roll(const FVector& Look) { return Angle() * Look.GetSafeNormal2D().X * Picture / 100.0; }

	static double Degrees, Every, Crowd, Picture, Throw, Bounce;

	/** Once a frame. Leans on its own, bounces the car off the rail and throws it back when it falls into the net. */
	static void Tick(UWorld* World, float Dt);
	/** Leans at once, to port (1) or starboard (-1). */
	static void Start(int32 Side);

private:
	static std::atomic<float> Now;
	static double Clock;
	static int32 Low;
	static float NetPause, RailPause;
};
