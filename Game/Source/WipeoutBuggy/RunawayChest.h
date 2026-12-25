#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

class ARoundGame;
class FJsonObject;
struct FChest;

/**
 * The runaway treasure chest. Until it notices the car it is a chest like any other, in the list of the ALootField: same light, same marks, same clock.
 * Then it leaves that list, grows two hairy legs and runs. Touch it and it trips, spills everything and gives two picks. Too slow, and it digs itself in.
 * Its numbers are in data/surprises.csv, its art in art/finds/runaway-chest/README.md.
 */
class FRunawayChest
{
public:
	enum class EState : uint8 { Away, Sits, Notices, Runs, Skids, Lies, Digs, Shows };

	void Reset(ARoundGame& Game, FRandomStream& Luck);
	/** Before the chests look whether the car touches one: picks the chest that isn't one, and takes it out of the list when it wakes up. */
	void Watch(ARoundGame& Game, TArray<FChest>& Boxes);
	/** On the round's clock, so a pause stops it. */
	void Advance(ARoundGame& Game, float Dt);
	/** Every frame, also while the cards are up: it trips and lies there on real time. */
	void Draw(ARoundGame& Game, FPropArt& Art);
	/** The player took a card. Opens the next pick, if it still owes one. */
	void PickDone(ARoundGame& Game);

	/** It lies there behind the cards. */
	bool IsSpilled() const { return State == EState::Lies; }
	/** The first of its picks is up, not the last one. */
	bool IsFirstPick() const;
	/** Running, so an arrow could point at it. */
	bool IsRunning() const { return State == EState::Notices || State == EState::Runs || State == EState::Skids; }
	const FVector& Where() const { return Pos; }

	/** For a saved round. Whatever it is in the middle of goes on as the closest thing that can be written down. */
	void Save(FJsonObject& Into) const;
	void Load(ARoundGame& Game, const FJsonObject& From);

	// ---- for the F1 menu
	/** Off: every chest is a chest. */
	static inline bool bOn = true;
	/** The usual chest arrow while it runs. */
	static inline bool bArrow = false;
	/** One of these in front of the car, 30 m away. It looks like a normal chest. */
	void PutAhead(ARoundGame& Game);
	void WakeNow(ARoundGame& Game);
	void CatchNow(ARoundGame& Game);
	void DigNow(ARoundGame& Game);
	void TakeAway(ARoundGame& Game);
	/** Plays one clip over and over in front of the car. */
	void ShowClip(ARoundGame& Game, int32 Which);
	static TArray<FString> ClipNames();
	FString Told(const ARoundGame& Game) const;

private:
	/** Is this a wave for it? Never with a boss, and never while the water comes. */
	bool FitsWave(const ARoundGame& Game) const;
	bool FitsPlace(ARoundGame& Game, const FVector& At) const;
	void Mark(const FVector& At, bool bForced);
	void Wake(ARoundGame& Game, const FVector& At, float Facing);
	void Set(EState Next) { State = Next; Age = 0.f; }
	void Catch(ARoundGame& Game);
	void OpenNext(ARoundGame& Game);
	void DigIn(ARoundGame& Game, bool bPays);
	void Vanish(ARoundGame& Game);
	void Think(ARoundGame& Game);
	void Move(ARoundGame& Game, float Dt);
	/** Whether it can stand there, coming from this height. Then Z is the height of the ground there. */
	bool CanStand(ARoundGame& Game, const FVector2f& At, float& Z, float Step) const;
	/** How far it could run that way, in cm. */
	float FreeWay(ARoundGame& Game, const FVector2f& Way) const;
	bool Touches(const ARoundGame& Game) const;
	FVector Ahead(const ARoundGame& Game, float Metres) const;

	EState State = EState::Away;
	/** Seconds in this state. While it lies there, in real time. */
	float Age = 0.f;
	FVector Pos = FVector::ZeroVector;
	float Yaw = 0.f, WantYaw = 0.f, FromYaw = 0.f, ToYaw = 0.f, Speed = 0.f;
	/** Which way the ground leans where it fell, dug in or shows a clip. */
	FQuat Lean = FQuat::Identity;
	/** Seconds until it has had enough. */
	float Left = 0.f;
	/** Picks that are still to come. */
	int32 Owed = 0;
	/** One per round, also when it got away. The ones from the F1 menu don't count. */
	bool bUsed = false, bExtra = false;
	/** So many waves after the first possible one, and so many chests to let pass. */
	int32 Later = 0, Skip = 0;

	float ThinkIn = 0.f, SkidRest = 0.f, Stuck = 0.f;
	/** Where it is in its steps, in seconds of the clip. */
	float Steps = 0.f;
	int32 Shown = 0;
	double Drawn = 0.;
	bool bArt = false, bHasBounds = false;
	FVector PlayMin = FVector::ZeroVector, PlayMax = FVector::ZeroVector;
	void ReadBounds(const ARoundGame& Game);
	FRandomStream Dice;
	FPropMemo BodyMemo, SpillMemo, SandMemo;
};
