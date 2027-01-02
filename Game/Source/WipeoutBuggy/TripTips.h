#pragma once

#include "CoreMinimal.h"
#include "GameSettings.h"

class ARoadTrip;

/**
 * What somebody who has never been on a trip needs to know, one line at a time and only when it helps: what the star is, what the trick key does, how a new stunt is done.
 * A tip goes as soon as you have done it, and it never comes back on this computer. The words are all in TripTips.cpp.
 */
class FTripTips
{
public:
	struct FLine
	{
		FString Title, Text, Icon;
		/** The key it's about. */
		EAct Key = EAct::Count;
		bool IsEmpty() const { return Text.IsEmpty(); }
	};
	/** Every frame on the road. bRoom: nothing else needs the place right now. */
	void Step(const ARoadTrip& Trip, float Dt, bool bRoom);
	const FLine& Now() const { return Line; }
	void Reset() { *this = FTripTips(); }

	// ---- the F1 page "Road Trip upgrades"
	static inline bool bOn = true;
	/** The next tip of the list for eight seconds, whatever you know already. */
	static void ShowNext() { bShowNext = true; }
	/** Somebody new learns the car's trick first. Jobs at the roadside wait for that, but not forever. */
	static bool HoldsJobs(const ARoadTrip& Trip);
	static void ForgetAll();
	static int32 Known();
	static int32 Count();
	/** Every tip there is, and which of them are known. The browser keeps those itself. */
	static TArray<FName> Names();
	static bool WasTold(FName Tip);
	static void Tell(FName Tip, bool bWas = true);

private:
	FLine Make(const ARoadTrip& Trip, FName Tip) const;
	/** Whether it helps right now, and whether you have shown that you know it. */
	static bool Helps(const ARoadTrip& Trip, FName Tip);
	static bool IsDone(const ARoadTrip& Trip, FName Tip);
	static inline bool bShowNext = false;
	FLine Line;
	FName Up;
	float Seen = 0.f, Pause = 1.5f, Example = 0.f;
	/** How long each has been on the screen in this trip. */
	TMap<FName, float> Told;
	int32 Next = 0;
};
