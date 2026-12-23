#include "RaceGameMode.h"
#include "Engine/World.h"
#include "GameSettings.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceFlight.h"
#include "RaceTest.h"

void ARaceGameMode::InitGame(const FString& MapName, const FString& Options, FString& Error)
{
	// Not the drive mode's own version, which would start a tower round here.
	AGameModeBase::InitGame(MapName, Options, Error);
	FString Drive;
	const bool bDrive = FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Drive);
	PlayerControllerClass = bDrive ? APlayerController::StaticClass() : ARaceController::StaticClass();
	if (!bDrive) HUDClass = nullptr;
}

void ARaceGameMode::StartPlay()
{
	Super::StartPlay();
	// Test drives have the track to themselves.
	if (FString Drive; FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Drive)) return;
	Director = GetWorld()->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
	int32 Races = 0;
	ARaceTest* Test = nullptr;
	if (FParse::Value(FCommandLine::Get(), TEXT("RaceTest="), Races)) { Test = GetWorld()->SpawnActor<ARaceTest>(); Test->Prepare(*Director, Races); }
	Director->FinishSpawning(FTransform::Identity);
	if (Races) return;
	FGameSettings::Get().Start(GetWorld()); // the player's volume, view and buttons
	ARaceFlight::Begin(Director);
	if (FParse::Param(FCommandLine::Get(), TEXT("RaceLook"))) ARaceTest::Look(GetWorld());
}
