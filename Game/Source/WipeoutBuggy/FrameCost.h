#pragma once

#include "CoreMinimal.h"
#include "HAL/PlatformTime.h"
#if defined(WB_HARNESS)
#include <chrono>
#endif

/**
 * Where the game's own time goes in a frame. The speed test adds it up, and the F1 menu can show it while you play.
 * Put a scope around whatever should count. Inside another one, only the inner one runs, so nothing counts twice.
 */
struct FFrameCost
{
	enum EPart : uint8 { Walk, DrawCrowd, Towers, TowerParts, Car, Weapons, DrawWeapons, Shots, Effects, Splashes, Sounds, Rest, Buggy, Minimap, Screens, Water, Nature, MapExtras, Race, Telemetry, Num };
	static const TCHAR* Name(int32 Part)
	{
		static const TCHAR* Names[] = { TEXT("surfers_walk"), TEXT("surfers_draw"), TEXT("towers_aim"), TEXT("towers_move_parts"), TEXT("car_in_crowd"), TEXT("weapons"), TEXT("weapons_draw"), TEXT("shots"), TEXT("shots_draw"),
			TEXT("splashes_and_dust"), TEXT("sounds"), TEXT("rest_of_round"), TEXT("buggy"), TEXT("minimap"), TEXT("screens"), TEXT("water"), TEXT("animals_and_leaves"), TEXT("map_extras"), TEXT("race"), TEXT("playlog_and_f1") };
		static_assert(UE_ARRAY_COUNT(Names) == Num, "Every part needs a name.");
		return Names[Part];
	}
	/** All of the last frame, in milliseconds. */
	inline static double Last[Num] = {};
	static double Sum() { double S = 0.0; for (const double Each : Last) S += Each; return S; }

	/** Which frame it was when Last was filled. */
	inline static uint64 At = 0;

	/** Runs at the start of every frame via FCoreDelegates::OnBeginFrame, before any actor ticks. */
	static void NextFrame() { At = GFrameCounter; if (Running != INDEX_NONE) Since = WallSeconds(); for (int32 i = 0; i < Num; ++i) { Last[i] = Ms[i]; Ms[i] = 0.0; } }

	struct FScope
	{
		explicit FScope(EPart Part) : bCounts(IsInGameThread())
		{
			if (!bCounts) return;
			Before = Running;
			Switch(Part);
		}
		~FScope() { if (bCounts) Switch(Before); }
		FScope(const FScope&) = delete;
		FScope& operator=(const FScope&) = delete;
	private:
		const bool bCounts;
		int32 Before = INDEX_NONE;
	};

private:
	static double WallSeconds()
	{
#if defined(WB_HARNESS)
		return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
#else
		return FPlatformTime::Seconds();
#endif
	}
	static void Switch(int32 Part)
	{
		const double Now = WallSeconds();
		if (Running != INDEX_NONE) Ms[Running] += (Now - Since) * 1000.0;
		Running = Part; Since = Now;
	}
	inline static double Ms[Num] = {}, Since = 0.0;
	inline static int32 Running = INDEX_NONE;
};
