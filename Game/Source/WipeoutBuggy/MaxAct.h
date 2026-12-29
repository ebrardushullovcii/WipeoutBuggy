#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
struct FDamageFrom;

/**
 * What the F1 menu can change about Max Volume, what test drives want to know, and the places where he reaches into the rest of the round.
 * His tapes belong to the round and not to him: they go on when he is knocked out or replaced.
 */
struct FMax
{
	/** In percent of what his tier gives: the boost near him, the one from a tape, how far he reaches, how long a tape lasts, the waits between two stops and between two big moments, and how close you have to pass. */
	static inline float Near = 100.f, Tape = 100.f, Far = 100.f, Length = 100.f, StopEvery = 100.f, LoudEvery = 100.f, Pass = 100.f;
	/** How loud he talks, in percent. */
	static inline float Voice = 100.f;
	/** Sweatbands: 0 none, 1 on towers that listen, 2 on every tower. How high and how wide they sit, in percent. */
	static inline int32 Bands = 1;
	static inline float BandHigh = 100.f, BandWide = 100.f;
	/** Live F1 switch: draw all Max Volume sweatbands in 2 shared instanced pools instead of 2 shadow-casting components per tower. */
	static inline bool bInstanceBands = true;
	/** Boosts add up instead of only the best one counting. Lines to everybody he reaches. */
	static inline bool bAdd = false, bLines = false;
	/** Once, as soon as the fight goes on: throw me a tape, turn all the way up, everybody listens to a tape, the next sheet on his flip chart. */
	static inline bool bThrow = false, bLoud = false, bEverybody = false, bTurn = false;

	/** The best boost of this damage, as a factor. For ACrowd::Hurt and nowhere else, except where somebody counts what is left of a budget. */
	static float Boost(const ARoundGame& Round, const FDamageFrom& From, const struct FSurfer* To = nullptr);
	/** Real damage was done. He gets his share of the XP. For ARoundGame::SurferHurt. */
	static void Paid(const ARoundGame& Round, const FDamageFrom& From, float Share, float Real, const struct FSurfer* To = nullptr);
	/** Towers with a tape fire faster. For the end of ARoundGame::LinkTowers. */
	static void Link(ARoundGame& Round);
	/** Tapes that end or change hands, and the sweatbands. Once per step, after all towers. Calls LinkTowers itself when a tape starts or ends. */
	static void Advance(ARoundGame& Round, float Dt);
	/** While building: lines from the tower in hand, or the chosen one, to everybody he would reach. The ones he would reach try on a sweatband. Every frame, also without any. */
	static void Preview(ARoundGame& Round, const ATowerActor* Ghost, const ATowerActor* Chosen, float Dt);

	/** The circle to draw around a tower, in cm. His is how far he reaches, everybody else's is their range. */
	static float Reach(const ATowerActor& Tower);
	/** What he would do from this place, for the building screen. Empty for all other towers. */
	static FString Promise(const ARoundGame& Round, const FVector& Where, FName Type);
	/** How good a place is for him: for the players who play by themselves. */
	static float Worth(const ARoundGame& Round, const FVector& Where, FName Type);
	/** Every tower on the map gets a tape from this Max for so many seconds. For Good Coach, Bad Coach. */
	static void Motivate(ARoundGame& Round, const ATowerActor& Max, float Seconds);
	/** Share of all tower damage in this round that came from him, and how many tapes were handed out. */
	static float Share();
	static int32 Handed();
};
