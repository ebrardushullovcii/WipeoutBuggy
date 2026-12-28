#pragma once

#include "CoreMinimal.h"
#include "DriveLog.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "BuggySim.h"
#include "RouteFinder.h"
#include "RoundTest.generated.h"

class ABuggyPawn;
class ARoundController;
class ARoundGame;
class ATowerActor;
class FJsonValue;

/**
 * Plays whole rounds by itself with real driving. The player is the one from sim/players.mjs, so results can be compared with docs/balance.md.
 * -RoundTest=mixed+car+tower  one round per name, in that order   -Rounds=3  that many of each   -Difficulty=Medium  -Seed=1  -RoundTag=name
 * -RoundTest=crowd            the biggest crowd at once, to measure the frame rate   -Surfers=290
 * -RoundTest=tour             opens every screen once and takes a picture of each
 * -RoundVideo=file.mp4 -FFmpeg=...  films it   -FromWave=4 -Xp=900  starts there with that much XP   -RoundSeconds=60  stops after that long
 * -RoundTest=newbosses        the five bosses of the new maps with every move of theirs, as pictures
 * -RoundTest=cars             every car from outside and from the driver's seat, as pictures
 * -Build=RampTower+Freezer    only these towers   -Path=a or b  always this path first, for the first of them
 * -RoundTest=idle             nobody plays: how fast the tank falls
 * -RoundMoments               takes a picture at every wave, boss, big leak, standstill and reset, and at the end. The report lists them with everything about that moment.
 * -RoundFrom=file or folder   goes on from saved rounds or moments (see Moments.h), one after the other, opens their maps and takes a picture of each, from behind the car and from above
 *                             -MomentAfter=1.5+10 says after how many seconds, -MomentView=car or above only one of the two. With -RoundMoments it plays on to the end.
 * -ToCrowd=1                  the driver heads for the biggest crowd wherever it is, like somebody who follows the arrow. Good for films of big crowds, bad for the tank
 * -RoundTest=film             always the same route through the crowd on the first road, to film two versions side by side
 */
UCLASS()
class ARoundTest : public AActor
{
	GENERATED_BODY()

public:
	ARoundTest();
	void Begin(const FString& Names);
	/** Plays along in somebody else's test: writes its report, but leaves the game running. */
	bool bGuest = false;
	virtual void Tick(float Dt) override;

private:
	struct FStyle { int32 Towers = 5; float PerWave = 0.6f, Xp = 0.8f, Fight = 0.7f, KeepAway = 7.f, Chest = 0.65f, Crowd = 0.f; };
	void StartRound();
	void EndRound(const TCHAR* Why);
	void Finish();
	void Shop();
	bool Wants(int32& Site, FName& Type, ATowerActor*& Tower, int32& Path, int32& Cost);
	bool Waits(const ATowerActor& T) const;
	int32 NextPath(const ATowerActor& T, bool bFree) const;
	int32 PickSite(FName Type);
	void Decide();
	void Drive(float Dt);
	/** Where to steer right now to get there by road, bridge or whatever a car can drive. bEnds: nothing leads all the way, and this is as close as it gets. */
	FVector2f Steer(const FVector2f& To, bool& bCorner, bool& bEnds);
	FRouteFinder Finder;
	TArray<FVector> Route;
	FVector2f RouteTo = FVector2f::ZeroVector;
	float NextRoute = 0.f;
	int32 FilmStop = 0;
	int32 PickLoot(const TArray<struct FOffer>& Offers);
	void Crowd(float Dt);
	void Tour(float Dt);
	/** Opens every page of the F1 menu while the car drives on, clicks through it with a made-up mouse and takes pictures. */
	void ClickMenu(float Dt);
	/** What a crowd does to the car: once fast through the middle of it, and once stuck in it. */
	void InTheCrowd(float Dt);
	float HealthWas = 0.f, StageAt = 0.f;
	// ---- loot
	TMap<FName, float> Taste;
	/** Chests where a jump just went wrong, by the moment they appeared, and when to try again. As in the simulation a miss costs a few seconds, not the chest. */
	TMap<double, float> Missed;
	int32 Misses = 0;
	/** Why chests stayed closed: a jump went wrong, the time ran out on the way, or this player never went there. */
	TSet<double> Headed, Judged;
	int32 LostJump = 0, LostTime = 0, LostNever = 0;
	double GoalChest = -1;
	TArray<TSharedPtr<FJsonValue>> Supers;
	/** Every chest: its wave, the cards in it and the one that was taken. */
	TArray<TSharedPtr<FJsonValue>> CardLog;
	int32 TourStep = 0, FromWave = 0, StartXp = 0;
	float MostSeconds = 0.f;
	/** Over a ramp on purpose: which tower, from which side (0 not now), and when next. */
	int32 RampTower = INDEX_NONE, RampSide = 0, RampLeg = 0;
	float NextRamp = 0.f, RampTime = 0.f;
	bool TakeRamp(FBuggyInput& In, float Dt);
	TArray<FName> Allowed;
	/** Where the camera rides along beside the car, in the car's own directions, and what the car does meanwhile. For the tour of all cars. */
	FVector Beside = FVector::ZeroVector;
	FBuggyInput TourKeys;
	FFilmTape Tape;
	/** A round somebody has played, driven again. */
	FDriveLog Drives;
	// ---- pictures of the moments worth looking at
	void Moment(const FString& What);
	void WatchMoments();
	/** The robot goes on from this file, instead of from the start. False when that has to wait for another map or can't be done. */
	bool Bring(const FString& File);
	/** The pictures of a moment from a file: when, and from where. */
	void TakePhotos(float Dt);
	/** Not before they are taken, or the towers would be others. */
	bool PhotosDone() const { return !PhotoAt.IsValidIndex(NextPhoto) && !Above; }
	void LookFromAbove(bool bOn);
	TArray<FString> Files;
	TArray<float> PhotoAt;
	FString Brought, PhotoOf;
	float PhotoClock = 0.f, AboveAt = 0.f;
	int32 NextPhoto = 0, Above = 0;
	bool bPlaysOn = false, bFromCar = true, bFromAbove = true;
	bool bMoments = false, bBossSeen = false, bResultNext = false;
	TArray<FString> PicturesWaiting;
	TArray<TSharedPtr<FJsonValue>> MomentRows;
	float MiddleAt = 0.f, BossAt = 0.f, NextLeak = 0.f, NextStuck = 0.f, LeakFrom = 1.f, LeakSince = 0.f;
	int32 MomentWave = 0, StandsSeen = 0, ResetsSeen = 0;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	TArray<FString> Plan;
	FString Now, Tag = TEXT("last"), ShotPlan;
	FStyle Style;
	FRandomStream Dice;
	int32 Index = -1, MainPath[15] = {}, Surfers = 290, SavedSite = INDEX_NONE, SeenWave = 0;
	float Like[15] = {}, Clock = 0.f, NextShop = 0.f, NextDecision = 0.f, Angle = 0.f, Orbit = 0.f, Rest = 0.f, NextShot = 0.f, ShotEvery = 0.f, Skill = 0.6f;
	FName SavedType;
	FVector2f Goal = FVector2f::ZeroVector;
	bool bGoal = false, bRepair = false, bPlaying = false, bCrowdOut = false, bDrifting = false, bBoosting = false;
	/** For the biggest crowd: how many towers stand around, and which weapons fire. */
	int32 CrowdTowers = 9;
	FString CrowdArms;
	double MoveMs = 0, DrawMs = 0, GameMs = 0, RenderMs = 0, GpuMs = 0;
	TArray<float> Frames;
	TArray<FString> StandPlaces;
	TArray<TSharedPtr<FJsonValue>> Report, WaveRows;
	/** For the report: the lines of the F1 menu that differed from the game's own values when the round began, and the cheats that were on in the F1 file and that this run switched off. */
	TArray<FString> F1Lines, CheatsOff;
	float WaveTankWas = 1.f, StandTime = 0.f;
	int32 Stands = 0, KillsWas = 0;
	/** How the car was driven while a wave was on, and what was already lost when it began. */
	float Drove = 0.f, Flew = 0.f, Boosted = 0.f, Drifted = 0.f, Metres = 0.f;
	int32 WavePeak = 0, ChestsWas = 0;
	/** How much is going on around the car, for every wave: seconds, surfers within 40 m added up over them, seconds with fewer than 10 of them, everybody on the map, the biggest crowd anywhere in a square of 60 m, how far away that one is, and the most that were ever within 40 m of the car. */
	struct FAround { float Seconds = 0.f, Near = 0.f, Empty = 0.f, Quiet = 0.f, Longest = 0.f, All = 0.f, Most = 0.f, Away = 0.f; int32 Peak = 0; };
	TMap<int32, FAround> Around;
	float AroundRest = 0.f;
	/** The crowd he is driving to. */
	FVector2f ToCrowd = FVector2f::ZeroVector;
	TMap<FString, float> TankByWas, CarByWas;
	/** The clock and how full the tank was, twice a second while a wave is on. */
	TArray<FVector2f> TankTrail;
};
