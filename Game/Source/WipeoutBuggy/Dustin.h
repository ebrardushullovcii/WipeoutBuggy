#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

class ARoundGame;
class FJsonObject;

/**
 * Dustin, the beach vacuum cleaner. Every few waves he drops down somewhere beside a road. Touch him and he hops on the car, sticks his hose in the air and
 * sucks in all XP of the whole map: every star that lies around, and a share of what already faded since his last visit. Then he burps and flies off like a balloon.
 * His numbers are in data/surprises.csv, his art in art/finds/dustin/README.md. Without the model he is a big star, and everything else works the same.
 */
class FDustin
{
public:
	enum class EState : uint8 { Away, Falls, Sits, Hops, Sucks, Burps, Flies, Shows };

	void Reset(FRandomStream& Luck);
	/** On the round's clock, so a pause stops him. */
	void Advance(ARoundGame& Game, float Dt);
	/** Every frame, also while paused. */
	void Draw(ARoundGame& Game, FPropArt& Art);
	/** A star that lay there too long is gone. He remembers where. */
	void Faded(const FVector& At, float Xp);

	/** He is there and can be fetched. */
	bool IsWaiting() const { return State == EState::Falls || State == EState::Sits; }
	bool IsSucking() const { return State == EState::Hops || State == EState::Sucks; }
	const FVector& Where() const { return Pos; }
	float SecondsLeft() const { return Left; }
	/** All stars on their way to him, for the minimap. */
	void EachStar(TFunctionRef<void(const FVector&)> Do) const;

	void Save(FJsonObject& Into) const;
	void Load(ARoundGame& Game, const FJsonObject& From);

	// ---- for the F1 menu
	static inline bool bOn = true, bArrow = true;
	/** F1: on the car he stays below the line of sight to the road. */
	static inline bool bLow = true;
	/** A flat, dry and reachable place beside an open road, away from chests, towers, shrines and the car, and from whatever else is in Not (with its distance in cm). */
	static bool Place(ARoundGame& Game, FRandomStream& Dice, TConstArrayView<TPair<FVector2f, float>> Not, FVector& At);
	/** 25 m in front of the car, right now. */
	void PutAhead(ARoundGame& Game);
	/** Where he would come by himself, right now. */
	void PutSomewhere(ARoundGame& Game);
	void FetchNow(ARoundGame& Game);
	void TakeAway() { if (!IsSucking()) Set(EState::Away); }
	/** So many stars all over the roads, for trying him out. */
	static void Scatter(ARoundGame& Game, int32 Count);
	/** Plays one clip over and over in front of the car. */
	void ShowClip(ARoundGame& Game, int32 Which);
	static TArray<FString> ClipNames();
	FString Told(const ARoundGame& Game) const;
	/** What he would bring right now. */
	FString ToldXp(const ARoundGame& Game) const;

private:
	/** Where stars faded, a few metres in one. */
	struct FPlace { FVector At; float Xp = 0.f; int32 Count = 0; };
	/** A star on its way to him. */
	struct FFlow { FVector From, At; float Xp = 0.f, Wait = 0.f, Seconds = 1.f, Turn = 0.f; };

	void KeepVisit(struct FMapKeep& K);
	void Set(EState Next) { State = Next; Age = 0.f; FlyPuffAt = -1.f; }
	/** Once per wave: does he come, and when? */
	void Plan(const ARoundGame& Game);
	bool FindPlace(ARoundGame& Game, FVector& At);
	void Come(const ARoundGame& Game, const FVector& At);
	bool Touches(const ARoundGame& Game) const;
	void Fetch(ARoundGame& Game);
	void AddFlow(const FVector& From, float Xp, float Arrives);
	void MoveFlow(ARoundGame& Game, float Dt);
	void FlyOff(ARoundGame& Game, bool bFull);
	/** Where he sits on the car. */
	FTransform OnCar(const ARoundGame& Game) const;
	/** The end of his hose. */
	FVector Hose(const ARoundGame& Game) const;
	float Swollen() const;
	/** How big he is on the roof. More: so much bigger than usual for a moment. He gets as fat as he likes, but never so tall that he hides the road ahead. */
	FVector OnRoof(const ARoundGame& Game, float More = 1.f) const;

	EState State = EState::Away;
	float Age = 0.f, Left = 0.f, Yaw = 0.f, FlyPuffAt = -1.f;
	FVector Pos = FVector::ZeroVector, Go = FVector::ZeroVector;
	FQuat Turned = FQuat::Identity;
	/** The wave he was last seen in, the wave the dice fell for, and seconds until he comes. Below zero: not in this wave. */
	int32 LastWave = 0, Rolled = 0;
	float ComesIn = -1.f;

	TArray<FPlace> Gone;
	TArray<FFlow> Flow;
	/** Of the visit that is on: seconds since the touch, the stars at the start and the XP that is in. */
	float FlowAge = 0.f, Got = 0.f, Bump = 0.f, SoundRest = 0.f;
	int32 FlowStart = 1, Visits = 0, Shown = 0;
	float LastGot = 0.f;
	/** How big he was when he took off from the car. */
	FVector FlewAt = FVector::OneVector;
	FRandomStream Dice;
	FPropMemo Memo;
};
