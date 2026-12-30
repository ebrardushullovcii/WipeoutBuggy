#pragma once

#include "CoreMinimal.h"
#include "WaterShow.h"
#include "StormTide.generated.h"

class AExponentialHeightFog;
class UMaterialInstanceDynamic;

/** What the F1 menu switches. */
struct FStormWishes
{
	/** All of it: the moon, Barry and the waves. The sea still rises. */
	bool bOn = true;
	// ---- what changes how the wave is played
	bool bWaves = true, bSweep = true, bRide = true, bPopcorn = true;
	/** Seconds from one wave to the next, metres a second, surfers on each, and how many waves are in the water at most. */
	float Every = 3.5f, Speed = 12.f, Riders = 16.f, Most = 4.f;
	/** From this speed on, in m/s, the car sweeps a surfer off a wave. */
	float SweepFrom = 9.f;
	/** So many swept surfers are one point, pieces of popcorn for a point, and XP for a piece. */
	float ForPoint = 5.f, PerPoint = 3.f, Worth = 3.f;
	// ---- what it looks like
	float Near = 520.f, Size = 7.f, Dark = .75f;
	bool bShowSolid = false;
	/** 0 is what the round says. */
	int32 Stage = 0;
};

/**
 * The storm tide on the coast. The Big Cheese, the moon who judges the surfing, comes to see it from close up, and the sea comes with him. Surfers ride in on waves,
 * the car sweeps them off, and in the end he holds up its score and laughs until his popcorn flies. The story is docs/storm-tide.md.
 */
UCLASS()
class AStormTide : public AWaterShow
{
	GENERATED_BODY()

public:
	AStormTide() { ArtFile = TEXT("storm.json"); PathFile = "storm_lanes"; }
	static AStormTide* Here(const UWorld* World) { return Cast<AStormTide>(Get(World)); }
	static inline FStormWishes Wish;
	static int32 PointsFor(int32 SweptCount);
	/** A breaking wave has to be put back after the crowd, so every seat can find its rider. */
	void KeepRiders(struct FMapKeep& K);

	// ---- for the F1 menu
	void TryWave();
	void TryClip();
	void TryScore(int32 Points);
	FString Told() const;

protected:
	virtual void Prepare() override;
	virtual void NewRound() override;
	virtual void Turned(bool bNowUp) override;
	virtual void Show(float Dt) override;
	virtual void Keep(FJsonObject& Into) const override;
	virtual void Return(const FJsonObject& From) override;

private:
	static constexpr int32 Seats = 16;
	/** Where a wave starts and which way it goes, in cm. Its length is always the same. */
	struct FLane { int32 Road = 0; FVector2f Start = FVector2f::ZeroVector, Way = FVector2f(1, 0); float Long = 11000.f, Yaw = 0.f; };
	struct FWave
	{
		int32 Lane = 0, Solid = INDEX_NONE;
		/** Cm on its way, and seconds since it began to break. Below 0 it hasn't. */
		float Gone = 0.f, Broke = -1.f, Age = 0.f;
		bool bLetGo = false, bPreview = false;
		/** The car met it from the front, so it drives through instead of up a wall, until it's out again. */
		bool bThrough = false;
		/** By seat, 0 for nobody. */
		int32 Who[Seats] = {};
		FPropMemo Memo;
	};
	struct FPop { FVector From, To; double Ground = 0.; float Age = 0.f, Fly = 2.f, Turn = 0.f; int32 Which = 0; bool bLanded = false; FPropMemo Memo; };

	int32 Points() const { return PointsFor(Swept); }
	void Moon(float Dt);
	void Play(FName Clip, float Late = 0.f) { MoonClip = Clip; MoonTime = Late; }
	void Sky(float Share);
	void Barry(float Dt);
	void Waves(float Dt);
	void Collect(float Dt);
	void Launch(int32 Lane);
	void Ride(FWave& W);
	void LetGo(FWave& W);
	void Sweep(FWave& W, const FTransform& At);
	void DropEverybody();
	/** Back to where they were, as if nothing had happened. */
	void Free(int32 Id);
	void Popcorn(float Dt);
	void Throw(int32 Count);
	FTransform At(const FWave& W) const;
	FVector MoonAt() const;

	FRandomStream WaveDice;
	TArray<FLane> Lanes;
	TArray<FWave> Live;
	TArray<FPop> Pops;
	/** They have come ashore on the road of the next wave and wait for it. Nobody sees them. */
	TArray<int32> Waiting;
	/** When it next looks for some more. */
	double CheckAt = 0.;
	int32 NextLane = 0, WaitsFor = 0;
	float Since = 0.f, Waited = 0.f;
	/** The car is carried right now. */
	bool bCarries = false;

	/** Swept off in this storm tide, and what his card says. Below 0 there is none. */
	int32 Swept = 0, PreviewSwept = 0, Card = -1;
	/** Waves and the surfers on them, for the log. */
	int32 Came = 0, Rode = 0;
	FName MoonClip = "Cheese_Peek";
	float MoonTime = 0.f, Close = 0.f, CloseFrom = 0.f, OohRest = 0.f, MunchIn = 5.f;
	int32 ToThrow = 0, Thrown = 0;
	FPropMemo MoonMemo, CardMemo;

	FVector BarrySpot = FVector::ZeroVector;
	int32 Stage = 0;
	float BarryTime = 0.f, PopAt = -1.f;

	TArray<TWeakObjectPtr<UStaticMeshComponent>> Clouds;
	bool bCloudsAway = false;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> SkyLook;
	UPROPERTY() TObjectPtr<AExponentialHeightFog> Haze;
	FLinearColor SkyWas[3], HazeWas = FLinearColor::Black;
	float SkyShown = 0.f;
};
