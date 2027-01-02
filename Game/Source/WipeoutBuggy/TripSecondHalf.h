#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
class FJsonObject;
struct FSurfer;
struct FTripBoss;
struct FTripFoes;

/** Per-boss second-half runtime state, stored inside FTripBoss so each boss owns its own and cleanup is automatic. */
struct FTripBossSecondHalf
{
	bool bActive = false, bRewound = false, bRampOpen = false;
	int32 State = 0, Count = 0, Answered = 0;
	/** Seconds since it began, until it does its thing again, and how long what it's doing now still takes. */
	float Since = 0.f, Next = 0.f, Angle = 0.f, RampLeft = 0.f, ActiveLeft = 0.f, Beat = 0.f;
	FVector2f Spot[3] = { FVector2f::ZeroVector, FVector2f::ZeroVector, FVector2f::ZeroVector };
	FVector2f Dir[3] = { FVector2f(1.f, 0.f), FVector2f(1.f, 0.f), FVector2f(1.f, 0.f) };
	float Fuse[3] = { 0.f, 0.f, 0.f };
	bool bAlive[3] = { false, false, false };
	/** A suitcase that was knocked away. */
	bool bFlies[3] = { false, false, false };
};

/** One row of data/trip_second_half.csv. */
struct FTripSecondHalfInfo
{
	FName Name, Sound, EffectSound;
	FString Title, Hint;
	float Trigger = .5f, Warn = 1.35f, Cooldown = 9.f, Damage = 9.f, Radius = 3.5f, Length = 24.f, Extra = 0.f;
};

/**
 * Road Trip bosses' second halves: at <= 50% health every boss changes the fight once in a way that fits them and is answered by driving.
 * Lives in TripSecondHalf.* so TripBosses.cpp, TripPatterns.cpp and TripSave.cpp only need one-line hooks.
 */
struct FTripSecondHalf
{
	static const TArray<FTripSecondHalfInfo>& All();
	static const FTripSecondHalfInfo* Info(FName Boss);
	/** Reloads data/trip_second_half.csv on next lookup. */
	static void Forget();

	/** Called once per step for each alive boss in MoveBoss. Triggers once at <= Trigger share; returns true when the boss holds its stance (e.g. SurfVan ramp). */
	static bool Step(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, float Dt);
	/** Called when a boss finishes a major move (Charge or Pattern) so bosses like SurfVan can re-open their ramp in the second half. */
	static void AfterMove(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B);
	/** F1 menu action: drops the active boss to 50% health and activates its second half immediately. */
	static bool TriggerNow(ARoadTrip& Trip);

	/** Persists any active boss currently in its second half so leaving and continuing restores it without re-triggering. */
	static void Keep(const ARoadTrip& Trip, FJsonObject& Out);
	static void Resume(ARoadTrip& Trip, const FJsonObject& From);

private:
	static void PlaceToyCircle(ARoadTrip& Trip, FTripFoes& Foes, const FVector2f& At, float RadiusCm, float Duration, FName By, int32 Owner);
	static void RewardAnswer(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row, int32 Stars, float Boost, bool bOpenBoss, const TCHAR* Callout);
	static void OpenVanRamp(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
	static void SpawnLooseSharks(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
	static void LayBrendaEggs(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
	/** The six who stop everything else for it: begins, goes on (true while he does nothing else), and ends. */
	static void Begin(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
	static bool Go(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row, float Dt);
	static void Finish(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
	/** Rita, Fred and Lefty, the three who live in lands that no map has. In TripSecondHalfNew.cpp. */
	static void BeginNew(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
	static bool GoNew(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row, float Dt);
	static void StartSecondHalf(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row);
};
