#pragma once

#include "CoreMinimal.h"

class ARoundGame;
struct FSurfer;

/** What the F1 menu can change about Norbert, and what test drives want to know. */
struct FNorbert
{
	/** In percent of what his tier gives: how far they walk, how many follow a sign, and how often one surfer believes him. */
	static inline float Length = 100.f, Count = 100.f, Trust = 100.f;
	/** Lines and circles where people are on a detour. */
	static inline bool bShow = false;
	/** The big arrow always points where your car looks. */
	static inline bool bWithCar = false;
	/** How fast his merry-go-round, the ring of arrows and the clocks turn, in percent. */
	static inline float Turning = 100.f;
	/** The move that the F1 menu plays, in the order of NorbertAct.cpp. */
	static inline int32 Move = 0;
	static TArray<FString> Moves();
	/** Detours taken, metres walked on them, buses, and how often a bus hit somebody. */
	static inline int32 Trips = 0, Buses = 0, Bumps = 0;
	static inline float Walked = 0.f;

	/**
	 * For ACrowd::MoveTricked: true while this one follows a sign, and then V is where to, in cm a second. No push and no stop, they walk at their own pace.
	 * Away is how the others around him make room.
	 */
	static bool HasActive(const ARoundGame& Round);
	static bool Leads(ARoundGame& Round, FSurfer& S, float Dt, float Pace, const FVector2f& Away, FVector2f& V);
};
