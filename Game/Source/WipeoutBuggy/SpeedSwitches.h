#pragma once

#include "CoreMinimal.h"

class UWorld;

/** One thing that costs speed, and what it can be set to. The first choice is always how the game comes. */
struct FSpeedSwitch
{
	struct FChoice
	{
		FString Text;
		float Value = 0.f;
	};
	FName Key;
	const TCHAR* Title;
	/** Console variables it sets, divided by |. Empty when it's the game's own. */
	const TCHAR* Vars;
	TArray<FChoice> Choices;
	/** Leaves something out completely. Only there to find out what it costs, so it's never saved. */
	bool bPrice = false;
	/** True for perf-all optimizations that default on (Choice 0) and turn off (Choice 1) for -SpeedOff=all. */
	bool bPerfOpt = false;
	/** For the game's own: takes the value of the choice. */
	TFunction<void(float)> Apply;
	int32 Now = 0;
};

/**
 * Everything that could make the picture faster, to try while playing (F1, "What costs speed") and to measure by itself:
 *
 *   -SpeedTest=towers_35 -SpeedCompare=all              measures every choice of every line in that scene
 *   -SpeedTest=towers_35 -SpeedCompare=Rebuild+Water    only these lines
 *
 * Each choice runs as normal, changed, changed, normal, so a scene that slowly gets heavier doesn't count against it.
 * Saved/SpeedTests/<tag>-compare.json says how many milliseconds each one takes off the frame, game, drawing and graphics card.
 */
class FSpeedSwitches
{
public:
	static TArray<FSpeedSwitch>& All();
	static void Set(FSpeedSwitch& Switch, int32 Choice);
	static void ResetAll();
	/** Turns all perf-all optimization switches off (bOff=true) or back on (bOff=false) without touching F1 saved settings. */
	static void SetAllPerfOff(bool bOff);
	/** Applies -SpeedOff=<all|Key1+Key2> and -SpeedOn=<Key1+Key2> for the current run without touching F1 saved settings. */
	static void ApplyCommandLine();
	/** Finds the models that came since, while a line that works on models is changed. */
	static void Tick(UWorld* World, float Dt);

	/** Read from the command line. False when nothing is to be compared. */
	static bool StartCompare(const FString& Scene);
	static bool IsComparing() { return Steps.Num() > 0; }
	static float CompareSeconds();
	/** Once per measured frame, with the seconds since the measuring began. */
	static void CompareFrame(float Clock, float FrameMs, float GameMs, float DrawMs, float GpuMs);
	static void EndCompare(const FString& Tag);

	/** How far away the surfers' lighter models take over, as a share of the usual distance. */
	static inline float CrowdNear = 1.f;
	/** The same for merged towers. */
	static inline float MergedNear = 1.f;

private:
	struct FStep
	{
		int32 Switch = 0, Choice = 0;
		/** Frame, game, drawing, graphics card. The first four are normal, the others changed. */
		double Sum[8] = {};
		int32 Frames[2] = {};
	};
	static inline TArray<FStep> Steps;
	static inline int32 Block = INDEX_NONE;
	static inline float BlockSeconds = 3.f;
	static inline FString SceneName;
};
