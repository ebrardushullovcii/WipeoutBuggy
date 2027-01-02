#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Pieces that wear one shared paint instead of many, so they need far fewer drawing orders. Tools/build_one_paint.py makes them.
 * The pieces they replace stay in the game, so the F1 menu and the speed test can switch between the two while playing.
 */
struct FOnePaint
{
	enum EWhat : uint8 { Car, Plants, Tank, Ground, People, Rivals, Count };

	/** Switches one group in every game world that's open. Does nothing, and says so once, if its pieces were never built. */
	static void Set(EWhat What, bool bOn);
	static bool IsOn(EWhat What) { return bIsOn[What]; }
	/** For whatever was made or changed since the last time: a new round, a new car. Call it after a car put its model on. */
	static void Refresh(UWorld* World);
	/** Which version of its models every car wears, the rivals' too: 0 the one that fits the distance, 1 always the full one, 99 always the lightest. */
	static void SetOnlyCar(int32 Which);
	/** FPlantDraw has put the same plants into another component. What the old one wore before belongs to the new one now, so switching back still finds it. */
	static void Swapped(const class UStaticMeshComponent* Old, class UStaticMeshComponent* New);

private:
	static inline int32 OnlyCar = 0;
	// The buggy and the tank are on, and on phones the spectators of a race: 3 drawing orders in place of 51. The plants wait until the flowers far away stay (seen on the coast), the ground until somebody has seen it in motion.
	static inline bool bIsOn[Count] = { true, false, true, false, bool(PLATFORM_IOS) };
};
