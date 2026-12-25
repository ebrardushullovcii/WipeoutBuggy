#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ProofTest.generated.h"

class ABuggyPawn;
class ARoundController;
class ARoundGame;
class ATowerActor;

/**
 * Ship-gate proof harness for the shared perf-all branch:
 *
 *   -ProofTest=play   Gameplay invariance proof (works with -nullrhi and -benchmark -UseFixedTimeStep -FPS=60):
 *                     runs the same seeded round with switches on (twice, to check baseline repeatability),
 *                     switches off (-SpeedOff=all), and switches on with the camera turned backwards the whole time.
 *                     Compares waves, kills, XP, tank health, and damage per individual tower every second,
 *                     reporting the exact first difference (second, tower, values).
 *
 *   -ProofTest=look   Visual invariance proof (requires rendering):
 *                     captures pixel-locked ON vs OFF pairs of every ready tower at every tier and all 14 merged
 *                     towers at close-up, 100 m and 200 m, plus a fast 180-deg whip-pan onto sleeping towers
 *                     (first 6 frames). Computes projected tower-box and full-frame pixel diffs, sorts worst-first,
 *                     saves pairs + 3-panel zoomed comparison sheets, and writes summary.txt / summary.json / index.html.
 *
 * Optional flags:
 *   -ProofTag=<name>              output tag under Saved/ProofTests/<tag> (default: proof)
 *   -ProofSeconds=<sec>           simulated seconds per pass for play (default: 60)
 *   -ProofPasses=on_a+on_b+off+back  passes to run for play
 *   -ProofSeedGlobal=1            also seed global FMath::SRandInit/RandInit before each play pass (default: 0)
 *   -ProofParts=normal+merged+pan sections to run for look
 *   -ProofTiers=all|fast          tier set for look (all = 15 mixes, fast = 00+30+62+26)
 *   -ProofTowers=all|<A+B>        filter normal towers for look
 *   -Seed=<N>                     round seed (default: 1)
 */
UCLASS()
class AProofTest : public AActor
{
	GENERATED_BODY()

public:
	AProofTest();
	void Begin(const FString& InMode);
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	// ---- play proof (Proof #1)
	struct FPlaySnap
	{
		int32 Second = 0;
		int32 Wave = 0;
		int32 Kills = 0;
		int32 Xp = 0;
		int32 Alive = 0;
		int32 CulledTowers = 0;
		bool bViewHasCam = false;
		FVector CamForward = FVector::ZeroVector;
		float TankHealth = 0.f;
		float CarHealth = 0.f;
		float TotalTowerDamage = 0.f;
		float TotalCarDamage = 0.f;
		TArray<float> TowerDamage;
	};

	struct FPlayPass
	{
		FString Name;
		bool bPerfOff = false;
		bool bBackwards = false;
		int32 MaxCulledTowers = 0;
		bool bEverHadCam = false;
		TArray<FString> TowerLabels;
		TArray<FPlaySnap> Snaps;
	};

	struct FPlayDiff
	{
		FString PassA, PassB;
		bool bIdentical = true;
		int32 FirstSecond = -1;
		FString What;
		FString ValueA, ValueB;
		FString EndSummary;
	};

	void StartPlayPass();
	void SetupPlayLayout(TArray<FString>& OutLabels);
	void TickPlay(float Dt);
	void RecordPlaySnap(int32 InSecond);
	void FinishPlay();
	static FPlayDiff ComparePlayPasses(const FPlayPass& A, const FPlayPass& B);

	// ---- look proof (Proof #2)
	struct FLookJob
	{
		FString Id;
		FString Category; // "normal", "merged"
		FName TowerType;
		int32 TierA = 0, TierB = 0;
		int32 DistMeters = 28; // 0 = close, 100, 200 (10 for skins mode)
		bool bMerged = false;
		int32 ActionState = 0; // 0=idle, 1=aim, 2=shoot (used in skins mode)
		bool bCompareSkinShadows = false; // in skins mode, flip SkinShadows instead of TowerSkins
	};

	struct FLookMetric
	{
		FString Id;
		FString Category;
		int32 DistMeters = 0;
		int32 Width = 0, Height = 0;
		FIntRect TowerBox;
		double TowerPctOver12 = 0.0;
		double TowerMae = 0.0;
		int32 TowerMaxDiff = 0;
		double FullPctOver12 = 0.0;
		double FullMae = 0.0;
		int32 FullMaxDiff = 0;
		bool bSavedCompare = false;
		FString Note;
	};

	void BuildLookJobs();
	void StartLookJob();
	void TickLook(float Dt);
	void BeginPanPhase();
	void SetupPanScene(bool bPerfOff);
	void TickPan(float Dt);
	void BeginCutPhase();
	void SetupCutScene(bool bPerfOff);
	void TickCut(float Dt);
	void RequestShotCapture();
	void OnShotCaptured(int32 InWidth, int32 InHeight, const TArray<FColor>& InPixels);
	void EvaluateAndSavePair(const FString& InId, const FString& InCategory, int32 InDistMeters, const FIntRect& InTowerBox, const TArray<FColor>& InOn, const TArray<FColor>& InOff, int32 InW, int32 InH, const FString& InNote = FString());
	void FinishLook();

	int32 PickFlatSite(FName InTowerType) const;
	float PickClearAzimuth(const FVector& InCenter, float InBaseYaw) const;
	FTransform ComputeTowerCamera(const FVector& InTowerLoc, float InAzimuthDeg, int32 InDistMeters, bool bMerged, float InTallScale, FVector& OutFocus) const;
	static FIntRect ProjectBoxToScreen(const FTransform& InCamTf, double InFovDeg, int32 InW, int32 InH, const FBox& InWorldBox);
	static bool SavePng(const FString& InPath, int32 InW, int32 InH, const TArray<FColor>& InPixels);
	static void BuildCompareSheet(const TArray<FColor>& InOff, const TArray<FColor>& InOn, int32 InW, int32 InH, const FIntRect& InCrop, TArray<FColor>& OutSheet, int32& OutW, int32& OutH);

	ARoundController* Player() const;
	void ApplyProofOff(bool bOff) const;
	void FinishAndExit();

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;

	FString Mode;
	FString Tag = TEXT("proof");
	FString SwitchFilter = TEXT("all");
	int32 TestSeed = 1;
	bool bDone = false;
	bool bSavedGlobals = false;
	bool bWasAnyRound = false, bWasFree = false;
	float SavedLootStay = 0.f;

	// Play state
	float PlaySeconds = 60.f;
	bool bSeedGlobal = false;
	TArray<FPlayPass> PlayPasses;
	int32 PlayPassIdx = -1;
	float PlayClock = 0.f;
	int32 NextSnapSecond = 1;
	int32 PlayWarmFrames = 0;

	// Look state
	bool bWantNormal = true, bWantMerged = true, bWantPan = true, bWantCut = false;
	TArray<FLookJob> LookJobs;
	int32 LookJobIdx = -1;
	int32 LookStage = 0; // 0=build/settle, 1=wait-on, 2=cap-on, 3=wait-off, 4=cap-off
	int32 LookFrames = 0;
	float LookSettleClock = 0.f;
	FName ActiveTowerType = NAME_None;
	int32 ActiveTierA = -1, ActiveTierB = -1;
	int32 ActiveSite = INDEX_NONE;
	float ActiveAzimuth = 0.f;
	bool bActiveMerged = false;
	bool bActiveSkinWasOn = false;
	int32 ActiveActionState = 0;
	UPROPERTY() TObjectPtr<ATowerActor> ActiveTower;
	FTransform ActiveCamTf = FTransform::Identity;
	FBox ActiveWorldBox = FBox(ForceInit);

	// Pan state
	bool bInPan = false;
	int32 PanPass = 0; // 0=on, 1=off
	int32 PanFrame = 0;
	int32 PanShotIdx = 0;
	int32 PanCulledBeforeSnap = 0;
	FTransform PanBackCam = FTransform::Identity;
	FTransform PanFrontCam = FTransform::Identity;
	FBox PanWorldBox = FBox(ForceInit);
	TArray<TArray<FColor>> PanOnFrames;
	TArray<TArray<FColor>> PanOffFrames;
	int32 PanImgW = 0, PanImgH = 0;

	// Car-camera 180-deg PlaceAt cut state (tests real BuggyPawn chase camera + pre-physics cache invalidation)
	bool bInCut = false;
	int32 CutPass = 0; // 0=on, 1=off
	int32 CutFrame = 0;
	int32 CutShotIdx = 0;
	int32 CutCulledBeforeSnap = 0;
	FVector CutCarPos = FVector::ZeroVector;
	FVector CutBackDir = FVector(0.0, -1.0, 0.0);
	FVector CutFrontDir = FVector(0.0, 1.0, 0.0);
	FBox CutWorldBox = FBox(ForceInit);
	TArray<TArray<FColor>> CutOnFrames;
	TArray<TArray<FColor>> CutOffFrames;
	int32 CutImgW = 0, CutImgH = 0;

	// Screenshot callback buffer
	FDelegateHandle ShotHandle;
	bool bCapturePending = false;
	bool bCaptureReady = false;
	int32 CapturedW = 0, CapturedH = 0;
	TArray<FColor> CapturedPixels;
	TArray<FColor> PairOnPixels;
	int32 PairOnW = 0, PairOnH = 0;
	TArray<FLookMetric> LookMetrics;

	// ---- height cache accuracy proof (-ProofTest=heights)
	void TickHeights();
	void NextHeightMap();
	void FinishHeights();
	int32 HeightWaitFrames = 0;

	// Saved worst compare candidates kept on disk directly during finish
	FString OutDir;
};
