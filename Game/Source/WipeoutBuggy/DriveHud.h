#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "DriveHud.generated.h"

class SDriveHud;

UCLASS()
class ADriveHud : public AHUD
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Popup(const FString& Text, const FString& Sub, const FLinearColor& Color);
	void ToggleHelp();

private:
	TSharedPtr<SDriveHud> Panel;
	TSharedPtr<SWidget> Holder;
};
