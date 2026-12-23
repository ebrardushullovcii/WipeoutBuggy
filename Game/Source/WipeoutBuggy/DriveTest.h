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
	float DiceClock = 0.f, DriftHold = 0.f;

	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
};
