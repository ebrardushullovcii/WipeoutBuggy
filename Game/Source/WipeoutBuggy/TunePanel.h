#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "TuneMenu.h"
#include "TunePanel.generated.h"

class ABuggyPawn;
class SWidget;
class UBuggyTuning;

/**
 * F1: the menu for trying things out while playing. Its pages come from TuneMenu.h, and any file can add one.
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
	bool Key(const FKey& K, bool bRepeat = false);
	static FString File();
	/** 0 a new car, 1 today's with the player's own changes, 2 one with every upgrade. The numbers come from data/cars.csv. */
	void PickCar(int32 Which);
	int32 PickedCar() const { return Car; }
	/** "Speed of time" from the F1 menu. It multiplies the game speed from the settings. */
	static inline float TimeScale = 1.f;
	/** Which car the numbers are for, by its name in data/cars.csv. The car calls this itself when it is switched. */
	void ShowVehicle(FName Which);
	FName Vehicle() const { return Showing; }
	/** One of three sets of driving and camera numbers. */
	void PickSetup(int32 Which);
	int32 PickedSetup() const { return Setup; }
	/** Switches through all cars and setups and back, and says whether every number is the same as before. For tests. */
	bool CheckCars();

	// ---- for pages
	UWorld* World() const;
	ABuggyPawn* Buggy() const;
	/** Runs every frame in real seconds, also while the menu is closed. */
	void EveryFrame(TFunction<void(float)> Do) { Frames.Add(MoveTemp(Do)); }
	/** A short message at the top of the screen. */
	void Say(const FString& What, float Seconds = 1.6f);
	void Save();
	double Field(FName Name) const;
	void SetField(FName Name, double Value, bool bAnyCar);
	/** The number as the game came, and a counter that goes up with every change. */
	double PlainField(FName Name) const;
	/** Adds what the player changed about the driving to a car the garage has put together: each change counts as a share, so 10% faster stays 10% faster on any level. */
	void AddChanges(UBuggyTuning& Into) const;
	int32 Version = 0;

private:
	bool Changed(const FTuneLine& L) const;
	bool Locked(const FTuneLine& L) const { return L.bSetup && !L.bAnyCar && Car != 1; }
	TArray<int32> ShownPages() const;
	void Turn(int32 Way);
	void Reset(FTuneLine& L);
	void Load();
	void Open(bool bOn);
	void Draw();
	bool Tick(float Dt);
	/** Remembers what the player changed on this car, and fills in all numbers for the picked car, stage and setup. */
	void KeepSetup();
	void UseNumbers();

	TArray<FTunePage> Pages;
	int32 Page = 0, Picked = 0, Car = 1, Setup = 0;
	FName Showing = "Buggy"; // the car whose numbers are in use
	/** Per car and setup: what differs from that car's own numbers, by key. */
	struct FSetups { TMap<FName, double> Of[3]; };
	TMap<FName, FSetups> Cars;
	/** Today's numbers of the car that is showing, before the player's changes. */
	TMap<FName, double> Untouched;
	TMap<FName, double>& Mine() { return Cars.FindOrAdd(Showing).Of[Setup]; }
	bool bOpen = false;
	TSharedPtr<SWidget> Panel, Note;
	TSharedPtr<class FTuneKeys> Keys;
	TArray<TFunction<void(float)>> Frames;
	FTSTicker::FDelegateHandle Ticker;
	double Last = 0, NoteUntil = 0;
	FString NoteText;
};
