#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "RaceHud.generated.h"

/** Everything the race shows on screen. */
UCLASS()
class ARaceHud : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;
};
