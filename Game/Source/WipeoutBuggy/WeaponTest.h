#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "WeaponTest.generated.h"

class ABuggyPawn;
class ACameraActor;
class ARoundController;
class ARoundGame;

/**
 * Shows weapons in a real crowd, one after the other, and takes pictures from the driver's seat and from above.
 * -WeaponTest=SharkPack5+WhaleDrop3   these, at these levels   -WeaponTest=all   every weapon at levels 1 and 5   -WeaponTest=parts   the car with every part
 * -WeaponTest=loot                    a chest, the pick, a super weapon: a picture of every step
 * -WeaponTest=chaos -Surfers=300      six weapons at once in the biggest crowd: measures the frame rate   -Mix=PersonalWave+SharkPack+...  which six
 * -Seconds=9  per weapon   -Shots=1  seconds between pictures   -Crowd=90   -Effects=MoreAtOnce3+Bounce1   -WeaponTag=name   -WeaponVideo=file.mp4 -FFmpeg=...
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
	struct FItem { FName Weapon; int32 Level = 5; };
	static FItem Parse(const FString& S);
	void Next();
	void Drive(float Dt);
	void KeepCrowd(int32 Count, float Near);
	void Shot(const FString& Name);
	void Loot(float Dt);
	void Finish();

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	UPROPERTY() TObjectPtr<ACameraActor> Sky;
	ARoundController* Player() const;
	TArray<FItem> Items, Effects, Mix;
	FString Tag = TEXT("last"), Mode;
	FFilmTape Tape;
	FRandomStream Dice;
	int32 At = -1, Surfers = 300, Crowd = 90, Step = 0, Road = 0, Taken = 0, Kills = 0;
	float Clock = 0, Rest = 2.f, Seconds = 9.f, Every = 1.f, NextShot = 0, NextToss = 2.f;
	bool bAbove = false, bReady = false;
	TArray<float> Frames;
	TArray<FString> Lines;
};
