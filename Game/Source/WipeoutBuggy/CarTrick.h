#pragma once

#include "CoreMinimal.h"

/** The three tricks in CarTricksMore.cpp are hooked in. */
#define WB_MORE_TRICKS 1

class ARoundGame;
class FPropArt;
struct FBuggyLanding;
struct FSurfer;

/**
 * One trick button, and every car does something else with it. Numbers and words are in data/car_extras.csv.
 * The driving itself never changes: a trick only decides what happens to the crowd around the car.
 */
class FCarTrick
{
public:
	/** A new round, or another car. */
	void Reset(FName Car);
	/** The button. False when the trick isn't ready, or this is no place for it. */
	bool Press(ARoundGame& Round);
	void Advance(ARoundGame& Round, float Dt);
	/** A surfer is where the car is. True when the trick deals with it, so nobody gets rammed. */
	bool Meets(ARoundGame& Round, FSurfer& S);
	void Landed(ARoundGame& Round, const FBuggyLanding& L);

	/** True while a belly flop comes down and for a moment after, when its crater is in the game: the meteor landing then leaves its footprint out. */
	bool FlopLandsNow() const;
	bool Exists() const { return !Kind.IsNone(); }
	bool Flopping() const { return bOn && Kind == "BellyFlop"; }
	bool Surfing() const { return bOn && Kind == "CrowdSurf"; }
	bool IsOn() const { return bOn; }
	FName CarName() const { return Car; }
	/** The round is over in the middle of it. */
	void Drop(ARoundGame& Round) { if (bOn) Stop(Round); }
	/** Refills from 0 to 1. While the trick runs it empties. */
	float Charge() const;
	const TCHAR* Title() const;
	/** How much faster the weapons fire right now, from a wheelie. 0.5 is 50%. */
	float FireRate() const;
	/** The chain, the giant scoop and what is left of it. Every frame, also while paused. */
	void Draw(ARoundGame& Round, FPropArt& Art);
	/** Changes when somebody pressed too early, so the sign can shake. */
	int32 Refused = 0;
	int32 Used = 0;

	/** For the F1 menu. */
	static inline FName Forced;
	static inline float RestScale = 1.f, LengthScale = 1.f, PowerScale = 1.f;
	/** How much of a belly flop's circle lies under the truck. Below 0 it's TrickValue from data/car_extras.csv. */
	static inline float BellyShare = -1.f;
	static float BellyInTable();
	/** How high the belly flop hops from the ground, in m. 0: it needs a jump first. And how often it comes down at most, below 0 TrickSlams from the table. */
	static inline float HopHigh = 4.f, SlamsAtMost = -1.f;
	static float SlamsInTable();
	/** What a real jump before the belly flop adds: with all of it the first landing hits twice as hard and 40% wider, it bounces twice as high, and once more. 0 is off. */
	static inline float JumpAdds = 1.f;
	void MakeReady() { Rest = 0.f; }
	/** On to the next part of a wheelie, a hammer throw or a dropped scoop. */
	void HurryUp();
	/** The trick itself, when it is one from NewCarTricks.cpp. */
	class FNewCarTrick* Newer() const { return New.Get(); }
	/** Speed in m/s a wheelie needs to start. */
	static inline float WheelieFrom = 6.f;

private:
	void Stop(ARoundGame& Round);
	float Share(const FSurfer& S) const;
	/** The belly flop: up towards the best crowd in reach, down, and up again as long as somebody was under it. */
	void Hop(ARoundGame& Round);
	void Slam(ARoundGame& Round);

	// ---- in CarTricksMore.cpp
	void StartWheelie(ARoundGame& Round);
	void AdvanceWheelie(ARoundGame& Round, float Dt);
	void StopWheelie(ARoundGame& Round);
	void StartHammerThrow(ARoundGame& Round);
	void AdvanceHammerThrow(ARoundGame& Round, float Dt);
	void StopHammerThrow(ARoundGame& Round);
	void StartDroppedScoop(ARoundGame& Round);
	void AdvanceDroppedScoop(ARoundGame& Round, float Dt);
	void StopDroppedScoop(ARoundGame& Round);
	/** What stays for a moment after a trick is over: the splat, or the rider on his back. */
	void AdvanceLeftovers(ARoundGame& Round, float Dt);
	void ForgetMore();
	float Value = 0.f;
	TSharedPtr<struct FTrickMore> More;
	/** What a belly flop leaves behind, see FlopCrater.h. It outlives a change of cars. */
	TSharedPtr<struct FFlopCrater> Crater;
	TSharedPtr<class FNewCarTrick> New;

	FName Kind, Car;
	float Every = 16.f, Seconds = 4.f, Radius = 9.f, HealthShare = .4f, BossShare = .03f;
	float Rest = 0.f, Left = 0.f, Beat = 0.f;
	bool bOn = false;
	/** On the way up, about to hop on, for how long it has been going up, and how often it came down. */
	bool bRising = false, bAgain = false;
	float Rising = 0.f;
	/** And how many people are under it, as it comes down. Counted before the landing, because a meteor landing beats them first. */
	int32 Slams = 0, Below = 0;
	/** How high the jump was that it started from, from 0 at 1.5 m to 1 at 6 m above the ground. */
	float Big = 0.f;
};
