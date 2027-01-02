#pragma once

#include "CoreMinimal.h"
#include "FxField.h"

class ARoadTrip;
class FJsonObject;
struct FTripSpecial;
struct FTripTile;
namespace Sign { class FPainter; }

/** One line of data/trip_ranks.csv: what somebody gets for one more step. */
struct FTripStep
{
	FName Who;
	int32 Step = 0;
	/** Number, Gun, Stunt, Souvenir, Start, Rule, Better or Second. What goes with it is in data/README.md. */
	FName Kind, What;
	float Value = 0.f;
	FString Title, Words;
};

/** Every car climbs ten steps and every driver seven by being used. The miles are in the book, and everything they bring is counted from them. */
namespace TripLadders
{
	constexpr int32 CarSteps = 10, DriverSteps = 7;
	/** F1. Forced is INDEX_NONE for what was really driven. */
	inline int32 ForcedCar = INDEX_NONE, ForcedDriver = INDEX_NONE;
	inline float MileRate = 1.f, RulePower = 1.f;
	/** F1: one more car whose first rule is on, as a place in Cars(). 0 is none. */
	inline int32 TryRule = 0;
	inline bool bShow = true;

	const TArray<FTripStep>& All();
	const FTripStep* Find(FName Who, int32 Step);
	const TArray<FName>& Cars();
	const TArray<FName>& Drivers();
	bool IsCar(FName Who);
	int32 Most(FName Who);
	/** Every step there is now has been counted, here or on another computer. The next trip only counts what comes on top. */
	void Settle();
	/** Miles in the book, and how many this step takes in all. */
	float Miles(FName Who);
	float Needs(FName Who, int32 Step);
	int32 Rank(FName Who);
	/** As if somebody had driven that far. For F1 and tests. */
	void SetRank(FName Who, int32 Rank);
	/** What was picked for this car or driver on the page: which first weapon, whose rule is borrowed. */
	int32 Picked(const TCHAR* What, FName Who);
	void Pick(const TCHAR* What, FName Who, int32 Value);
	void Tell(ARoadTrip& Trip, const FString& Line);
	/** A wave, a whirl and so on say how strong they are, and this makes it the setting's. */
	inline float Power(float V) { return V * RulePower; }
}

/** Things on the road that go on by themselves for a moment: waves that roll away, whirls that pull, bangs that come later and puddles. */
struct FTripPush
{
	struct FRoll { FName Of = "Ranks"; FVector2f At, Way; float Pace = 2600.f, Left = 1.f, Wide = 300.f, Grow = 0.f, Flat = 30.f, Share = .3f, Throw = 800.f; FLinearColor Color = FLinearColor::White; bool bWave = false, bSnow = false; TSet<int32> Had; };
	struct FWhirl { FName Of = "Ranks"; FVector2f At; float Left = 2.f, Wide = 1600.f, Pull = 1500.f, Metres = 9.f, Flat = 40.f, Share = .4f; FLinearColor Color = FLinearColor::White; bool bFollow = false; };
	struct FLater { FName Of = "Ranks"; float Wait = 1.f; FVector2f At; float Metres = 9.f, Flat = 40.f, Share = .4f; FLinearColor Color = FLinearColor::White; bool bFollow = false, bFalls = false; EFxLook Look = EFxLook::Water; FName Sound; };
	struct FPool { FVector2f At; float Left = 7.f, Wide = 1000.f, Next = 0.f, Flat = 8.f, Share = .07f, Chill = .5f, Burn = 0.f; FLinearColor Color = FLinearColor::White; };
	TArray<FRoll> Rolls;
	TArray<FWhirl> Whirls;
	TArray<FLater> Laters;
	TArray<FPool> Pools;
	void Reset() { *this = FTripPush(); }
	void Step(ARoadTrip& Trip, float Dt);
	static void Pull(ARoadTrip& Trip, const FVector2f& To, float Wide, float Pace, float Dt);
};

/** What the car did since the last step, for everybody who has a rule about it. */
struct FTripMoves
{
	FVector At = FVector::ZeroVector;
	FVector2f C = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
	/** Speed in m/s, and how much of the top speed that is. */
	float Speed = 0.f, Pace = 0.f;
	int32 Rams = 0, Shaves = 0, Circles = 0, Stars = 0, Kills = 0, Levels = 0;
	bool bAir = false, bLanded = false, bClean = false, bBoost = false;
	/** Of the jump that ends now, and whole flips in it. */
	float Air = 0.f;
	int32 Flips = 0;
	/** Seconds of the drift that ends now. 0 while there is none. */
	float Drift = 0.f;
	/** Share of the car's health that is gone since the last step. */
	float Hurt = 0.f;
	void Read(ARoadTrip& Trip, float Dt);
	void Reset() { *this = FTripMoves(); bFirst = true; }
private:
	bool bFirst = true;
	float AirNow = 0.f, FlipNow = 0.f, DriftNow = 0.f, DriftGap = 0.f, HealthWas = 0.f;
	int32 RamsWas = 0, ShavesWas = 0, CirclesWas = 0, StarsWas = 0, KillsWas = 0, LevelWas = 0;
};

/** The rules that only one car has: the small one from step 5, and the big one from step 10. In TripCarRules.cpp. */
struct FTripCarRules
{
	struct FRule
	{
		FName Car; bool bBig = false, bLent = false;
		/** What each of them counts is up to the rule. */
		float A = 0.f, B = 0.f, C = 0.f, Hold = 0.f;
		int32 N = 0, M = 0;
		float Since[4] = { 99.f, 99.f, 99.f, 99.f };
		TMap<int32, float> Had;
		struct FSpot { FVector2f At; float Age = 0.f; };
		TArray<FSpot> Spots;
		FName Label;
	};
	TArray<FRule> On;
	/** Puts on what is missing and takes off what went away. What stays keeps its counts. */
	void Set(const TArray<FRule>& Wanted);
	void Step(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt);
	/** True once when the numbers have changed. */
	bool TakeNews() { const bool b = bNews; bNews = false; return b; }
	void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const;
	/** What the sign on the screen says: a few words, lights, and how many of them. */
	struct FSay { FString Words; int32 Level = 0, Most = 0; FLinearColor Color = FLinearColor::White; };
	TArray<FSay> Say() const;
	void Keep(FJsonObject& Out) const;
	void Resume(const FJsonObject& From);
	/** For tests: how often each one has done something. */
	TMap<FName, int32> Went;
private:
	void One(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt, FRule& R);
	bool bNews = false;
};

/** What a driver's special gets from step 5, and the other one from step 7. In TripDriverRanks.cpp. */
namespace TripDriverRanks
{
	/** Names of the specials of this driver: the first and the second one. */
	FString SecondTitle(FName Driver);
	/** True while this trip's driver has picked the second one. */
	bool HasSecond(FName Driver);
	void Start(ARoadTrip& Trip, int32 Rank);
	void Step(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt);
	/** Called by the special itself when it goes off. Second does its own thing instead and says true, and Better comes on top of the first one. */
	bool Second(ARoadTrip& Trip, FTripSpecial& Special);
	void Better(ARoadTrip& Trip, FTripSpecial& Special);
	void Leave();
	/** For tests. */
	int32 Seconds();
}

/** For tests: what the car is said to do, instead of what it does. */
inline const FTripMoves* PretendTripMoves = nullptr;
/** The one and only, for the special and the tests. */
FTripPush& TheTripPush();
FTripCarRules& TheTripCarRules();
