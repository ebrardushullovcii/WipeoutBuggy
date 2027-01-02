#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "RaceData.h"
#include "RaceHunt.h"
#include "RaceTrack.h"

class ABuggyPawn;
class ARaceDirector;
class ARaceRival;

/** What a driver is up to. The character comes from race_rivals.csv, the moods from chance. */
struct FRaceBrain
{
	FRandomStream Dice;
	/** Where across the road it is steering for, in metres. */
	float Lane = 0.f;
	float Clock = 0.f;
	/** Decided once before each shortcut, jump, bend and bridge. */
	int32 CutAsked = -1, LipAsked = -1, BridgeAsked = -1, RowAsked = -1;
	bool bTakeCut = false, bWantCut = false, bWantBridge = false, bWantBox = true;
	/** Flips to do off the next takeoff: 1 forward, -1 backward, 0 none. */
	float Flip = 0.f;
	float DriftSide = 0.f, DriftRoll = 0.f, DriftRest = 0.f;
	int32 Target = -1;
	float Anger = 0.f, FightRest = 3.f;
	/** What it is doing to the player right now, decided by FRaceHunt. */
	FRaceAttack Hunt;
	enum class ESlip : uint8 { None, Wide, Lift, Wobble } Slip = ESlip::None;
	float SlipTime = 0.f, SlipSide = 1.f;
	float ItemWait = 1.f;
	bool bBoosting = false;
	/** Backing out of trouble: stalled time, reverse left, chosen steering side, cooldown, stalled while reversing, and attempts at one spot. */
	float BlockTime = 0.f, BackTime = 0.f, BackSteer = 0.f, BackRest = 0.f, BackStall = 0.f;
	int32 BackTries = 0;
	FVector BlockFrom = FVector::ZeroVector;
	/** Above zero it reacts late and steers a little off, like a person. */
	float Human = 0.f;
	FBuggyInput Late;
	bool bUseItem = false;
};

enum class ERaceRecovery { Fall, Jump, Asked, Wipeout };

/** Everyone in the race, the player included. */
struct FRacer
{
	int32 Id = 0;
	bool bPlayer = false;
	ABuggyPawn* Car = nullptr;
	ARaceRival* Rival = nullptr;
	/** In an online race: whose car this is, and whether another game decides about it. Whoever left has a brain that drives on. See RaceNet.h. */
	int32 Slot = -1;
	bool bAway = false, bLeft = false;
	/** Put somewhere else so many times, so the others know it was no slide. */
	uint8 Puts = 0;
	bool IsHuman() const { return bPlayer || (Slot >= 0 && !bLeft); }
	FRaceType Type;
	FRaceRivalRow Row;
	FRaceBrain Brain;

	FTrackSpot Spot;
	FVector Pos = FVector::ZeroVector, Vel = FVector::ZeroVector;
	int32 Place = 1;
	ERaceItem Item = ERaceItem::None;
	float ItemAge = 0.f;

	float Health = 100.f, MostHealth = 100.f;
	float Mercy = 0.f, Down = 0.f, Fall = 0.f, Ghost = 0.f, Stuck = 0.f, Away = 0.f;
	/** Where to come back after a fall. */
	float BackS = 0.f, BackU = 0.f, BackSpeed = 0.f;
	int32 BackCut = -1;
	/** Choose the return before the car tumbles, while its position and speed still mean something. */
	void PlanRecovery(const ARaceTrack& Road, float TopSpeed, ERaceRecovery Cause);
	/** The shortcut it just left over the side, where, and until when that still counts as falling off. */
	int32 OffCut = -1;
	float OffCutS = 0.f, OffUntil = 0.f;
	int32 HitBy = -1;
	float HitAge = 100.f;
	bool bFinished = false;
	/** Sent off the road by the rules, see RaceClubDirector.cpp. */
	bool bGone = false;
	float Time = 0.f;
	/** Furthest point reached and when, to notice someone going nowhere. */
	float Mark = 0.f, MarkAge = 0.f;
	/** The way it made by itself since it last got anywhere, in metres, and how long ago that was. */
	FVector Roam = FVector::ZeroVector;
	float RoamAge = 0.f;
	/** Its vehicle's own top speeds next to this player's car, and what it may do right now, all in m/s. Keeps is how much of a top speed is left on average on this road. */
	float CarTop = 21.f, CarBoost = 26.f, Want = 0.f, Top = 21.f, BoostTop = 26.f, Keeps = 0.93f;
	/** How much of a chase it is on, from 0 to 1: behind the player it pulls harder, takes bends faster and makes fewer mistakes. FRaceHunt says so. */
	float Eager = 0.f;
	/** How many rivals are between it and the player, for those behind. The first few chase the hardest. */
	int32 InLine = 0;
	/** Seconds left in which it doesn't chase, because the player hit it. */
	float Shaken = 0.f;
	int32 WasCut = -1;

	// For the reports
	int32 Overtakes = 0, Falls = 0, StuckCount = 0, Wipeouts = 0, Hits = 0, HitsTaken = 0, Rammed = 0, Cuts = 0;
	TArray<FString> Troubles;

	AActor* Actor() const;
	const FBuggyState& State() const;
	void PutAt(const FVector& Where, const FVector& Heading, float Speed);
	void Knock(const FVector& Push, float SpinSeconds, float Side);
	void AddBoost(float Amount);
	/** The player may sit in a motorcycle or a monster truck, so this asks the vehicle itself. */
	float Mass() const;
};

/** Turns what a racer sees into gas, steering, boost, drift and tricks. The same controls the player has. */
FBuggyInput RaceThink(ARaceDirector& Race, FRacer& Me, float Dt);
