#pragma once

#include "CoreMinimal.h"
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

	float AvgFps() const { return Frame.AvgMs > 0.f ? 1000.f / Frame.AvgMs : 0.f; }
	float Low1Fps() const { return Frame.Low1Ms > 0.f ? 1000.f / Frame.Low1Ms : 0.f; }
	/** Short text for the F1 menu line. */
	FString ShortText() const;
	/** Full one-line banner for the top of the screen. */
	FString BannerText() const;
};

/**
 * Fixed speed test with five repeatable scenes (same seed, place, camera and length, about two minutes in total).
 * -SpeedTest=all                                   runs all five scenes and writes Saved/SpeedTests/<tag>.json
 * -SpeedTest=coast_wave+towers_35+merged_crowd     runs only the listed scenes
 * -SpeedTag=speed                                  output file name (default: last)
 * -SpeedSeconds=20                                 measured seconds per scene (default: 20)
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
	};
	static const TArray<FSceneInfo>& Scenes();

	/** From the F1 menu. Automated -SpeedTest runs ignore DrivingTune.json and always use the defaults. */
	static inline float SceneSeconds = 20.f;
	static inline bool bLockCamera = true;

private:
	void BeginScene();
	void SetupScene(const FSceneInfo& Scene);
	void BuildFinishedTowers(int32 Count, const FVector2f& NearPoint, bool bAllSites);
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
	float Rest = 0.f, Clock = 0.f, Warmup = 3.f, Measure = 20.f, LastSay = -10.f;
	float SavedLootStay = 0.f;
	bool bSavedEndless = false, bSceneReady = false, bSavedState = false;
	FName SavedMode = "Normal";
	int32 LoopDir = 1, SpawnCounter = 0;
	double CrowdMoveSum = 0.0, CrowdDrawSum = 0.0;
	TArray<float> FrameMs, GameMs, RenderMs, GpuMs;
};
