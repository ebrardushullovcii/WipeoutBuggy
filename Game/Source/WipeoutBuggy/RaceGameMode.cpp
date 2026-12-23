#include "RaceGameMode.h"
#include "Engine/World.h"
#include "RaceDirector.h"
#include "RaceHud.h"
#include "RaceTest.h"

ARaceGameMode::ARaceGameMode()
{
	HUDClass = ARaceHud::StaticClass();
}

void ARaceGameMode::StartPlay()
{
	Super::StartPlay();
	Director = GetWorld()->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
	int32 Races = 0;
	ARaceTest* Test = nullptr;
	if (FParse::Value(FCommandLine::Get(), TEXT("RaceTest="), Races)) { Test = GetWorld()->SpawnActor<ARaceTest>(); Test->Prepare(*Director, Races); }
	Director->FinishSpawning(FTransform::Identity);
}
