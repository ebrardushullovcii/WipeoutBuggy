#pragma once

#include "CoreMinimal.h"
#include "FrameCost.h"
#include "GameFramework/Actor.h"
#include "SpeedTest.generated.h"

class ABuggyPawn;
class ARoundController;
class ARoundGame;

/** Average, worst 1% and longest single frame in milliseconds, for one stream (total, game, drawing or graphics card). */
struct FSpeedMetric
{
	float AvgMs = 0.f;
	float Low1Ms = 0.f;
	float WorstMs = 0.f;
};

/** One finished scene of the fixed speed test. */
struct FSpeedResult
{
	FName Name;
	FString DisplayName;
	FName Map;
	FString Skipped;
	int32 Seed = 0, Alive = 0, Towers = 0, Weapons = 0, Frames = 0;
	float Seconds = 0.f;
	FSpeedMetric Frame, Game, Draw, Gpu;
	float CrowdMoveMs = 0.f, CrowdDrawMs = 0.f;
	/** Where the game's own time went on average, and in the slowest 1% of all frames. Whatever of the game thread is missing there is Unreal itself. */
	float Cost[FFrameCost::Num] = {}, SlowCost[FFrameCost::Num] = {}, CostMs = 0.f, SlowCostMs = 0.f, SlowGameMs = 0.f;

	float AvgFps() const { return Frame.AvgMs > 0.f ? 1000.f / Frame.AvgMs : 0.f; }
	float Low1Fps() const { return Frame.Low1Ms > 0.f ? 1000.f / Frame.Low1Ms : 0.f; }
	/** Short text for the F1 menu line. */
	FString ShortText() const;
	/** Full one-line banner for the top of the screen. */
	FString BannerText() const;
	/** The biggest parts first. */
	FString CostText(bool bSlowest) const;
};

/**
 * Fixed speed test with five repeatable scenes (same seed, place, camera and length, about two minutes in total).
 * -SpeedTest=all                                   runs all five scenes and writes Saved/SpeedTests/<tag>.json
 * -SpeedTest=coast_wave+towers_35+merged_crowd     runs only the listed scenes
 * -SpeedTest=crowds                                the same Redwater scene with 400, 700, 1,000 and 1,500 surfers and 45 towers. Not part of "all"
 * -SpeedTag=speed                                  output file name (default: last)
 * -SpeedSeconds=20                                 measured seconds per scene (default: 20)
 * -SpeedCompare=all                                also measures what every line of "What costs speed" saves in each scene, see SpeedSwitches.h
 */
UCLASS()
class ASpeedTest : public AActor
{
	GENERATED_BODY()

public:
	ASpeedTest();
	virtual void Tick(float Dt) override;

	/** Starts from the command line, or continues after OpenLevel between maps. */
	static void Start(UWorld* World, const FString& Names);
	/** Continues a multi-map run after OpenLevel when started from the F1 menu. */
	static void Resume(UWorld* World);
	/** Starts one or all scenes from the F1 menu, without closing the game afterwards. */
	static void StartFromMenu(UWorld* World, const FString& Names);
	/** Stops a running test cleanly and hands the car and camera back. */
	static void Stop(UWorld* World);

	static bool IsRunning();
	static FString StatusText();
	static const FSpeedResult* LastResult(FName Scene);
	static FString LastBanner();

	struct FSceneInfo
	{
		FName Name;
		const TCHAR* DisplayName;
		FName Map;
		int32 Seed;
		/** Which of the five scenes it's built like, and how many surfers are kept alive in it. */
		FName Like;
		int32 Surfers;
		/** One of the four that only differ in how many surfers there are. */
		bool bCrowds = false;
		/** For those: more than there are squares, so the rest stands wherever there is room. */
		int32 Towers = 12;
		/** Extra stress scenes only run when named explicitly (not part of "all" or "crowds"). */
		bool bOptIn = false;
	};
	static const TArray<FSceneInfo>& Scenes();

	/** From the F1 menu. Automated -SpeedTest runs ignore DrivingTune.json and always use the defaults. */
	static inline float SceneSeconds = 20.f;
	static inline bool bLockCamera = true;

private:
	void BeginScene();
	void SetupScene(const FSceneInfo& Scene);
	void BuildFinishedTowers(int32 Count, const FVector2f& NearPoint, bool bAllSites);
	void BuildMerged14AndTowers(int32 NormalCount, const FVector2f& NearPoint);
	void TopUpCrowd(const FSceneInfo& Scene);
	void DriveLoop(const FSceneInfo& Scene, float Dt);
	void RecordScene(const FSceneInfo& Scene);
	void AdvanceOrFinish();
	void WriteReport();
	void RestorePlayer();
	ARoundController* Player() const;
	void Say(const FString& What, float Seconds = 6.f) const;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	FRandomStream Dice;
	float Rest = 0.f, Clock = 0.f, Warmup = 3.f, Measure = 20.f, LastSay = -10.f, CsvWait = 0.f;
	float SavedLootStay = 0.f;
	bool bSavedEndless = false, bSceneReady = false, bSavedState = false, bCsvStarted = false, bWaitingExit = false;
	FName SavedMode = "Normal";
	int32 LoopDir = 1, SpawnCounter = 0;
	double CrowdMoveSum = 0.0, CrowdDrawSum = 0.0;
	/** What every part cost in every frame, snapped at OnBeginFrame just like DeltaTime and GGameThreadTime. */
	struct FCosts { float Ms[FFrameCost::Num] = {}; };
	TArray<FCosts> Costs;
	TArray<float> FrameMs, GameMs, RenderMs, GpuMs;
};
