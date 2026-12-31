#pragma once

#include "CoreMinimal.h"
#include "Crowd.h"
#include "PropArt.h"
#include "WildArt.h"

class ARoundGame;
class ASurprises;
class FJsonObject;
class FSmallShapes;

/** Two for each map: coast, Redwater, dam, and then the five new maps. Which map one belongs to is its own Map(), so the order here only decides the F1 menu's. */
enum class ESmall : uint8 { Lunch, Gulls, Mirage, Derby, Inspection, Burps, Mice, Cow, Soup, Goose, Towels, Ducks, Butter, Boards, Floss, Lift, Num };

/** What the crowd has to know for the small surprises. Those lines are in docs/surprises/small.patch. Without them, whatever needs them stays away. */
namespace SmallCrowd
{
	/** The things on their bodies, by bit in FSurfer::Props. The hard hat makes them tougher, see ACrowd::Hurt. */
	constexpr uint8 Sandwich = 32, Bitten = 64, HardHat = 128;
#ifdef WB_SMALL_SURPRISES
	constexpr bool bHooked = true;
	constexpr ESurferClip Sit = ESurferClip::LunchSit, Chew = ESurferClip::LunchChew, ChewFast = ESurferClip::LunchChewFast, GetUp = ESurferClip::LunchGetUp;
	constexpr ESurferClip Dive = ESurferClip::MirageDive, Stuck = ESurferClip::MirageStuck, Out = ESurferClip::MirageOut;
	inline void Carry(FSurfer& S, uint8 Which, bool bOn) { S.Props = uint8(bOn ? S.Props | Which : S.Props & ~Which); }
#else
	constexpr bool bHooked = false;
	constexpr ESurferClip Sit = ESurferClip::Hit, Chew = ESurferClip::Hit, ChewFast = ESurferClip::Hit, GetUp = ESurferClip::Hit;
	constexpr ESurferClip Dive = ESurferClip::Hit, Stuck = ESurferClip::Hit, Out = ESurferClip::Hit;
	inline void Carry(FSurfer&, uint8, bool) {}
#endif
}

/** Pieces of art/wildlife that share one body, like the beaver, his checklist and his whistle. */
class FWildParts
{
public:
	void Set(std::initializer_list<FName> Needed, FName Clip);
	void Play(FName Clip, float BlendSeconds = 0.12f);
	void Advance(float Dt, float Rate = 1.f) { for (FPart& P : Parts) P.Pose.Advance(Dt, Rate); }
	/** Seconds into the clip that plays now. */
	float Time() const { return Parts.IsEmpty() ? 0.f : Parts[0].Pose.Time; }
	void Draw(const ARoundGame& Game, FWildArt& Wild, const FTransform& At, float Fade = 1.f);

private:
	struct FPart { FName Name; FWildPose Pose; };
	TArray<FPart> Parts;
};

/** One small surprise: a joke of 8 to 25 seconds that you win by reacting to it. Runs on the round's clock, so a pause stops it. */
class FSmallSurprise
{
public:
	virtual ~FSmallSurprise() = default;
	virtual FName Map() const = 0;
	virtual const TCHAR* Title() const = 0;
	/** All its models are there. */
	virtual bool HasArt(const FPropArt& Art, const FWildArt& Wild) const = 0;
	/** Loads them ahead of time. */
	virtual void Need(FPropArt& Art, FWildArt& Wild) const = 0;
	/** False when this isn't a good moment. Then it's asked again a little later. Forced comes from the F1 menu, and only says no when it can't work at all. */
	virtual bool Start(ARoundGame& Game, bool bForced) = 0;
	/** False when it's over. */
	virtual bool Step(ARoundGame& Game, float Dt) = 0;
	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt& Wild) = 0;
	/** Puts everything back, whatever it was in the middle of. */
	virtual void Stop(ARoundGame& Game) = 0;
	/** Resume a running surprise after the crowd has returned. Never repeat Start's rewards. */
	virtual bool KeepActive(ARoundGame& Game, struct FMapKeep& K) { return false; }
	/** True while Stop() is called because another round has begun: started again, or loaded. What it still owed belongs to the round that is gone, so nothing is paid. */
	static inline bool bRoundGone = false;
	/** Something the player should find while it runs. False without one. */
	virtual bool Points(FVector& At) const { return false; }
	/** For the ones with a fixed place: where to put the car to watch it, and which way it looks. */
	virtual bool Lookout(FVector2f& At, FVector2f& Look) const { return false; }
	/** What the arrow says that Points() asks for. */
	virtual const TCHAR* PointsText() const { return TEXT("Your stars"); }
	/** False for the ones that never show an animal from art/wildlife, so they also run where that isn't imported. */
	virtual bool UsesWild() const { return true; }
	/** True for the ones that can show themselves in plain shapes while HasArt() says no. */
	virtual bool CanStandIn() const { return false; }
	/** Some of it is plain shapes even with its models imported. */
	virtual bool NeedsShapes() const { return false; }

	/** Plain shapes that stand in for models that aren't imported yet, see SmallShapes.h. Set by the clock before anything else is called. */
	FSmallShapes* Toys = nullptr;
	/** Set by the clock: it is made of plain shapes this time, because its models aren't imported or the F1 menu asks for shapes. */
	bool bPlain = false;
};

TUniquePtr<FSmallSurprise> MakeLunchBreak();
TUniquePtr<FSmallSurprise> MakeGullHeist();
TUniquePtr<FSmallSurprise> MakeMirage();
TUniquePtr<FSmallSurprise> MakeTumbleweedDerby();
TUniquePtr<FSmallSurprise> MakeSafetyInspection();
TUniquePtr<FSmallSurprise> MakePlugholeBurps();
// The five new maps, see docs/small-surprises-new-maps.md
TUniquePtr<FSmallSurprise> MakeCraterMice();
TUniquePtr<FSmallSurprise> MakeReturnToSender();
TUniquePtr<FSmallSurprise> MakeSoupToGo();
TUniquePtr<FSmallSurprise> MakeGooseControl();
TUniquePtr<FSmallSurprise> MakeReserved();
TUniquePtr<FSmallSurprise> MakeAbandonPool();
TUniquePtr<FSmallSurprise> MakeHotButtered();
TUniquePtr<FSmallSurprise> MakeBoardingDenied();
TUniquePtr<FSmallSurprise> MakeMintCondition();
TUniquePtr<FSmallSurprise> MakeLooseChange();

/** What several of them need. */
namespace SmallTools
{
	/** A number from data/surprises.csv. */
	float Num(const TCHAR* Name);
	float Smooth(float V);
	FVector2f Way(float Degrees);
	FVector2f Flat(const FVector& At);
	FVector Raise(const FVector2f& At, double Z);
	/** Somebody on foot who has nothing better to do than fall for a joke: no boss, no flyer, nobody who is after the car or on your team. */
	bool IsNormal(const FSurfer& S);
	/** On his own feet, and not in somebody's hands or in the air. */
	bool IsFree(const FSurfer& S);
	FSurfer* Find(const ARoundGame& Game, int32 Id);
	/** On the ground, or on the water where that is higher. */
	FVector Put(const ARoundGame& Game, const FVector2f& At, float FromZ);
	/** Which way the ground leans there. */
	FQuat Leaning(const ARoundGame& Game, const FVector& At, float Wide = 200.f);
	/** Free ground close to a road that is open, so many cm from its middle, as near to the car as possible. Yaw looks at the road. */
	bool BesideRoad(const ARoundGame& Game, float Side, FVector& At, float& Yaw);
	/** The line where tricks show up. */
	void Shout(ARoundGame& Game, const TCHAR* Text, const FString& Worth);
	/** The round's seeded stream for small surprises (saved with ASurprises). */
	const FRandomStream& Luck(const ARoundGame& Game);
}

/**
 * The clock for all six. One comes in wave 5 and the other one in wave 13, which of the two first is luck. docs/more-surprises.md is the plan.
 * Nobody has to hook this in: ASurprises brings it along.
 */
class FSmallSurprises
{
public:
	FSmallSurprises();
	~FSmallSurprises();
	void Reset(ARoundGame& Game, FRandomStream& Luck);
	/** The wave is over, and with it whatever is running. The round calls it in that very moment, so what a surprise still owes is there before the round is saved. */
	void WaveOver(ARoundGame& Game) { End(Game); }
	void Advance(ARoundGame& Game, float Dt);
	/** Asks for the models of this map's surprises, so nothing is missing when one starts. Once a round, however often it's called. */
	void Prepare(ARoundGame& Game, FPropArt& Art);
	void Draw(ARoundGame& Game, FPropArt& Art);
	/** A round is only written down between two waves, when none of them runs. So this is just what already happened. */
	void Save(FJsonObject& Into) const;
	void Load(const FJsonObject& From);
	bool KeepActive(ARoundGame& Game, struct FMapKeep& K);
	bool Points(FVector& At) const;
	const TCHAR* PointsText() const;

	/** What a hard hat lets through. Read by ACrowd::Hurt, so it's a plain number. */
	static inline float HatShare = 0.8f;

	// ---- for the F1 menu
	static inline bool bOn = true, bArrow = true;
	/** The arrow of the ones on the five new maps. */
	static inline bool bArrowNew = true;
	static inline bool On[(int32)ESmall::Num] = { true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true };
	const TCHAR* Title(ESmall Which) const;
	/** Right now, whatever else is going on. Returns what came of it. */
	FString StartNow(ARoundGame& Game, ESmall Which);
	void StopNow(ARoundGame& Game) { End(Game); }
	bool GoTo(ARoundGame& Game, ESmall Which) const;
	/** Puts the car next to the one that runs. False when none does, or it has no place. */
	bool GoToRunning(ARoundGame& Game) const;
	FString Told(const ARoundGame& Game) const;
	/** Whether this one is made of plain shapes right now, because its models aren't imported yet. */
	bool IsStandIn(ESmall Which) const { return bStandIn[(int32)Which]; }

private:
	FSmallSurprise* Now() const { return Running == ESmall::Num ? nullptr : All[(int32)Running].Get(); }
	void End(ARoundGame& Game);
	/** The one for the first and for the second time on this map. */
	ESmall Turn(const ARoundGame& Game, int32 Time) const;
	bool Fits(const ARoundGame& Game) const;
	void MakeShapes();

	TUniquePtr<FSmallSurprise> All[(int32)ESmall::Num];
	bool bArt[(int32)ESmall::Num] = {}, bStandIn[(int32)ESmall::Num] = {};
	bool bPrepared = false;
	/** Null on a map that needs none. */
	TUniquePtr<FSmallShapes> Shapes;
	ESmall Running = ESmall::Num;
	/** How many of the two are done, the wave of the last one, and the wave the running one began in. */
	int32 Done = 0, LastWave = 0, RunningWave = 0;
	double RunningWaveStarted = -1000.0;
	bool bSwapped = false;
	float AskIn = 0.f;
	FWildArt Wild;
	bool bWild = false, bWildAsked = false;
	TWeakObjectPtr<ASurprises> Host;
};
