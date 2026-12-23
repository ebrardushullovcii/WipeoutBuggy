#pragma once

#include "CoreMinimal.h"
#include "DriveGameMode.h"
#include "GameFramework/HUD.h"
#include "RaceGameMode.generated.h"

class ARaceDirector;

/** The race level: the buggy on the grid, seven rivals and a director that runs it all. */
UCLASS()
class ARaceGameMode : public ADriveGameMode
{
	GENERATED_BODY()

public:
	ARaceGameMode();
	virtual void StartPlay() override;
	ARaceDirector* GetDirector() const { return Director; }

private:
	UPROPERTY() TObjectPtr<ARaceDirector> Director;
};
