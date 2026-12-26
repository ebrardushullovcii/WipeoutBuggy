#pragma once

#include "CoreMinimal.h"
#include "HAL/PlatformTime.h"

/**
 * Where the game's own time goes in a frame. The speed test adds it up, and the F1 menu can show it while you play.
 * Put a scope around whatever should count. Inside another one, only the inner one runs, so nothing counts twice.
 */
struct FFrameCost
{
	enum EPart : uint8 { Walk, DrawCrowd, Towers, TowerParts, Car, Weapons, DrawWeapons, Shots, Effects, Splashes, Sounds, Rest, Buggy, Minimap, Screens, Water, Nature, MapExtras, Race, Telemetry,
		Controller, Benchmark, WorldSystems, InputAndEngine, World, ActorGroups, Viewport, SceneSubmit, AfterDraw, Slate, Num };
	static const TCHAR* Name(int32 Part)
	{
		static const TCHAR* Names[] = { TEXT("surfers_walk"), TEXT("surfers_draw"), TEXT("towers_aim"), TEXT("towers_move_parts"), TEXT("car_in_crowd"), TEXT("weapons"), TEXT("weapons_draw"), TEXT("shots"), TEXT("shots_draw"),
			TEXT("splashes_and_dust"), TEXT("sounds"), TEXT("rest_of_round"), TEXT("buggy"), TEXT("minimap"), TEXT("screens"), TEXT("water"), TEXT("animals_and_leaves"), TEXT("map_extras"), TEXT("race"), TEXT("playlog_and_f1"),
			TEXT("controller"), TEXT("speed_test"), TEXT("world_systems"), TEXT("input_and_engine"), TEXT("world_other"), TEXT("tick_groups_other"), TEXT("viewport"),
			TEXT("component_updates_and_submit"), TEXT("after_draw"), TEXT("slate_other") };
		static_assert(UE_ARRAY_COUNT(Names) == Num, "Every part needs a name.");
		return Names[Part];
	}
	/** All of the last frame, in milliseconds. */
	inline static double Last[Num] = {};
	static double Sum() { double S = 0.0; for (const double Each : Last) S += Each; return S; }

	/** Which frame it was when Last was filled. */
	inline static uint64 At = 0;

	// In a measured game, publish at viewport draw, like GGameThreadTime.
	// With no viewport or outside the test, keep the original frame-start fallback.
	static void NextFrame();
	static void Shutdown();
	inline static bool bShow = false;

	struct FScope
	{
		explicit FScope(EPart Part) : bCounts(IsInGameThread() && (Part < Controller || bDetailed))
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
	static void Charge(uint32 Now, uint32 Idle);
	static void Switch(int32 Part);
	static void SetPhase(int32 NewPhase);
	static void BeginDraw();
	static void Publish();
	static void Start();
	inline static bool bDetailed = false;
	inline static double Ms[Num] = {};
	inline static int32 Running = INDEX_NONE, Phase = INDEX_NONE;
	inline static uint32 Since = 0, Waits = 0;
};
