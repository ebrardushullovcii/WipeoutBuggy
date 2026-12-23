#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "TunePanel.generated.h"

class UBuggyTuning;

/**
 * F1: a plain list of the driving numbers that matter most, changed with the arrow keys while driving.
 * Changed lines are kept outside the game's folder, in %LOCALAPPDATA%\WipeoutBuggy\Saved\DrivingTune.json, so a new version never touches them.
 * Test drives ignore the file.
 */
UCLASS()
class UTunePanel : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Returns true when the key was for the panel. */
	bool Key(const FKey& K);
	static FString File();
	/** 0 a new buggy, 1 today's with the player's own changes, 2 one with every upgrade. The numbers come from data/README.md. */
	void PickCar(int32 Which);
	/** Switches through all cars and back, and says whether every number is the same as before. For tests. */
	bool CheckCars();

private:
	struct FLine
	{
		const TCHAR* Name; const TCHAR* Unit;
		FName Field;
		float Step, Least, Most;
		int32 Digits;
		/** From the number in the tuning to the one people read, and back. */
		TFunction<float(float)> Show, Hide;
		float Default = 0.f;
	};
	float Get(const FLine& L) const;
	void Set(const FLine& L, float Shown);
	bool Changed(const FLine& L) const { return !FMath::IsNearlyEqual(Get(L), L.Default, L.Step * 0.05f); }
	void Load();
	void Save() const;
	void Open(bool bOn);

	TArray<FLine> Lines;
	/** -1 is the line that picks the car. */
	int32 Picked = -1, Car = 1;
	/** Today's buggy as it was when the panel switched to another car, and the untouched defaults. */
	UPROPERTY() TObjectPtr<UBuggyTuning> Mine;
	UPROPERTY() TObjectPtr<UBuggyTuning> Plain;
	bool bOpen = false;
	TSharedPtr<class SWidget> Panel;
	TSharedPtr<class FTuneKeys> Keys;
};
