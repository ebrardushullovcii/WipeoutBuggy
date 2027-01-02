#pragma once

#include "CoreMinimal.h"
#include "BossForces.h"
#include "InstancePool.h"
#include "PropArt.h"

class ABuggyPawn;
class ACrowd;
class ARoundGame;
class ATowerActor;
class FEnemyDress;
class FJsonObject;
class UStaticMeshComponent;
struct FDamageFrom;
struct FSurfer;

enum class EFreshBoss : uint8 { None, Lobster, Hen, Baggage, Clock, Mouse };

/**
 * The five bosses of the new maps: Lord Thermidor, Big Brenda, Excess Baggage, Cuckoo Klaus and Planet Gouda. docs/new-bosses.md says what each one is about,
 * and docs/new-bosses/game-code.md how this gets into the game.
 * They live in the crowd like everyone else. The crowd owns one of these and asks it in a few places. Every number is a row of data/boss_moves.csv and a line in the F1 menu.
 * Without their models a giant surfer and simple shapes stand in, so every move can be tried before the art is there.
 */
class FFreshBosses
{
public:
	~FFreshBosses();
	void Setup(ACrowd& InCrowd, ARoundGame& InRound);
	void Detach();
	/** Everyone is gone, and the numbers may have changed. */
	void Clear();
	bool HasMinds() const { return !Minds.IsEmpty(); }

	/** Road Trip moves them itself. Then their armor and what they do on a map don't count, and one hit takes a boss 8% of his health at most. */
	bool bOnlyLooks = false;

	// ---- asked by the crowd
	static EFreshBoss WhoIs(const FSurfer& S);
	static bool Knows(const FSurfer& S) { return WhoIs(S) != EFreshBoss::None; }
	/** Once a step, before anyone moves. May add surfers, so nobody may hold on to one across it. */
	void Advance(float Dt);
	/** Once a step, after everyone has moved. */
	void After(float Dt);
	/** Their own moves. True if the boss is busy with one, false if he walks and hits like everybody. */
	bool Move(FSurfer& S, float Dt);
	/** What is left of some damage. */
	float Takes(FSurfer& S, float Damage, const FDamageFrom& From);
	/** Somebody pushes. True if that is all that happens. */
	bool Pushed(FSurfer& S, float Metres, const FVector2f& Direction, int32 ByTower, bool bForce);
	/** Checks the whole body against the car. */
	void MeetsCar(FSurfer& S);
	/** Frames A and B of the picture of movements, and how far it is from one to the other. */
	void Pose(FSurfer& S, float& A, float& B, float& Blend);
	/** The place for a hat in the frame that is really drawn. False while he shows one of the crowd's own moves, which the crowd knows itself. */
	bool Hat(const FSurfer& S, FTransform& Out) const;
	/** True for the suitcases inside the big one. What they wear at a merged tower comes from Wears below, not from the big one. */
	bool IsInside(const FSurfer& S) const;
	/** Foam and snow globe on the middle suitcase, in the world. */
	bool Wears(const FSurfer& S, FName Thing, FTransform& Out) const;
	/** Eggs, butter, socks, the ring. Between the surfers and the end of the crowd's own drawing. */
	void Draw();
	/** Packed into a suitcase, or its ears still ring: it does nothing. */
	bool Quiets(const ATowerActor& T) const;
	/** Unhatched eggs that will still bring surfers in, so a wave doesn't end before they are cleared. */
	int32 Pending() const { return Eggs.Num(); }
	void ClearEggs() { Eggs.Reset(); }
	/** Clears active telegraphs, clips, socks and queued waiters when the round is over. */
	void Celebrate();
	/** Helpless on the ground (belly, stare, timber, dizzy, snow): The Big Hunk waits instead of cutting that short. */
	bool IsDown(const FSurfer& S) const;
	/** For a saved moment in RoundSave.cpp: keeps a boss's stage, ring, clock and field pieces across a restore. */
	void SaveBoss(const FSurfer& S, FJsonObject& Into) const;
	void LoadBoss(FSurfer& S, const FJsonObject* From);
	void SaveField(FJsonObject& Into) const;
	void LoadField(const FJsonObject& From);

	// ---- numbers
	/** <Boss>_<Stat> from data/boss_moves.csv, unless the F1 menu says otherwise. */
	static float Num(EFreshBoss Who, const TCHAR* Stat, float Or);
	static float Num(FName Row);
	static float Usual(FName Row);
	static void SetNum(FName Row, float Value);
	static FName NameOf(EFreshBoss Who);

	// ---- for the F1 menu
	static FFreshBosses* Get() { return Current; }
	static inline bool bWarnings = true, bCarFeels = true;
	/** The one who is here does this next. Returns false if he isn't here. */
	bool Ask(EFreshBoss Who, FName Move);
	/** Down to this share of health. */
	bool WearDown(EFreshBoss Who, float Share);
	FString Say(EFreshBoss Who) const;

private:
	friend class ATideCrew;
	/** What one of them is up to. */
	struct FMind
	{
		EFreshBoss Who = EFreshBoss::None;
		int32 Id = INDEX_NONE;
		/** The move he is in, how long, how long it was in the step before, and how much of it is done. None walks. */
		FName Does;
		float Time = 0.f, Was = 0.f;
		int32 Count = 0;
		/** Seconds until he may do it again, by move. */
		TMap<FName, float> Rest;
		/** From the F1 menu. */
		FName Asked;
		/** 0, 1 and 2: how far down he is. */
		int32 Stage = 0;
		bool bArrived = false, bDown = false;
		/** Times the damage right now. */
		float Taken = 1.f;
		FVector2f Aim = FVector2f::ZeroVector;
		/** A strip on the ground where something is about to land: from, to and half as wide, in cm. */
		float MarkFrom = 0.f, MarkTo = 0.f, MarkHalf = 0.f, MarkShare = 0.f;

		// Lord Thermidor: metres he still rolls, which way, how far the deck already leaned, and metres that will give before the wheels let go
		float Rolls = 0.f, Leant = 0.f, Gives = 0.f;
		FVector2f RollWay = FVector2f::ZeroVector;
		// Big Brenda: the line she looks at, how far the car has come around her, and the wave of the last abduction
		FVector2f LineA = FVector2f::ZeroVector, LineB = FVector2f::ZeroVector;
		float Around = 0.f, CarAngle = 0.f;
		bool bHasCarAngle = false;
		int32 LiftedIn = -1;
		// Excess Baggage: seconds on a belt that runs back
		float BackFor = 0.f;
		// Cuckoo Klaus: the hand from 0 to 1, how many strikes, how many punches come now, and how long the snow holds the clock
		float Hand = 0.f, Step = 0.f, Snow = 0.f;
		int32 Strikes = 0, Punches = 1;
		// Planet Gouda: what is left of the ring, how far it has turned, damage that hasn't broken a piece yet, and the hop
		TArray<bool> Ring;
		float Turned = 0.f, Broken = 0.f, Landing = 0.f, Flung = 0.f;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
		/** The next breath fills the whole ring again. Any other one only brings a few things back. */
		bool bRefills = false;

		/** The movement he shows, since when, and what was there before. */
		FName Clip, Shown;
		float Rate = 1.f, ClipTime = 0.f, Frame = 0.f, FromFrame = 0.f;
		double Changed = -100;
		/** For the sounds: the last step he took, and whether he was swinging in the step before. */
		int32 Stepped = 0;
		bool bSwung = false;
	};
	static void KeepMove(struct FMapKeep& K, FMind& M);
	void KeepIncoming(struct FMapKeep& K) const;
	struct FPuddle { FVector At; double Since = 0, Until = 0; float Radius = 500.f; };
	struct FEgg { FVector At, Vel; double Hatches = 0; int32 Road = 0; float Along = 0.f, Health = 1.f, Hits = 1.f, Turned = 0.f; };
	/** Something flat or empty that lies there for a while: an omelette, half a shell, the empty suitcase. */
	struct FLitter { FName Piece; FVector At; float Yaw = 0.f; double Since = 0, Until = 0; float Radius = 100.f; FLinearColor Color; };
	struct FQuiet { TWeakObjectPtr<ATowerActor> Who; double Since = 0, Until = 0; bool bCase = false; FVector From = FVector::ZeroVector; };
	struct FSock { FVector At, Vel; double StuckUntil = 0; bool bStuck = false; };
	struct FFeather { FVector At, Vel; FRotator Rot, Spin; float Size = 1.f, Age = 0.f, Life = 1.f; FPropMemo Memo; };
	struct FStepped { FVector2f At; double When = 0; };

	// FreshBosses.cpp
	FMind* Find(const FSurfer& S);
	FMind& Meet(const FSurfer& S);
	FSurfer* ById(int32 Id) const;
	FSurfer* Here(EFreshBoss Who) const;
	ABuggyPawn* Car() const;
	bool CarDown() const;
	/** Metres per second. */
	float CarSpeed() const;
	double Now() const;
	static FVector2f Forward(const FSurfer& S);
	/** From him to the car, in cm. Very far when there is none. */
	FVector2f ToCar(const FSurfer& S) const;
	void Settle(FSurfer& S, float Dt) const;
	static void TurnTo(FSurfer& S, const FVector2f& Way, float DegreesPerSecond, float Dt);
	/** Starts a move, with the movement of the same name. */
	void Do(FSurfer& S, FMind& M, FName Move);
	/** What you hear all the time or in step with a movement: feet, wheels, loops and the swing at the tank. */
	void Sound(FSurfer& S, FMind& M);
	/** Done, and he walks on. */
	void Over(FSurfer& S, FMind& M);
	/** Goes on along the road from wherever he is now. */
	void FromHere(FSurfer& S);
	/** The number of this frame of the art has just come, at 30 a second. */
	static bool Frame(const FMind& M, float Number) { const float T = (Number - 1.f) / 30.f; return M.Was < T && M.Time >= T; }
	float Seconds(const FSurfer& S, FName Clip, float Or) const;
	/** Whether it is time for this move: the rest is over and the moment is right, or the F1 menu asked for it. */
	static bool Wants(const FMind& M, FName Move, bool bMoment);
	static void Mark(FMind& M, float From, float To, float Half, float Share);
	/** Everything on a strip in front of him, in metres. Returns true if the car was hit. */
	bool Strike(FSurfer& S, float From, float To, float Half, float ToCarDamage, float Fling, float ToTowers, FName Sound);
	/** One hit at a tower. However hard it is, it only takes the share TowerHitMost in rules.csv, if that is there. */
	void HitTower(int32 Index, float Damage);
	/** Everything around a place. */
	bool Blast(FSurfer& S, const FVector& At, float Radius, float ToCarDamage, float Fling, float TowerRadius, float ToTowers);
	void Drop(FSurfer& S, FName Who, int32 Count, const FVector& At, float Fling);
	float HealthForOthers(const FSurfer& S) const;
	ATowerActor* ClosestTower(const FVector& At, float Radius, bool bAwake) const;
	bool TowerHeight(const ATowerActor& T, double Z) const;
	void Quiet(ATowerActor& T, float Long, bool bCase, const FVector& From);
	/** What the map does here: the deck's pull in cm/s2, and a belt's speed in cm/s. */
	static FVector2f Pull();
	FVector2f Belt(const FVector2f& At) const;
	static bool Weightless();
	void FeelCar(float Dt);
	void DrawMark(const FSurfer& S, const FMind& M);
	/** A loose piece of theirs, or a simple shape for as long as there is none. */
	void Show(FName Piece, const FVector& At, const FQuat& Turn, float Size, float Radius, const FLinearColor& Color, bool bFlat = false);
	/** Pieces that a stage without real bosses wants to see. */
	TMap<FName, TArray<FTransform>> Staged;
	/** How big they are, for the ring around the mouse. Only tower defense changes it. */
	float Bigger = 1.f;

	// FreshFights.cpp
	bool Lobster(FSurfer& S, FMind& M, float Dt);
	void StartRoll(FSurfer& S, FMind& M, const FVector2f& Way, float Metres);
	/** He has stopped rolling, or stands on his wheels again. */
	void RollOn(FSurfer& S, FMind& M);
	bool Hen(FSurfer& S, FMind& M, float Dt);
	/** The car has just driven a straight line right in front of her. */
	bool SeesLine(const FSurfer& S, FMind& M) const;
	bool Baggage(FSurfer& S, FMind& M, float Dt);
	void PlaceRamp(bool bBig, const FVector& At, float Yaw, double Until);
	bool Clock(FSurfer& S, FMind& M, float Dt);
	void HitPendulum(FSurfer& S, FMind& M);
	bool Mouse(FSurfer& S, FMind& M, float Dt);
	void FillRing(FMind& M) const;
	int32 Left(const FMind& M) const;
	FVector RingAt(const FSurfer& S, const FMind& M, int32 Piece) const;
	/** A tilted circle around her: its middle, how far out it runs, and the turn that tilts it. */
	FTransform RingPlane(const FSurfer& S, const FMind& M, bool bSecond, float& Wide) const;
	/** Pieces in the first of her rings. The others are in the second one. */
	static int32 InFirst(const FMind& M);
	void BreakPiece(FSurfer& S, FMind& M, int32 Piece);
	void RunEggs(float Dt);
	void RunSocks(float Dt);
	void RunWaiters();
	void DrawFights();

	TMap<int32, FMind> Minds;
	TArray<FPuddle> Puddles;
	TArray<FEgg> Eggs;
	TArray<FLitter> Litter;
	TArray<FQuiet> Hushed;
	TArray<FSock> Socks;
	TArray<FFeather> Feathers;
	/** Where the car drove in the last seconds, a dot every metre. */
	TArray<FStepped> Trail;
	/** Waiters on their way: pending bell rings and active waiter lures, one per Lord Thermidor. */
	struct FWaiterOrder { int32 BossId = INDEX_NONE, Count = 0; };
	struct FWaiterCall { int32 BossId = INDEX_NONE, Call = 0; };
	TArray<FWaiterOrder> WaitersDue;
	TArray<FWaiterCall> WaiterCalls;
	/** What the car feels from all of them together. */
	FBossForces Feels;
	bool bFelt = false;
	/** The empty trunk is a ramp. */
	TWeakObjectPtr<UStaticMeshComponent> Ramps[2];
	FPropArt Art;
	bool bArt = false;
	FRandomStream Dice;

	ACrowd* Crowd = nullptr;
	ARoundGame* Round = nullptr;
	FEnemyDress* Dress = nullptr;
	static inline FFreshBosses* Current = nullptr;
	static inline TMap<FName, float> Mine;
};
