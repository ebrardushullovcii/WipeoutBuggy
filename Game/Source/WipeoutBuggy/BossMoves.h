#pragma once

#include "Crowd.h"

/**
 * What bosses can do, as building blocks. How to use them for a new boss is in docs/boss-moves.md.
 *
 * The moves are functions of ACrowd (BossMoves.cpp), because that is where bosses live:
 *   StrikeAhead   one hit on a strip in front of a boss
 *   SendWave      a wave that rolls along a road, or straight ahead
 *   DropCrew      surfers jump off a boss
 *   StartMove     any boss does this right now, for the F1 menu and for tests
 *   S.bUnder      true while a boss is out of everybody's reach under the ground
 *
 * Their numbers are the rows of data/boss_moves.csv, and every one of them can change while playing.
 */
struct FBossMoves
{
	/** A number of a boss, row <Boss>_<Stat>. The one from the F1 menu wins over the table. */
	static float Num(FName Boss, const TCHAR* Stat, float Or) { return Num(FName(*FString::Printf(TEXT("%s_%s"), *Boss.ToString(), Stat)), Or); }
	static float Num(FName Row, float Or = 0.f);
	static float Of(const FSurfer& S, const TCHAR* Stat, float Or) { return Num(S.Info->Name, Stat, Or); }
	static inline bool bWarnings = true;
	static inline bool bOnTime = true;
	static constexpr float RamStrikes = 37.f / 30.f; // when the van shoots forward
	/** For the F1 menu. */
	static void Set(FName Row, float Value);
	/** What the table says. */
	static float Usual(FName Row, float Or = 0.f);

	/** Lies on the ground, or is on the way there or back up. */
	static bool IsDown(EBossAct A) { return A >= EBossAct::Fall && A <= EBossAct::TakeOff; }

private:
	static inline TMap<FName, float> Mine;
};

/** One hit on a strip in front of a boss. Lengths in m, the push in m/s. */
struct FBossStrike
{
	float Reach = 15.f, Width = 8.4f;
	/** Without the boss's own strength, which grows with the waves: StrikeAhead adds that. */
	float CarDamage = 0.f, TowerDamage = 0.f;
	float Kick = 9.f, Up = 6.2f;
};

/** A wave that rolls over the ground. Fill in the first part and hand it to ACrowd::SendWave. */
struct FBossWave
{
	/** Who gets the blame, and how hard it hits a car that isn't in the air. In m and m/s. */
	FName Boss;
	float CarDamage = 20.f, Speed = 12.f, Reach = 35.f, Width = 18.f, Kick = 9.f, Up = 5.2f;
	/** Follows this road from here on, in m along it. Without a road it rolls straight from At, along Way. */
	int32 Road = INDEX_NONE;
	float Along = 0.f;
	FVector2f At = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
	/** The model has the clips Rise, Roll and Break, and is so many metres wide. Without it, the game's plain wave stands in. */
	FName Piece = "KingsWave";
	float PieceWidth = 18.f;
	FName HumsLike = "king_wave_loop", Breaks = "KingWaveBreaks";

	// Kept by the crowd
	FVector Pos = FVector::ZeroVector;
	float Yaw = 0.f, Gone = 0.f, Time = 0.f, Out = -1.f;
	bool bHitCar = false;
	FPropMemo Memo;
};
