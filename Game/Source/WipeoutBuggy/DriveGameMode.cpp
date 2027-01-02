#include "DriveGameMode.h"
#include "BuggyPawn.h"
#include "DriveHud.h"
#include "DriveTest.h"
#include "LevelChangeTest.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "MapTour.h"
#include "FingerSettingsTest.h"
#include "MenuTest.h"
#include "Misc/ConfigCacheIni.h"
#include "ProofTest.h"
#include "RaceTest.h"
#include "RoundController.h"
#include "RoundTest.h"
#include "SpeedSwitches.h"
#include "SpeedTest.h"
#include "TowerTest.h"
#include "TrapTest.h"
#include "WalkTape.h"
#include "WeaponTest.h"
#include "WeaponTells.h"

ADriveGameMode::ADriveGameMode()
{
	DefaultPawnClass = ABuggyPawn::StaticClass();
	HUDClass = ADriveHud::StaticClass();
}

void ADriveGameMode::InitGame(const FString& MapName, const FString& Options, FString& Error)
{
	Super::InitGame(MapName, Options, Error);
	// Test drives and -JustDrive have the island to themselves. Everything else is a round.
	// A package can be made for driving only with JustDrive=True under [WipeoutBuggy] in DefaultGame.ini.
	FString Tests;
	bool bJustDrive = false;
	GConfig->GetBool(TEXT("WipeoutBuggy"), TEXT("JustDrive"), bJustDrive, GGameIni);
	if (bJustDrive || FParse::Value(FCommandLine::Get(), TEXT("TrapTest="), Tests) || FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Tests) || FParse::Param(FCommandLine::Get(), TEXT("JustDrive"))) return;
	PlayerControllerClass = ARoundController::StaticClass();
	HUDClass = nullptr;
}

AActor* ADriveGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
	if (TActorIterator<ADriveMap> It(GetWorld()); It) return *It;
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
	// Every level comes through here before anything in it begins, races too. What the weapons of the last one told the game is over.
	FWeaponTells::Clear();
	Super::StartPlay();
	GAreScreenMessagesEnabled = false; // engine warnings belong in the log, not over the game
	FSpeedSwitches::ApplyCommandLine();
	FString Tests;
	if (FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Tests)) GetWorld()->SpawnActor<ADriveTest>()->Begin(Tests);
	if (FParse::Param(FCommandLine::Get(), TEXT("RaceTrip"))) ARaceTest::Trip(GetWorld());
	if (FParse::Value(FCommandLine::Get(), TEXT("TrapTest="), Tests)) GetWorld()->SpawnActor<ATrapTest>();
	FMapTour::Start(GetWorld());
	FFingerSettingsTest::Start(GetWorld());
	FWalkTape::Start(GetWorld());
	FLevelChangeTest::Start(GetWorld());
	if (FParse::Value(FCommandLine::Get(), TEXT("MenuTest="), Tests)) GetWorld()->SpawnActor<AMenuTest>()->Begin(Tests);
	if (FParse::Value(FCommandLine::Get(), TEXT("RoundTest="), Tests))
	{
		// Use the same scripted drives with the round's finds, towers and effects present.
		if (Tests == TEXT("drives")) GetWorld()->SpawnActor<ADriveTest>()->Begin(TEXT("all"));
		else GetWorld()->SpawnActor<ARoundTest>()->Begin(Tests);
	}
	if (FParse::Value(FCommandLine::Get(), TEXT("SpeedTest="), Tests)) ASpeedTest::Start(GetWorld(), Tests);
	else ASpeedTest::Resume(GetWorld());
	if (FParse::Value(FCommandLine::Get(), TEXT("TowerTest="), Tests)) GetWorld()->SpawnActor<ATowerTest>()->Begin(Tests);
	if (FParse::Value(FCommandLine::Get(), TEXT("WeaponTest="), Tests)) GetWorld()->SpawnActor<AWeaponTest>()->Begin(Tests);
	if (FParse::Value(FCommandLine::Get(), TEXT("ProofTest="), Tests)) GetWorld()->SpawnActor<AProofTest>()->Begin(Tests);
}
