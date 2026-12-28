#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "WeaponTest.generated.h"

class ABuggyPawn;
class ARoundController;
class ARoundGame;

/**
 * Shows weapons in a real crowd, one after the other, and takes pictures from the driver's seat and from above.
 * -WeaponTest=SharkPack5+WhaleDrop3   these, at these levels   -WeaponTest=all   every weapon at levels 1 and 5   -WeaponTest=parts   the car with every part
 * -WeaponTest=loot                    a chest, the pick, a super weapon: a picture of every step
 * -WeaponTest=chaos -Surfers=300      six weapons at once in the biggest crowd: measures the frame rate   -Mix=PersonalWave+SharkPack+...  which six
 * -Cover                              no pictures: how much of the picture and of the road ahead each weapon takes, into numbers.txt. -ViewMode=0 as it is, 1 as on 23 December, 2 the first calm version, 3 as it is without limits
 *                                     -ViewLate=0.5  the limits as in the middle of a round   -ClearFight=0  fights as pale as they were   -Tough=100  so many times the usual health, 3 if you leave it out
 * -Reach                              the same, and how many hits land where nothing of the weapon is seen, and how far away
 * -WeaponTest=SharkPack1~BeachBall1+SharkPack5~BeachBall5   with ~ several weapons are on the car at once
 * -Quick                              draws nothing but the pictures it keeps, and waits for a hit in every second one: all weapons in minutes on a computer without a graphics card
 * -FilmFrom=4                         only the driver's view, every frame from this second on, to make a film of it. Needs -benchmark -UseFixedTimeStep -FPS=15
 * -TowerTornadoes=3                   so many tornadoes from towers stand on the road ahead, and the car drives close past them. They do no damage
 * -TowerJets=1                         with it: how strong their clear jets are, as ViewTowerTwisters in rules.csv. 0 is the single spinning piece
 * -React=Popsicle                     sets off this reaction of endless near the car every four seconds. Names as in EndlessReactions.cpp
 * -MergedTower=SlushieMachine         builds the two towers of this merge ahead of the car and merges them
 * -FirstWave                          starts the first wave, for signs that only come in a fight
 * -GoldCrown=Freezer                  builds this tower ahead of the car, finishes its paths as far as the round allows, and puts the gold crown on every tower
 * -GhostSheet=TowTruck                the ghost cars wear this car's sheet, whatever car drives. Names as in car_extras.csv, and Buggy, Motorcycle, Monster
 * -Each=9  seconds per weapon (Seconds= belongs to the engine)   -Shots=1  seconds between pictures   -Crowd=90   -Effects=MoreAtOnce3+Bounce1   -WeaponTag=name   -WeaponVideo=file.mp4 -FFmpeg=...
 */
UCLASS()
class AWeaponTest : public AActor
{
	GENERATED_BODY()

public:
	AWeaponTest();
	void Begin(const FString& What);
	virtual void Tick(float Dt) override;

private:
	struct FItem { FName Weapon; int32 Level = 5; TArray<FItem> With; };
	static FItem Parse(const FString& S);
	void Next();
	void Drive(float Dt);
	void PlaceTornadoes(float Dt);
	void KeepCrowd(int32 Count, float Near);
	void Shot(const FString& Name);
	void Loot(float Dt);
	void Finish();
	/** How far from everything it shows a weapon hits. */
	void MeasureReach(float Dt);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	ARoundController* Player() const;
	TArray<FItem> Items, Effects, Mix;
	FString Tag = TEXT("last"), Mode;
	FFilmTape Tape;
	FRandomStream Dice;
	int32 At = -1, Surfers = 300, Crowd = 90, Step = 0, Road = 0, Taken = 0, Kills = 0;
	float Clock = 0, Rest = 2.f, Seconds = 9.f, Every = 1.f, NextShot = 0, NextToss = 2.f;
	bool bAbove = false, bReady = false, bCover = false, bReach = false;
	/** Only draws the pictures it keeps, and waits a moment for a hit to be in every second one. LastDealt is the damage up to the last picture. */
	bool bQuick = false;
	/** From this second on every frame is kept. Below 0 it isn't a film. */
	float FilmFrom = -1.f;
	/** How many tornadoes from towers the car should pass, and how many of them are there already. */
	int32 TowerTornadoes = 0, Placed = 0;
	float LastDealt = 0.f;
	/** Shares of the picture and of the road, a pair per frame, and how much was counted up to the last one. */
	TArray<float> OfPicture, OfRoad;
	/** With -Cover: how much of the surfers' own colours is hidden by white and ice, added up over all surfers and pictures. Pale counts those who have lost more than a third. */
	double Hidden = 0., Pale = 0., Looked = 0.;
	/** How many times as much a surfer in the crowd can take. Late in a round it's a lot. */
	float Tough = 3.f;
	double Counted = 0.;
	/** For every hit how far outside of everything the weapon showed it was, in cm. */
	TArray<float> Gaps;
	/** Metres. A car that got stuck says nothing about its weapons. */
	float Drove = 0.f;
	TArray<float> Frames;
	int32 Quiet = 0;
	TArray<FString> Lines;
};
