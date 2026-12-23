#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "DriveGameMode.generated.h"

/** Opens straight into driving. */
UCLASS()
class ADriveGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ADriveGameMode();
	virtual void InitGame(const FString& MapName, const FString& Options, FString& Error) override;
	virtual void StartPlay() override;
	virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
	virtual APawn* SpawnDefaultPawnAtTransform_Implementation(AController* Player, const FTransform& At) override;
};
