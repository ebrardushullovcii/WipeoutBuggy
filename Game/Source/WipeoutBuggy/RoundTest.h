#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "BuggySim.h"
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
 * -RoundTest=cars             every car from outside and from the driver's seat, as pictures
 * -RoundTest=idle             nobody plays: how fast the tank falls
 */
UCLASS()
class ARoundTest : public AActor
{
	GENERATED_BODY()

public:
	ARoundTest();
	void Begin(const FString& Names);
	virtual void Tick(float Dt) override;

private:
	struct FStyle { int32 Towers = 5; float PerWave = 0.6f, Xp = 0.8f, Fight = 0.7f, KeepAway = 7.f, Chest = 0.65f; };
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
	int32 PickLoot(const TArray<struct FOffer>& Offers);
	void Crowd(float Dt);
	void Tour(float Dt);
	// ---- loot
	TMap<FName, float> Taste;
	/** Chests this player has given up on, by the moment they appeared. */
	TSet<double> GivenUp;
	double GoalChest = -1;
	TArray<TSharedPtr<FJsonValue>> Supers;
	int32 TourStep = 0, FromWave = 0, StartXp = 0;
	float MostSeconds = 0.f;
	/** Where the camera rides along beside the car, in the car's own directions, and what the car does meanwhile. For the tour of all cars. */
	FVector Beside = FVector::ZeroVector;
	FBuggyInput TourKeys;
	FFilmTape Tape;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	TArray<FString> Plan;
	FString Now, Tag = TEXT("last"), ShotPlan;
	FStyle Style;
	FRandomStream Dice;
	int32 Index = -1, MainPath[4] = { 0, 0, 0, 0 }, Surfers = 290, SavedSite = INDEX_NONE, SeenWave = 0;
	float Like[4] = { 1, 1, 1, 1 }, Clock = 0.f, NextShop = 0.f, NextDecision = 0.f, Angle = 0.f, Orbit = 0.f, Rest = 0.f, NextShot = 0.f, ShotEvery = 0.f, Skill = 0.6f;
	FName SavedType;
	FVector2f Goal = FVector2f::ZeroVector;
	bool bGoal = false, bRepair = false, bPlaying = false, bCrowdOut = false;
	TArray<float> Frames;
	TArray<FString> StandPlaces;
	TArray<TSharedPtr<FJsonValue>> Report, WaveRows;
	float WaveTankWas = 1.f, StandTime = 0.f;
	int32 Stands = 0, KillsWas = 0;
};
