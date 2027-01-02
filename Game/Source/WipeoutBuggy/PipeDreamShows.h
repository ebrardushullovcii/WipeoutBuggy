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
 * Each one waits for the player and starts once per race, so nobody at the back finds it over. Nobody loses speed to any of them.
 * Rivals drive past the tub and the firs, which stay beside the road. The paper stands across it, so it tears for everybody, and the guard puts up a new one while the player can't see it.
 * The longer road also has a duck crossing over the second drop, timed for the driver.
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
	bool HasCrossing() const { return bCrossing; }

	// ---- for the F1 menu
	static inline bool bTubOn = true, bFirsOn = true, bTollOn = true, bBoothSolid = true;
	static inline bool bCrossingOn = true;
	/** They wait for the player. Off: they start for the first car, as until 31 December. */
	static inline bool bWaitForPlayer = true;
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
	void NewPaper() { TornAt = Never; bPlayerTore = false; }
	void CrossNow() { CrossAt = Clock; }

private:
	static constexpr float Never = -1000.f;
	void Reset();
	/** Whether this one may set something off: still racing, on its wheels or in the air, and the right one. */
	bool Counts(const FRacer& X) const;
	void Watch();
	/** The paper across the road: whoever drives through it tears it. */
	void WatchPaper();
	/** Whether the player could see the paper change right now. */
	bool PaperInSight(const FRacer& Me, float Ahead) const;
	void ShowTub();
	void ShowFirs();
	void ShowToll();
	void PrepareCrossing();
	void ShowCrossing();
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
	FPropArt Crossing;
	bool bCrossing = false;
	float CrossAt = Never;
	FVector JetMouth = FVector::ZeroVector, JetEnd = FVector::ZeroVector;
	FPropMemo Stream[8], Ducks[5], Spray;
	bool bTub = false, bFirs = false, bToll = false;
	/** The race's clock, and where it was one frame ago. */
	float Clock = 0.f, Was = 0.f;
	int32 RunWas = -1;
	/** For everything that goes round and round. Never stops while the world runs. */
	float Loop = 0.f, LoopWas = 0.f;
	/** On the race's clock, or Never. */
	float TubAt = Never, SneakAt = Never, FreezeAt = Never, PanicAt = Never, WokeAt = Never, TornAt = Never;
	/** Whether the player has been through the paper, and how far each racer was from it a frame ago, in metres along the road. */
	bool bPlayerTore = false;
	TArray<float> ToPaperWas;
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
