#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

class ARoadTrip;
class UStaticMeshComponent;

/** What a land does to everybody in it: the big moments of the eight maps, for a trip without waves. One line of data/trip_shows.csv. Lengths in metres. */
struct FTripShow
{
	/** Roll is a wall of water or snow that a jump clears. Solid is a thing that rolls through. Fall comes down in many places, and Burst throws up whoever stands on it. */
	enum class EKind : uint8 { Roll, Solid, Fall, Burst };
	FName Name, Land, Sound;
	FString Title, Line;
	EKind Kind = EKind::Roll;
	/** Half as wide as it is, how far it goes or around the car reaches, how fast, and how many. Tall is what a car has to fly over. */
	float Half = 10.f, Long = 150.f, Speed = 15.f, Warning = 2.5f, Tall = 0.f;
	int32 Count = 1;
	/** Percent of a surfer's health, what the car loses, and how fast people fly away and up. */
	float Hurts = 50.f, HurtsCar = 10.f, Throw = 12.f, Up = 7.f;
};

/**
 * Every land plays its own map's tricks now and then: a tidal wave, popcorn from space, a flash flood, geysers, ducks from the sluice, the ice cube, the combine, Flight 9, an avalanche
 * and the snowman's head. The ground warns first, like before every special move. They hit the crowd much harder than the car, so leading people into one pays.
 */
class FTripShows
{
public:
	/** Once, when a trip begins. */
	void Start(ARoadTrip& Trip);
	/** A new land: whatever still rolled is gone, and the first one comes after a moment. */
	void NewLand();
	void Step(ARoadTrip& Trip, float Dt);
	void Draw(ARoadTrip& Trip, float Dt);
	/** Sends one now, wherever the trip is. */
	bool Begin(ARoadTrip& Trip, FName Which);
	const TArray<FTripShow>& All() const { return Lines; }
	bool IsOn() const { return Live.Num() > 0; }
	/** Where the one that rolls is now, for films. Zero while none does. */
	FVector2f Front() const { return Live.Num() && Live[0].Spots.IsEmpty() && Live[0].Gone > 0.f ? Live[0].At + Live[0].Way * Live[0].Gone : FVector2f::ZeroVector; }
	/** The last one that came, for tests and F1. */
	FName Last;
	/** How many people all of them have hit so far. */
	int32 Hits = 0;

private:
	struct FSpot { FVector2f At; double Lands = 0; float Size = 1.f; bool bDone = false; };
	struct FLive
	{
		int32 Line = 0;
		FVector2f At = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
		double Lands = 0;
		float Gone = 0.f;
		/** Below 1 it goes down into the ground or gets smaller, because it stands between the camera and the car. */
		float Room = 1.f;
		bool bCar = false, bHere = false;
		TSet<int32> Who;
		TArray<FSpot> Spots;
		TArray<UStaticMeshComponent*> Models;
		FPropMemo Memo[24];
	};
	/** Somebody in a bale of hay, or the snow over somebody. Only to look at. */
	struct FBit { FName Piece; FVector2f At; float Yaw = 0.f, Size = 1.f, Left = 0.f; };
	TArray<FTripShow> Lines;
	TArray<FLive> Live;
	TArray<FBit> Bits;
	float Next = 25.f;
	int32 Turn = 0;
	double Puffs = 0.;
	FPropArt Sea;
	/** Each land's own models, from the first time the trip is there. */
	TMap<FName, TUniquePtr<FPropArt>> Pieces;
	void Ready(ARoadTrip& Trip, FName Land);
	FRandomStream Dice;

	void Roll(ARoadTrip& Trip, FLive& L, const FTripShow& S, float Dt);
	void Spots(ARoadTrip& Trip, FLive& L, const FTripShow& S);
	void Strike(ARoadTrip& Trip, struct FSurfer& Who, const FTripShow& S, const FVector2f& Out);
	void Remove(FLive& L);
	/** What falls from the sky in a boss's own move: the claw of the one in the park. */
	struct FDrop { double Born = 0, Lands = 0; FVector2f At = FVector2f::ZeroVector; float Turn = 0.f; UStaticMeshComponent* Open = nullptr; UStaticMeshComponent* Shut = nullptr; bool bFell = false, bDone = false, bRose = false, bLight = false; };
	TArray<FDrop> Drops;
	void DrawDrops(ARoadTrip& Trip);
	// Of the lands that no map has, in TripShowsNew.cpp.
	void NewBegin(ARoadTrip& Trip, const FTripShow& S, FLive& L);
	void NewBurst(ARoadTrip& Trip, const FTripShow& S, const FVector& Ground, int32 Which);
	void NewDraw(ARoadTrip& Trip, const FTripShow& S, FLive& L, float Up, bool bPuff);
	UStaticMeshComponent* Model(ARoadTrip& Trip, const TCHAR* Path);
	void Put(FName Piece, const FTransform& At, FName Clip = NAME_None, float Time = 0.f, FPropMemo* Memo = nullptr, float Flash = 0.f);
};
