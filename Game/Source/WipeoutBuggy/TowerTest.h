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
class FJsonValue;

/**
 * Tries out one tower. -TowerTest=sites+ramps+tiers+film  in that order  -Tower=RampTower  -TowerTag=name  -Site=12 (number on the map, otherwise a good one)
 * sites   which squares it fits on, and how
 * ramps   drives every car over Kicker's ramp: 3 speeds, beside the middle, crooked, from both sides.  -Cars=Buggy+MonsterTruck  -Stunt=0+1+6 tiers of her first path
 * tiers   a picture of every tier, with a crowd in front
 * tank    do floods from the water cannon reach surfers who are already at the tank?
 * smash   freezes a boss with Absolute Zero and rams it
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
	TArray<TSharedPtr<FJsonValue>> Rows;
	/** One line per car, tier and speed. */
	struct FSum { int32 Tries = 0, Flew = 0, Clean = 0, Stopped = 0, Scraped = 0, Flips = 0; float Air = 0.f, High = 0.f, Far = 0.f, Keeps = 1.f; TArray<FString> Bad; };
	TMap<FString, FSum> Sums;
	bool bUp = false, bLanded = false, bTouched = false;
	float Slowest = 0.f, Highest = 0.f, Resting = 0.f;
	FVector From = FVector::ZeroVector;
	FBuggyLanding Landing;
	FFilmTape Tape;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	UPROPERTY() TObjectPtr<ATowerActor> Tower;
	FRandomStream Dice;
};
