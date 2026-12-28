#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "FrameBlackBox.h"
#include "RoundGame.h"
#include "RoundRules.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "PlayLog.generated.h"

class ABuggyPawn;
class FJsonObject;
class FJsonValue;
class UTunePanel;

/**
 * Writes down the rounds a person plays, on this computer only: what they picked and built, what hurt them, where they drove and got stuck, and which pictures took too long.
 * One file for each round in %LOCALAPPDATA%\WipeoutBuggy\Saved\Runs, one JSON object per line. Game/Tools/play_report.py reads them, docs/play-log.md explains them.
 * It only looks, four times a second, and writes a few lines when a wave is over. Nothing is ever sent anywhere.
 * Tests don't write anything, unless they are started with -PlayLog. Then the files go into the project's Saved/Runs.
 */
UCLASS()
class UPlayLog : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	static UPlayLog* Get(const UObject* Anything);
	/** Where rounds, problems and moments are kept. */
	static FString Folder(const TCHAR* Part);
	/** The version of the game, as Build.ps1 stamped it. */
	static FString GameVersion();
	/** That stamp, version.json, or nothing. Game/Tools/make_zip.py adds "for_friends" to it. */
	static TSharedPtr<FJsonObject> Stamp();
	/** Whether this is the copy that Game/Tools/make_zip.py packed for friends. */
	static bool ForFriends();
	/** Towers and what the car carries, in a word each. */
	static void Standing(const ARoundGame& Round, FJsonObject& Into);
	/** The last 15 seconds of driving, also in a race: seconds, x, y, height, speed in m/s, the car's health and the tank in percent, and G gas, B boost, D drift, A in the air. */
	TArray<TSharedPtr<FJsonValue>> LastSeconds() const;
	void ResetTrail() { Spots.Reset(); NextSpot = 0; }
	/** The file of the round that is on, or nothing. */
	FString FileNow() const { return bOpen ? File : FString(); }
	/** What happened so far goes into the file now, and not only when the wave is over. */
	void WriteNow() { if (bOpen) Flush(); }
	/** A line in the round's file, with when and where. */
	void Tell(const FString& What, const TSharedRef<FJsonObject>& More);
	void TowerSold(const class ATowerActor& Tower, int32 Paid, int32 Refund, int32 Vault, int32 Left);

	// ---- for the F1 menu
	static inline bool bOn = true;
	/** A picture that takes longer than this is written down with its place, in milliseconds. */
	static inline float SlowMs = 25.f;
	FString Told() const;
	FString BlackBoxStatus() const { return BlackBox.StatusText(); }

private:
	/** Everything a wave's line is made of. The round itself may be gone by the time the line is written. */
	struct FSeen
	{
		FRoundNews News;
		float Tank = 1.f, Car = 0.f, CarMax = 100.f;
		int32 Xp = 0, Wave = 0, Alive = 0, Opened = 0, Missed = 0, Recoveries = 0;
		ERoundPhase Phase = ERoundPhase::Ready;
		FVector At = FVector::ZeroVector;
	};
	struct FSpot { float T = 0.f, Speed = 0.f, Car = 0.f, Tank = 0.f; FVector At = FVector::ZeroVector; FString Does; };
	struct FStands { TWeakObjectPtr<const ATowerActor> Is; FName Name; int32 A = 0, B = 0; };
	struct FSlow { float Ms = 0.f, Game = 0.f, Draw = 0.f, T = 0.f; FVector At = FVector::ZeroVector; int32 Alive = 0; };

	bool Tick(float Dt);
	void EveryFrame(const ARoundGame& Round, const ABuggyPawn& Car, float Real);
	void Look(const ARoundGame& Round, const ABuggyPawn& Car);
	void Begin(const ARoundGame& Round, const ABuggyPawn& Car);
	void BeginWave();
	void EndWave();
	void WatchChests(const ARoundGame& Round);
	void WatchTowers(const ARoundGame& Round);
	void WatchCar(const ARoundGame& Round, const ABuggyPawn& Car);
	void WatchRules(const ARoundGame& Round, const ABuggyPawn& Car);
	void End(const TCHAR* Result);
	void Line(const TSharedRef<FJsonObject>& What);
	void Flush();
	/** Somebody used a line of the F1 menu. */
	void Used(const FString& Page, const FString& Name, bool bRules);

	bool bListens = false, bLogs = false, bRobot = false, bOpen = false, bEnded = false, bInWave = false, bCheats = false, bPicking = false;
	TWeakObjectPtr<const ARoundGame> Game;
	int32 Serial = -1;
	FString File, Waiting, Result;
	FSeen Now, From;
	double Last = 0, NextLook = 0, NextSpot = 0, NextRules = 0, PickSince = 0, WaveOver = 0, Settled = 0;
	float NextPath = 0.f, Between = 0.f;
	// since the wave began
	float Drove = 0.f, Boosted = 0.f, Drifted = 0.f, Flew = 0.f, Metres = 0.f, Paused = 0.f;
	int32 Peak = 0, Frames = 0, SlowFrames = 0;
	/** Surfers within 40 m of the car right now, and for this wave: seconds looked at, their sum over time, seconds with fewer than 10, and the dry spell that runs and the longest one. */
	int32 Around = 0;
	float AroundTime = 0.f, AroundSum = 0.f, AroundFew = 0.f, AroundDry = 0.f, AroundDriest = 0.f, AroundAt = -1.f;
	int32 Taken[101] = {}; // pictures by how many milliseconds they took
	TArray<FSlow> Slowest;
	TArray<TSharedPtr<FJsonValue>> Path, Signs;
	/** Which roll Signs is, see ALootField::SignsChanged. */
	int32 SignsOf = 0;
	TArray<FSpot> Spots;
	TArray<FStands> Towers;
	TSet<FString> UsedLines;
	int32 PicksSeen = 0, PutBack = 0;
	float Stood = 0.f, HurtFrom = 0.f, HurtAt = 0.f, LeakFrom = 1.f, LeakAt = 0.f;
	TMap<FString, float> HurtBy, LeakBy;
	bool bStuck = false;
	bool bHadBoss = false;
	int32 SeenWaveEvent = -1, SeenOpenedEvent = 0, SeenSupers = 0;
	FFrameBlackBox BlackBox;
	FRoundRules Rules;
	FTSTicker::FDelegateHandle Ticker;
};
