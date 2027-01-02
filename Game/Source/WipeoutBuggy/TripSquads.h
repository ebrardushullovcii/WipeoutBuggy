#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FDamageFrom;
struct FSurfer;
struct FTripExtra;
namespace Sign { class FPainter; }

/** One mixed squad from data/trip_squads.csv: three cooperating enemy kinds and a driving answer. */
struct FTripSquadInfo
{
	FName Name;
	FString Title, Answer, Icon;
	FName Lead, Escort, Support;
	int32 LeadCount = 0, EscortCount = 0, SupportCount = 0;
	float Range = 24.f, Cooldown = 2.4f, BonusXp = 18.f;
	FLinearColor Color = FLinearColor(1.f, .6f, .1f);
};

/**
 * Twelve mixed enemy squads for Road Trip whose members reinforce each other until broken by driving.
 * Registered as an FTripExtra (TheTripSquads) so Start, Step, Keep, Resume, Leave, and Paint run automatically
 * without editing TripHud.cpp or TripSave.cpp.
 */
namespace TripSquads
{
	const TArray<FTripSquadInfo>& All();
	const FTripSquadInfo* Find(FName Name);
	bool IsSquad(FName Name);

	/** Spawns a mixed squad ahead of the car. Returns false if unknown, disabled, or over crowd limit. */
	bool Send(ARoadTrip& Trip, FName Name);
	/** Moves a member that currently belongs to an active squad. False lets ordinary movement take over. */
	bool Move(ARoadTrip& Trip, FSurfer& S, float Dt);
	/** Prevents MoveHunter from randomly teleporting an active squad member away mid-encounter. */
	bool Keeps(const FSurfer& S);
	/** Weapon damage multiplier for squad synergies (shield wall, unrammed drummer, taut rope, closed boxes, etc.). */
	float WeaponScale(const ARoadTrip& Trip, const FSurfer& S, FName Weapon);
	/** Speed multiplier for nearby squad buffs (Marching Band drummer). */
	float PaceOf(const FSurfer& S, double Clock);
	/** Reacts when a squad member falls (map-holder scatters kites, drummer stuns squad, moms drop helmets, etc.). */
	void WentDown(ARoadTrip& Trip, const FSurfer& S, const FDamageFrom& From);
	/** Clears active squads when leaving a land for the next stretch. */
	void LeaveLand();

	/** Draws the active squad banner (called from FTripExtra::Paint via TripHud.cpp:241). */
	void PaintHud(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H);

	// ---- Inspection helpers for HUD / F1 / harness tests
	int32 ActiveCount();
	int32 ClearedCount();
	FName ActiveName();
	bool WasBroken(FName Name);
	bool IsMember(int32 SurferId);
	/** Returns the key tactical position for the given active squad (leader, flank, rope centre, etc.). */
	bool KeySpot(const ARoadTrip& Trip, FName Name, FVector2f& OutPos, FVector2f& OutWay);
	/** A place in a squad's own frame: X is where they look, Y to the right of it. */
	FVector2f Spot(FName Name, const FVector2f& Slot);
}

FTripExtra& TheTripSquads();
