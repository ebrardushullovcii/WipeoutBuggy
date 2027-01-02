#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "GameFramework/Actor.h"
#include "DriveTest.generated.h"

class ABuggyPawn;
class FJsonObject;

/**
 * Drives the car along scripted lines and writes down what happened.
 * -DriveTest=all or a comma list of names from Tests/drives.json. Results go to Saved/DriveTests.
 */
UCLASS()
class ADriveTest : public AActor
{
	GENERATED_BODY()

public:
	ADriveTest();
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Begin(const FString& Names);
	virtual void Tick(float Dt) override;

private:
	/** Things put in the way for one run. */
	void PlaceProps(const TArray<TSharedPtr<FJsonValue>>& List);
	UPROPERTY() TArray<TObjectPtr<AActor>> Props;
	int32 Rollovers = 0;
	float MaxSide = 0.f;
	bool bOver = false;

	void StartRun();
	void EndRun(const TCHAR* Why);
	void Steer(float Dt);
	void Finish();
	void Film();
	void PressButtons(float Dt);

	TArray<TSharedPtr<FJsonObject>> Runs;
	TArray<TSharedPtr<FJsonValue>> Report;
	TArray<TSharedPtr<FJsonValue>> Jumps;
	TArray<FVector> Path;
	TArray<float> Speeds;
	FString Trace;
	int32 Index = -1, Leg = 0, StartRecoveries = 0, StartTroubles = 0;
	float Clock = 0.f, Wait = 1.2f, Limit = 20.f, TrickClock = -1.f;
	bool bRunning = false, bShow = false, bAir = false, bBoostNow = false;
	FVector TakeOff = FVector::ZeroVector, TakeOffVel = FVector::ZeroVector;
	float Apex = 0.f, MaxSpeed = 0.f, MaxSlip = 0.f, DriftTime = 0.f, BoostTime = 0.f, SlowTime = 0.f, MinUp = 1.f, Clearance = 0.f, Travelled = 0.f, MaxDepth = 0.f;
	FVector LastPos = FVector::ZeroVector;
	TSharedPtr<FJsonObject> Pending;
	float PendingClock = 0.f, ShotEvery = 0.f, NextShot = 0.f;
	/** -DriveVideo=file.mp4 -FFmpeg=ffmpeg.exe films the runs, one frame per game frame. */
	FString Video, FFmpeg;
	FILE* Pipe = nullptr;
	TArray<float> Track;
	int32 Frames = 0;
	bool bButtons = false;
	int32 ButtonStep = -1;
	float ButtonClock = 0.f;
	FVector ButtonStart = FVector::ZeroVector;
	float ButtonYaw = 0.f, ButtonSpeed = 0.f, ButtonBest = 0.f;
	FRandomStream Dice;
	FBuggyInput Rolled;
	float DiceClock = 0.f, DriftHold = 0.f, StillClock = 0.f;
	FVector StillAt = FVector::ZeroVector;
	FVector LastCam = FVector::ZeroVector;
	int32 CamJumps = 0, CamInside = 0, CamRecoveries = 0;
	float CamWorst = 0.f, CamNear = 1e9f;
	/** -DriveLoose: every half second something loose from the level flies between the car and the camera. -DriveLoose=Walls lets the camera take them for walls, as it did until 2 January. */
	void ThrowLoose(float Dt);
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Loose;
	float LooseClock = 0.f, LooseStep = 0.f, LooseNear = 1e9f, LooseFar = 0.f, LooseWas = 0.f;
	int32 LooseThrown = 0;
	FString CamNearBy;
	TArray<FString> CamSpots;
	float WeaveSide = 1.f, WeaveClock = 0.f, WeaveWorst = 0.f, WeaveSum = 0.f, SlowestWeave = 0.f;
	int32 Weaves = 0;
	bool bWeaveDone = true;
	bool bWeaveStraight = true;
	float WeaveStraight = 0.f;
	float StandTime = 0.f, GasAtTakeoff = 1.f;
	int32 Stands = 0, StartHops = 0;
	/** "swap": {"car": "MonsterTruck", "at": 3} changes the car in the middle of a run, with the call the F1 menu uses. The run says what the slide and the speed did. */
	TSharedPtr<FJsonObject> SwapNote;
	FName SwapBack;
	float SwapAt = -1.f, SwapSince = -1.f, SwapSpeed = 0.f, SwapSlip = 0.f, SwapSlowest = 0.f, SwapFastest = 0.f, SwapLeastSlip = 0.f, SwapMostSlip = 0.f, SwapSlid = 0.f, SwapFloor = 0.f, SwapRise = 0.f;
	float SwapWorldRise = 0.f;
	bool bSwapSawRoad = true;
	int32 SwapFrames = 0;

	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
};
