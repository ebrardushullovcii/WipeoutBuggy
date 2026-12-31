#pragma once

#include "CoreMinimal.h"

class ARoundGame;

/**
 * Waves that start by themselves, one after the other. What that means for everything that used to hang on the break is in docs/nonstop-waves.md.
 *
 * A wave counts as done when everybody has landed and at most the chosen share of them is left. A few seconds later the next one comes, and whoever is left fights on beside it.
 * With more left the next wave waits, so a bad wave can't pile up into a hopeless one. It also waits for a boss, and the last wave is only won when everybody is beaten.
 */
class FNonstop
{
public:
	/** The player's own choice, from the settings and the F1 menu. */
	static inline bool bOn = true;
	/** Robot players have no menu, so they ask for it themselves. Tests that press the button for every wave turn it off. */
	static inline bool bRobots = false, bByHand = false;
	/** From the F1 menu: the next wave waits for a boss. */
	static inline bool bWaitsForBoss = true;

	/** Whether this round starts its waves by itself. */
	static bool Runs(const ARoundGame& Round);
	/** A wave is on, or it's one of the few seconds between two of them. For things that only work in a fight. */
	static bool InAction(const ARoundGame& Round);
	/** Few enough are left, so the wave counts as done although somebody is still there. */
	static bool IsNearlyOver(const ARoundGame& Round);

	/** Numbers of data/rules.csv that the F1 menu can change. */
	static float Num(FName Name);
	static void SetNum(FName Name, float To);

	// ---- the countdown of one round. It runs on the round's own time, so building, chests and the pause menu stop it.
	/** Long before the first wave and whenever a round goes on after a rest, so there is time to build something. */
	void Wait(bool bLong);
	/** Only play time counts. Existing riders keep moving after a pause. */
	void Resume(double Now, bool bLeftBuild);
	bool CanSendRiders(double Now) const;
	/** Right after building, a chest or a pause nobody sets off on a board. */
	bool IsQuiet(double Now) const { return Now - LastResume < Num("SurfQuiet"); }
	void Announce(double Now, int32 Count) { LastRide = Now; Riders = Count; }
	int32 Warning(double Now) const { return Now >= LastRide && Now - LastRide < Num("SurfWarning") ? Riders : 0; }
	/** True when the next wave should start now. */
	bool Advance(ARoundGame& Round, float Dt);
	float Left() const { return float(Seconds); }
	/** From 1 down to 0. */
	float Share() const { return float(Seconds / FMath::Max(Whole, 0.1)); }

private:
	friend class FRoundSave;
	double LastResume = -1000., LastRide = -1000.;
	int32 Riders = 0;
	double Seconds = 0.0, Whole = 1.0;
};
