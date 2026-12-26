#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
class FPropArt;

/** What the F1 menu can change about Whistler, what test drives want to know, and the four places where he reaches into the rest of the round. */
struct FWhistler
{
	static inline bool bRemoteRings = true;
	/** How fast his lifeguards run, and how far they throw surfers, in percent. */
	static inline float Pace = 100.f, Throw = 100.f;
	/** Does everything he can, once, as soon as somebody is there. */
	static inline bool bNow = false;
	/** Crowd carriers and bosses do what art/big-enemy-moves made for them. Off, they hang there like everybody else, as before. */
	static inline bool bOwnMoves = true;
	/** How much The Big Hunk can take before he lets go of a boss, in percent. Counts for the next one of him. */
	static inline float Hunk = 100.f;
	/** How many surfers were carried off, rings thrown, towers patched up, rides taken, and wrecks brought back. */
	static inline int32 Carried = 0, Rings = 0, Repairs = 0, Rides = 0, Rescues = 0;

	/** Your car is at zero. True when a helicopter comes for it, and then it isn't over. For ARoundGame::HurtCar. */
	static bool Rescue(ARoundGame& Round);
	/** The next wreck will be fetched again, for the F1 menu. */
	static void RescueAgain(ARoundGame& Round);
	/** For the F1 menu: puts a crowd carrier or a boss on the road next to the closest one of him, and a lifeguard gets hold of him at once. Gives back why not, or nothing. */
	static FString Try(ARoundGame& Round, const ATowerActor& Tower, FName Enemy);
	/** At most as many of him as the map has places where enemies come in. For ARoundGame::Fits. */
	static bool Room(const ARoundGame& Round, FName Type);
	/** Share of the damage a tower takes, with life jackets nearby. For ATowerActor::HurtTower. */
	static float Jackets(const ATowerActor& Tower);
	/** All his lifeguards, for this frame. Has to be called between Begin and End of the props, so in AArsenal::Draw. */
	static void Draw(ARoundGame& Round, FPropArt& Art);
};
