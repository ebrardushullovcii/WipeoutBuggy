#include "RaceGameMode.h"
#include "RaceMoment.h"
#include "Engine/World.h"
#include "GameSettings.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RaceClub.h"
#include "RaceClubGhost.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceFlight.h"
#include "RaceNet.h"
#include "RaceSpectators.h"
#include "RaceTest.h"
#include "SpeedSwitches.h"
#include "SpeedTest.h"
#include "TogetherTest.h"

void ARaceGameMode::InitGame(const FString& MapName, const FString& Options, FString& Error)
{
	// Not the drive mode's own version, which would start a tower round here.
	AGameModeBase::InitGame(MapName, Options, Error);
	FString Drive;
	const bool bDrive = FParse::Value(FCommandLine::Get(), TEXT("TrapTest="), Drive) || FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Drive);
	PlayerControllerClass = bDrive ? APlayerController::StaticClass() : ARaceController::StaticClass();
	if (!bDrive) HUDClass = nullptr;
}

void ARaceGameMode::StartPlay()
{
	Super::StartPlay();
	FSpeedSwitches::ApplyCommandLine();
	if (FString Tag; FParse::Value(FCommandLine::Get(), TEXT("TrapTest="), Tag)) return;
	// Test drives have the track to themselves.
	if (FString Drive; FParse::Value(FCommandLine::Get(), TEXT("DriveTest="), Drive)) return;
	Director = GetWorld()->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
	int32 Races = 0;
	ARaceTest* Test = nullptr;
	if (FParse::Value(FCommandLine::Get(), TEXT("RaceTest="), Races)) { Test = GetWorld()->SpawnActor<ARaceTest>(); Test->Prepare(*Director, Races); }
	FString SpeedPlan;
	const bool bSpeedTest = FParse::Value(FCommandLine::Get(), TEXT("SpeedTest="), SpeedPlan) || ASpeedTest::IsRunning();
	if ((bSpeedTest || FTogetherTest::IsOn()) && !Races)
	{
		FRaceRivalRow SpeedBot;
		SpeedBot.Pace = 1.f; SpeedBot.Fight = 0.35f; SpeedBot.Brave = 0.45f; SpeedBot.Slips = 1.2f; SpeedBot.ItemWait = 1.6f; SpeedBot.Tricks = 0.45f;
		Director->SetBot(&SpeedBot, 1.f);
	}
	// A cup, a duel and so on. Without one it's the plain race, for tests and reports. Nobody finds an old one here: whatever opens a race sets it or clears it.
	FRaceClub::Now = FRaceClub::Next.Get(FRaceClub::FStart());
	FRaceClub::Next.Reset();
	if (FRaceClub::IsOn() && FRaceFeel::TrackOf(*GetWorld()->GetMapName()) == FRaceClub::Now.Setup.Course) Director->Give(FRaceClub::Now.Setup); else FRaceClub::Now = FRaceClub::FStart();
	Director->FinishSpawning(FTransform::Identity);
	ARaceClubGhost::Begin(Director);
	ARaceSpectators::Begin(Director);
	if (bSpeedTest)
	{
		if (!SpeedPlan.IsEmpty()) ASpeedTest::Start(GetWorld(), SpeedPlan);
		else ASpeedTest::Resume(GetWorld());
		return;
	}
	if (Races) return;
	FGameSettings::Get().Start(GetWorld()); // the player's volume, view and buttons
	if (!FRaceNet::Now() && !FRaceMoment::Arrive(*Director)) ARaceFlight::Begin(Director); // online the countdown waits for nobody's camera
	if (FParse::Param(FCommandLine::Get(), TEXT("RaceLook"))) ARaceTest::Look(GetWorld());
}
