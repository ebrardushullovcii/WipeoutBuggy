#pragma once

#include "CoreMinimal.h"

class ACrowd;
struct FSurfer;

/**
 * The surfers and the towers think 60 times a second, however fast the pictures come. In between, everybody glides to where they were going, so faster pictures cost no more thinking.
 *
 * - The car, its hits, its weapons, the clock and the camera still run in every picture. Whoever the car hits flies off in that same picture.
 * - Below about 65 pictures a second there's nothing to save, and everything runs once per picture, exactly like before.
 * - Only what's drawn glides. FSurfer::Pos is always where somebody really is, except between Show() and Hide(), where it's where they're seen.
 *   Everything that draws something on a surfer runs in between those two, so it sits right without knowing about any of this.
 * - What surfers and towers draw while they think, such as a beam, stays and glides along until they think again, see FPoolThinks.
 *
 * Someone may also think less often than that, for example far away: see Moves().
 */
struct FFightBeat
{
	/** How often a second. 0 is once per picture. */
	inline static float PerSecond = 60.f;

	/** How long the surfers and towers have to think for now, in seconds. 0 means not in this picture. RealDt is undilated display frame time (<= 0 falls back to Dt). */
	float Take(float Dt, float RealDt = 0.f);
	/**
	 * This one is about to move for so many seconds. Call it where Was is set.
	 * Next: when it moves again, for whoever skips some steps. Dt then has to be everything since the last time. 0 is with the next step.
	 */
	void Moves(FSurfer& S, float Dt, float Next = 0.f) const;
	/** After the surfers and towers have thought. */
	void End(ACrowd& Crowd) const;

	/** Puts everybody where they're seen in this picture, and back again. */
	void Show(ACrowd& Crowd) const;
	void Hide(ACrowd& Crowd) const;

	/** Resets accumulated beat state at round restart so passes and scenes stay deterministic. */
	void Reset();
	/** Number of think steps taken in this round (advances by 1 on every active step). */
	uint32 StepCount() const { return Steps; }
	bool IsGliding() const { return bGlides; }

private:
	friend class FRoundSave;
	/** Seconds that nobody has thought about yet, and the time of the last step. */
	float Left = 0.f, RealLeft = 0.f, SimStep = 1.f / 60.f;
	double At = 0.0;
	float Usual = 1.f / 60.f;
	uint32 Steps = 0;
	bool bGlides = false;
};

/** What a surfer needs to glide. Belongs to FFightBeat. */
struct FSurferGlide
{
	/** Where the last step began and ended, and how long it was. */
	FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
	float FromYaw = 0.f, ToYaw = 0.f, Long = 0.f, Next = 0.f;
	double At = -1.0;
	// ---- while they're shown
	bool bShown = false, bSeen = false;
	FVector Pos = FVector::ZeroVector, Was = FVector::ZeroVector, Seen = FVector::ZeroVector;
	float Yaw = 0.f, SeenYaw = 0.f;
};
