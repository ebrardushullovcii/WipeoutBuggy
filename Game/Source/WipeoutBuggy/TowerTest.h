#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "TowerTest.generated.h"

class ABuggyPawn;
class ARoundController;
class ARoundGame;
class ATowerActor;
class FOutputDevice;

/**
 * Tries out one tower. -TowerTest=sites+ramps+tiers+film  in that order  -Tower=RampTower  -TowerTag=name  -Site=12 (number on the map, otherwise a good one)
 * sites   which squares it fits on, and how
 * ramps   drives every car over Kicker's ramp: 3 speeds, beside the middle, crooked, from both sides.  -Cars=Buggy+MonsterTruck  -Stunt=0+1+6 tiers of her first path
 * tiers   a picture of every tier, with a crowd in front
 * throws  Big Phony's handbags from the hand to the last tug, a picture every tenth of a second, and how he topples.  -Mixes=00+40+62
 * tank    do floods from the water cannon reach surfers who are already at the tank?
 * smash   freezes a boss with Absolute Zero and rams it
 * merged  builds and merges one (-Merged=CarWash) or all (-Merged=all) merged towers, takes standing and attack pictures, measures hits/damage/frames, sells or splits and restarts
 * crowd_endplay  ends ACrowd before an occupied Sublet Hotel and a busy Whistler, checking Detach() and tower EndPlay()
 * film    from the driver's seat.  -Mixes=00+32+62  -TowerVideo=file.mp4 -FFmpeg=...
 * Results go to Saved/TowerTests.
 */
UCLASS()
class ATowerTest : public AActor
{
	GENERATED_BODY()

public:
	ATowerTest();
	void Begin(const FString& What);
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	struct FCase { FName Car; int32 Tier; float Speed, Off, Turn; int32 Side; };
	void NextPart();
	void Finish();
	void Sites();
	/** The tower on its square with these tiers. Everything else is gone. */
	ATowerActor* Put(int32 A, int32 B);
	/** Keeps this many surfers on the road next to the tower. */
	void KeepCrowd(int32 Count);
	void StartCase();
	void EndCase(const TCHAR* Why);
	void Ramps(float Dt);
	void Tiers(float Dt);
	void Film(float Dt);
	void AtTank(float Dt);
	void Smash(float Dt);
	void Throws(float Dt);
	float Next = 0.f;
	int32 Shots = 0;
	FVector Bag = FVector::ZeroVector;
	void Merged(float Dt);
	void StartMerged();
	void KeepMergedCrowd(int32 Count);
	void LookMerged(float Yaw, float Back, float Up, float High, float ForwardShift = 0.f);
	void RecordMerged(int32 LeftTowers, int32 LeftActors, int32 LeftSurfers);
	void FinishMerged();
	void StartCrowdEndPlay();
	void CrowdEndPlay(float Dt);
	/** For those two: health of everyone last frame, and what they lost. */
	TMap<int32, float> Healths;
	TSet<int32> Hurt;
	float Lost = 0.f;
	void Look(float Yaw, float Back, float Up, float At);
	void Shot(const FString& Name);
	ARoundController* Player() const;

	TArray<FString> Parts;
	FString Tag = TEXT("last"), Part;
	FName Wanted = "RampTower", Type = "RampTower";
	int32 PartAt = -1, SiteId = 0, Site = INDEX_NONE, At = -1, Step = 0;
	float Clock = 0.f, Wait = 2.f;
	TArray<FCase> Cases;
	TArray<FIntPoint> Mixes;
	TArray<FString> Lines;
	/** One line per car, tier and speed. */
	struct FSum { int32 Tries = 0, Flew = 0, Clean = 0, Stopped = 0, Scraped = 0, Flips = 0; float Air = 0.f, High = 0.f, Far = 0.f, Keeps = 1.f; TArray<FString> Bad; };
	TMap<FString, FSum> Sums;
	bool bUp = false, bLanded = false, bTouched = false;
	float Slowest = 0.f, Highest = 0.f, Resting = 0.f;
	FVector From = FVector::ZeroVector;
	FBuggyLanding Landing;
	FFilmTape Tape;

	struct FMergedRun
	{
		TArray<FName> Queue;
		TArray<FString> Report, Csv;
		FName Current = NAME_None;
		FString DisplayName;
		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE, Road = 0;
		int32 Phase = 0, ShotIdx = 0, PauseFrames = 0;
		int32 AttackCount = 0, OwnHits = 0;
		float PhaseTime = 0.f, ShotTimer = 0.f, DamageBefore = 0.f, OwnDamage = 0.f, TotalDamage = 0.f;
		bool bMergedOk = false, bModelOk = false, bAttackShotA = false, bAttackShotB = false;
		bool bWasAnyRound = false, bWasFree = false;
		FString SplitNote;
		TSet<int32> HitIds, WetIds, StoppedIds, HeldIds, FrozenIds, KnockedIds, LuredIds, KilledIds;
		TArray<float> FramesMs;
	};
	FMergedRun Merge;
	struct FCrowdEndRun
	{
		TWeakObjectPtr<ATowerActor> Sublet, Whistler;
		int32 SubletSite = INDEX_NONE, WhistlerSite = INDEX_NONE;
	};
	FCrowdEndRun CrowdEnd;
	TSharedPtr<FOutputDevice> LogCatcher;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	UPROPERTY() TObjectPtr<ATowerActor> Tower;
	FRandomStream Dice;
};
