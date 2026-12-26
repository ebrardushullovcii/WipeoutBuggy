#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "Subsystems/WorldSubsystem.h"
#include "PipeDreamShows.generated.h"

class ARaceDirector;
class ARaceTrack;
class UBoxComponent;
struct FRacer;

/**
 * The three surprises in the mountain half of Pipe Dream: the bathtub that finally gets its water, five firs on tiptoe, and the dam's guard with his paper barrier.
 * Each one starts once per race, for whoever comes first. Nobody loses speed to any of them.
 * What happens when is in the README files under art/race-canyon/pieces. The distances and seconds are in data/race_rules.csv.
 */
UCLASS()
class APipeDreamShows : public AActor
{
	GENERATED_BODY()

public:
	APipeDreamShows();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	static APipeDreamShows* Get(const UWorld* World);
	/** The models are imported. Without them the race is as it was. */
	bool HasTub() const { return bTub; }
	bool HasFirs() const { return bFirs; }
	bool HasToll() const { return bToll; }

	// ---- for the F1 menu
	static inline bool bTubOn = true, bFirsOn = true, bTollOn = true, bBoothSolid = true;
	/** Off: they start for the first car, as planned. On: they wait for the player. */
	static inline bool bWaitForPlayer = false;
	static inline float TubSize = 1.f, FirSize = 1.f, Loud = 1.f;
	static inline int32 FirCount = 5;
	/** A number from data/race_rules.csv, or what the menu made of it. */
	static float Num(FName Name);
	static void SetNum(FName Name, float To);
	/** Again and right now, wherever the cars are. */
	void TubNow() { TubAt = Clock; }
	void FirsNow();
	void WakeNow() { WokeAt = Clock; }
	void TearNow() { TornAt = Clock; }
	void NewPaper() { TornAt = Never; }

private:
	static constexpr float Never = -1000.f;
	void Reset();
	/** Whether this one may set something off: still racing, on its wheels or in the air, and the right one. */
	bool Counts(const FRacer& X) const;
	void Watch();
	void ShowTub();
	void ShowFirs();
	void ShowToll();
	/** The moment something happens, once. Seconds since it began, now and one frame ago. */
	bool Passes(float Began, float Second) const { return Began > Never && Clock - Began >= Second && Was - Began < Second; }
	void Say(const ANSICHAR* Sound, const FVector& At, float Volume = 1.f, float Pitch = 1.f) const;
	float Ground(const FVector2D& At) const;

	UPROPERTY() TObjectPtr<ARaceTrack> Track;
	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	UPROPERTY() TObjectPtr<UBoxComponent> Booth;
	/** The simple shapes of rocks. The firs stand on the ground, not on top of these. */
	TArray<TWeakObjectPtr<AActor>> Rocks;
	FPropArt Art;
	bool bTub = false, bFirs = false, bToll = false;
	/** The race's clock, and where it was one frame ago. */
	float Clock = 0.f, Was = 0.f;
	/** For everything that goes round and round. Never stops while the world runs. */
	float Loop = 0.f;
	/** On the race's clock, or Never. */
	float TubAt = Never, SneakAt = Never, FreezeAt = Never, PanicAt = Never, WokeAt = Never, TornAt = Never;
	FPropMemo TubMemo, RiderMemo, BoothMemo, PaperMemo, FirMemos[5];
	/** The height of the ground under each fir, and where that was measured. */
	FVector Feet[5];
	static inline TMap<FName, float> Changed;
};

/** Puts them into Pipe Dream's level, so the level itself doesn't have to know about them. */
UCLASS()
class UPipeDreamStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
