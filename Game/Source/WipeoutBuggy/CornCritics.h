#pragma once

#include "CoreMinimal.h"
#include "CropCircle.h"
#include "MapKeep.h"
#include "PropArt.h"

class ARoundGame;

/** The saucer that hangs over the map's first crop circle, with its light and its cow. Whoever flies one of their own hides it, so there's never a second one. */
class FMapSaucer
{
public:
	/** Hides only what was visible, and Show() brings back exactly that. */
	void Hide(const ARoundGame& Game);
	void Show();

private:
	struct FHidden;
	TSharedPtr<FHidden> State;
};

/** Three art critics from far away. Drive a circle in the corn and they come, hold up a score each, and take along a few surfers as a souvenir. Once per wave. */
class FCornCritics
{
public:
	/** Where the car is this frame, in cm, and whether corn grows there. Off the ground the circle breaks. */
	void Drive(ARoundGame& Game, const FVector2f& At, bool bCorn, bool bDown);
	void Step(ARoundGame& Game, float Dt);
	void NewWave() { Finder.Clear(); }
	static FName CardName(int32 Score);
	void Draw(ARoundGame& Game, FPropArt& Art, bool bReal, TFunctionRef<void(const FVector& Middle, const FVector& Size, const FLinearColor& Color, bool bBall)> Plain);
	/** They go at once, and whoever they had falls down. */
	void Stop(ARoundGame& Game);
	// Crowd IDs start again at one. Never release a new surfer using an old guest's ID.
	void NewRound(ARoundGame& Game) { Guests.Reset(); Stop(Game); Seen = INDEX_NONE; Best = 0; }
	/** From the F1 menu: around the car, with this score. */
	void Call(ARoundGame& Game, int32 Score);
	/** The best score of this round, for the farm's sign. */
	int32 BestToday() const { return bHere && bCalled ? Loop.Score : Best; }
	bool AreHere() const { return bHere; }
	/** For the round's save: in which wave they were called, so a round that is picked up in it can't call and pay them twice, and the best score for the farm's sign. */
	void Keep(FMapKeep& K) { K(TEXT("criticsSeen"), Seen, INDEX_NONE, 100000); K(TEXT("criticsBest"), Best, 0, 10); }

private:
	struct FGuest { int32 Id = 0; float Starts = 0.f, Size = 1.f; FVector From = FVector::ZeroVector; bool bUp = false; };
	void Come(ARoundGame& Game, FCropLoop&& What);
	void Pick(ARoundGame& Game);
	FTransform Place() const;

	FCropCircle Finder;
	FCropLoop Loop;
	TArray<FGuest> Guests;
	FMapSaucer MapSaucer;
	FPropMemo Memo, CardMemo[3];
	/** Where the driver sees them, while the cards are up. */
	FVector InFront(ARoundGame& Game, float Dt);
	FVector Middle = FVector::ZeroVector, From = FVector::ZeroVector, At = FVector::ZeroVector;
	int32 Marks[3] = {}, Seen = INDEX_NONE, Best = 0, Paid = 0;
	float Age = 0.f, Yaw = 0.f, Lean = 0.f, Ahead = 0.f, Floor = 0.f, Lift = 0.f, Side = 1.f;
	/** F1 previews show the cards but never take surfers or give rewards. */
	bool bHere = false, bScored = false, bCalled = false;
};
