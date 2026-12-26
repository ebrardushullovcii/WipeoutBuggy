#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "FrameCost.h"
#include "GameFramework/Actor.h"
#include "ShaderPrep.h"
#include "SpeedTest.generated.h"

class ABuggyPawn;
class ARaceDirector;
class ARoundController;
class ARoundGame;

/** Average, worst 1% and longest single frame in milliseconds, for one stream (total, game, drawing, GPU or RHI). */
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
	bool bRace = false;
	int32 Seed = 0, Alive = 0, Towers = 0, MergedCount = 0, Weapons = 0, Frames = 0;
	float Seconds = 0.f;
	FSpeedMetric Frame, Game, Draw, Gpu, Rhi;
	TMap<FString, FString> Picture, Requested;
	bool bLookOne = false, bFastMode = false;
	float SwapAvgMs = 0.f;
	float CrowdMoveMs = 0.f, CrowdDrawMs = 0.f;
	float DrawCallsAvg = 0.f, TrisAvg = 0.f;
	float InstancesUploadedAvg = 0.f, PoolsChangedAvg = 0.f, ProxiesRebuiltAvg = 0.f, SurfersSeenAvg = 0.f;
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
 * Fixed speed test with repeatable scenes across maps, crowds, merged towers, endgame and races.
 * -SpeedTest=all                                   runs the 5 classic scenes and writes Saved/SpeedTests/<tag>.json
 * -SpeedTest=crowds                                Redwater with 400, 700, 1,000 and 1,500 surfers and 45 towers
 * -SpeedTest=merged_14                             45 finished towers + all 14 merged towers and 700 surfers
 * -SpeedTest=endgame                               true end of a round: 650 surfers, 45 towers with merges, 6 merged weapons, last boss, Dustin
 * -SpeedTest=maps                                  one scene per map (all 8)
 * -SpeedTest=races                                 one scene per race (all 7)
 * -SpeedTest=coast_wave+towers_35+endgame          runs only the listed scenes
 * -SpeedTag=speed                                  output file name (default: last)
 * -SpeedSeconds=20                                 measured seconds per scene (default: 20)
 * -SpeedCompare=switches|costmap|all|hud|render|... ABBA switch/cost-map sweep inside each scene, see SpeedSwitches.h
 * -SpeedCsv                                        records a UE CSV profiler capture per scene
 */
UCLASS()
class ASpeedTest : public AActor
{
	GENERATED_BODY()

public:
	ASpeedTest();
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** Starts from the command line, or continues after OpenLevel between maps/races. */
	static void Start(UWorld* World, const FString& Names);
	/** Continues a multi-map run after OpenLevel when started from the F1 menu or command line. */
	static void Resume(UWorld* World);
	/** Starts one or a group of scenes from the F1 menu, without closing the game afterwards. */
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
		int32 Seed = 101;
		/** Which template it builds like: coast_wave, towers_35, merged_crowd, redwater_wave, dam_wave, endgame, map_scene, race_scene. */
		FName Like;
		int32 Surfers = 400;
		/** Group membership for batch aliases (all / crowds / optin / endgame / maps / races). */
		FName Group;
		int32 Towers = 12;
		FName Boss;
		bool bRace = false;
	};
	static const TArray<FSceneInfo>& Scenes();

	/** From the F1 menu. Automated -SpeedTest runs ignore DrivingTune.json and always use the defaults. */
	static inline float SceneSeconds = 20.f;
	static inline bool bLockCamera = true;

private:
	void BeginScene();
	void SetupRoundScene(const FSceneInfo& Scene);
	void SetupRaceScene(const FSceneInfo& Scene);
	void BuildFinishedTowers(int32 Count, const FVector2f& NearPoint, bool bAllSites, int32 WantMerged = 0);
	void BuildMerged14AndTowers(int32 NormalCount, const FVector2f& NearPoint);
	void TopUpCrowd(const FSceneInfo& Scene);
	/** Keeps as many surfers within 15 m of the car as the scene's name says. */
	void PackAroundCar(const FSceneInfo& Scene);
	double PackedSum = 0.0;
	int32 PackedCount = 0;
	void DriveLoop(const FSceneInfo& Scene, float Dt);
	void RecordScene(const FSceneInfo& Scene);
	void DumpSceneDraws(const FSceneInfo& InScene);
	void AdvanceOrFinish();
	void WriteReport();
	void RestorePlayer();
	ARoundController* Player() const;
	void Say(const FString& What, float Seconds = 6.f) const;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	FRandomStream Dice;
	float Rest = 0.f, Clock = 0.f, Warmup = 3.f, Measure = 20.f, LastSay = -10.f, CsvWait = 0.f;
	float SavedLootStay = 0.f;
	bool bSavedEndless = false, bSceneReady = false, bSavedState = false, bCsvStarted = false, bWaitingExit = false, bDustinReady = false, bDrawsDumped = false;
	FName SavedMode = "Normal";
	/** With -Settle a scene on a map starts only after the wait for its shaders, as a player's round does. A race waits by itself. */
	FShaderPrep Shaders;
	bool bShadersAsked = false;
	int32 LoopDir = 1, SpawnCounter = 0;
	double CrowdMoveSum = 0.0, CrowdDrawSum = 0.0;
	double SwapSum = 0.0, DrawCallsSum = 0.0, TrisSum = 0.0;
	double InstUploadSum = 0.0, PoolsChangedSum = 0.0, ProxyRebuildSum = 0.0, SurfersSeenSum = 0.0;
	/** What every part cost in every frame, snapped at OnBeginFrame just like DeltaTime and GGameThreadTime. */
	struct FCosts { float Ms[FFrameCost::Num] = {}; };
	TArray<FCosts> Costs;
	TArray<float> FrameMs, GameMs, RenderMs, GpuMs, RhiMs;
	FFilmTape VideoTape;
};
