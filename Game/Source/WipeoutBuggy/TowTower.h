#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;

/**
 * The tow truck takes a tower to another square, with everything it has. The trick button does it while the truck stands next to one, and the sign on the screen says so.
 * On the hook the tower is switched off: it doesn't shoot or help, nobody attacks it and it can't be upgraded or merged. Its old square stays taken until it's set down.
 * So the round always knows where it belongs: a saved round, the end of the round, another car or anything else that goes wrong finds it at home.
 * What hangs on the hook is only a small picture of it. Reach is TowerBonusRadius in data/car_extras.csv.
 */
struct FTow
{
	/** The trick button. True when it was about a tower, so there is no trick. */
	static bool Press(ARoundGame& Round);
	/** Every step of a round that isn't over. */
	static void Advance(ARoundGame& Round);
	/** Marks the free squares. Every frame, also while paused. */
	static void Draw(ARoundGame& Round);
	/** Back to its square, wherever the truck is. Quiet when nothing hangs there. */
	static void PutBack(ARoundGame& Round);
	/** Another round, whose towers are all new. */
	static void Forget();
	/** What the button does right now, or nothing when it's the trick's turn. bReady is false while there is no square close enough. */
	static FString Sign(const ARoundGame& Round, bool& bReady);
	static ATowerActor* Load();
	/** The small one that hangs on the hook in its place, for whoever draws a tower that has no meshes of its own. Not one of the round's towers. */
	static ATowerActor* Picture();
	/** May this one be hooked up? Why says what's in the way. */
	static bool CanHook(const ARoundGame& Round, const ATowerActor& T, FString* Why = nullptr);
	/** For tests and the F1 menu: right now, however far the truck is. */
	static bool Hook(ARoundGame& Round, ATowerActor& T);
	static bool SetDown(ARoundGame& Round, int32 Site);
	/** The closest square it may stand on, its old one too. */
	static int32 Square(const ARoundGame& Round, float& AwayCm);

	/** For the F1 menu: whether it's possible at all, how tall the tower on the hook is in m, how many surfers close by leave the button to the trick, and whether light marks the free squares. */
	static inline bool bOn = true, bLights = true;
	static inline float Tall = 3.f, Crowd = 5.f;
};
