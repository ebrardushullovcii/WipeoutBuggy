#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
namespace Sign { class FPainter; struct FSpots; }

/** Detours: after winning a route on Hard, climb ten cumulative rules for one-time gas money and stars on the route card. */
namespace TripDetours
{
	constexpr int32 MostSteps = 10;

	struct FStatMod
	{
		FName Stat;
		float Value = 0.f;
	};

	struct FStep
	{
		int32 Step = 0;
		FName Name;
		FString Title, What, Icon;
		int32 Pay = 0;
		FName Rule;
		float Arg = 0.f;
		TArray<FStatMod> Stats;
	};

	/** F1 override: INDEX_NONE follows the garage pick, 0..10 forces that detour step. */
	inline int32 Forced = INDEX_NONE;

	const TArray<FStep>& All();
	const FStep* Find(int32 Step);
	void Reload();

	/** Whether Detours are open on this route (won on Hard, or challenges are off). */
	bool IsOpen(FName Route);
	/** Highest detour step finished on this route (0..10). */
	int32 Best(FName Route);
	/** Highest detour step selectable for this route (0 when locked, else min(Best + 1, 10)). */
	int32 MaxOpen(FName Route);
	/** Currently picked detour step for this route (0 = off, 1..10). */
	int32 Picked(FName Route);
	/** Picks a detour step for this route, clamped to 0..MaxOpen. */
	bool Pick(FName Route, int32 Step);
	/** Moves the picked detour step up or down on the Route page, wrapping around 0..MaxOpen. */
	bool StepPick(ARoadTrip& Trip, FName Route, int32 Delta);
	/** Whether this route and step's one-time gas money prize has already been paid. */
	bool IsPaid(FName Route, int32 Step);

	/** Active detour step in the running trip (0 = off). */
	int32 Active();
	/** True when Step 1+ disables car repairs at sights. */
	bool NoWrench();
	/** True when Step 4+ closes exits after bosses. */
	bool NoExits();
	/** How many levels chest thieves have stolen during this trip (for HUD and tests). */
	int32 StolenLevels();

	/** Draws the route's detour star badge on its tile in TripRoutePage.cpp. */
	void PaintBadge(const Sign::FPainter& P, FName Route, FVector2f At, FVector2f Size);
	/** Draws the detour selector box on the route side card in TripRoutePage.cpp. */
	void PaintCard(const Sign::FPainter& P, Sign::FSpots& Spots, ARoadTrip& Trip, FName Route, FVector2f At, float Wide);
}
