#include "DriveGameMode.h"
#include "BuggyPawn.h"
#include "DriveHud.h"
#include "DriveTest.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "MapActors.h"

ADriveGameMode::ADriveGameMode()
{
	DefaultPawnClass = ABuggyPawn::StaticClass();
	HUDClass = ADriveHud::StaticClass();
}

AActor* ADriveGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) return *It;
	return Super::ChoosePlayerStart_Implementation(Player);
}

APawn* ADriveGameMode::SpawnDefaultPawnAtTransform_Implementation(AController* Player, const FTransform& At)
{
	FTransform Where = At;
	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) Where = It->Start;
	Where.SetScale3D(FVector::OneVector);
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	P.Instigator = GetInstigator();
	return GetWorld()->SpawnActor<APawn>(GetDefaultPawnClassForController(Player), Where, P);
}

void ADriveGameMode::StartPlay()
{
	Super::StartPlay();
	GAreScreenMessagesEnabled = false; // engine warnings belong in the log, not over the game
	FString Tests;
	if (FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Tests)) GetWorld()->SpawnActor<ADriveTest>()->Begin(Tests);
}
