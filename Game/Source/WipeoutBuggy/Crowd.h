#pragma once

#include "CoreMinimal.h"
#include "GameData.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "RoadMap.h"
#include "Crowd.generated.h"

class ARoundGame;

enum class ESurferMood : uint8 { Walk, Chase, GoHome, HitTank, HitTower, Ride, Slide, GetUp, Fly, Cheer, Held };
enum class ESurferClip : uint8 { Run, Idle, Attack, Hit, Slide, GetUp, Ride, WipeoutA, WipeoutB, WipeoutC, Cheer,
	// What the car's weapons do to them
	Spun, Bubble, Dropped, Blasted, HotFeet, Loud, DancePoint, DanceSwim, DanceTwist, Dragged, Swatted, Stuffed, StadiumWave, Num };

/** Who caused some damage: the car's weapon, or a tower by its index in the round. */
struct FDamageFrom
{
	int32 Tower = INDEX_NONE;
	FName Weapon;
	bool IsCar() const { return Tower == INDEX_NONE; }
};

struct FSurfer
{
	int32 Id = 0;
	const FEnemyInfo* Info = nullptr;
	int32 Road = 0;
	float Along = 0.f; // metres
	float Off = 0.f;   // cm to the side
	float WantOff = 0.f;
	FVector Pos = FVector::ZeroVector, Was = FVector::ZeroVector, Vel = FVector::ZeroVector;
	float Yaw = 0.f, WasYaw = 0.f, Tilt = 0.f, Spin = 0.f, SpinSpeed = 0.f;
	float Health = 1.f, MaxHealth = 1.f, Hits = 1.f;

	ESurferMood Mood = ESurferMood::Walk;
	float MoodTime = 0.f;
	bool bDead = false;
	int32 TankSlot = INDEX_NONE;
	int32 Tower = INDEX_NONE, CheckedTower = INDEX_NONE;

	double AngryUntil = 0, SlowUntil = 0, StopUntil = 0, StopRest = 0, FrozenUntil = 0, WetUntil = 0, PushRest = 0, BurnUntil = 0, NextAttack = 0, HeldUntil = 0, RammedUntil = 0;
	float Slow = 0.f, Burn = 0.f, Brittle = 1.f, ShatterShare = 0.f, ShatterRadius = 0.f;
	int32 HeldBy = INDEX_NONE, BurnBy = INDEX_NONE, FrozenBy = INDEX_NONE;
	// ---- from the car's weapons
	/** While held, whoever holds them sets the position. HotUntil: hopping over burning ground. FlatUntil: pressed flat, drawn by the weapon. */
	double HoldUntil = 0, HotUntil = 0, FlatUntil = 0;
	/** What they do while they can't move, and how they go down when the next hit beats them. Num means the usual. */
	ESurferClip StopClip = ESurferClip::Hit, HoldClip = ESurferClip::Bubble, EndClip = ESurferClip::Num;
	/** Where that hit throws them, if it has an opinion. */
	FVector Kick = FVector::ZeroVector;
	bool bSwinging = false;
	float SwingTime = 0.f;
	bool bSwingAtCar = false;
	float RideSide = 0.f;

	ESurferClip Clip = ESurferClip::Run, LastClip = ESurferClip::Run;
	float ClipTime = 0.f, LastClipTime = 0.f, ClipBlend = 1.f, ClipRate = 1.f, WasFrame = 0.f;
	float Flash = 0.f, Look = 0.f, Size = 1.f;
	/** Which of the crowd's looks this one has. */
	int32 Model = 0;

	FVector2f Flat() const { return FVector2f(Pos.X, Pos.Y); }
};

/** All surfers. One actor moves, hurts and draws every one of them, so hundreds stay cheap. */
UCLASS()
class ACrowd : public AActor
{
	GENERATED_BODY()

public:
	ACrowd();
	void Setup(ARoundGame* InRound, const FRoadMap* InMap);
	void Clear();

	FSurfer& Spawn(FName Enemy, int32 Road, float Along, float Off, float HealthScale, float HitScale);
	/** Moves everyone. Called by the round, so pausing stops them. */
	void Advance(float Dt);
	/** Fills the instanced meshes. Runs while paused too, so the camera can fly around. */
	void Draw(float Dt);

	// ---- things that happen to surfers. All take an index from Near or Alive.
	float Hurt(FSurfer& S, float Damage, const FDamageFrom& From);
	/** Slides them back. Direction zero means back down the road. */
	void Push(FSurfer& S, float Metres, const FVector2f& Direction, int32 ByTower = INDEX_NONE);
	void Stop(FSurfer& S, float Seconds, bool bFrozen, int32 ByTower = INDEX_NONE, bool bForce = false);
	void Chill(FSurfer& S, float Share, float Seconds, int32 ByTower = INDEX_NONE);
	void KnockDown(FSurfer& S, const FVector& Speed);
	/** Somebody has them: a bubble, a tornado, a dog. The holder sets Pos and Yaw until then. False when they can't be held right now. */
	bool Hold(FSurfer& S, float Seconds, ESurferClip Clip, bool bForce = false);
	/** Lets go of them early, with this speed. */
	void LetGo(FSurfer& S, const FVector& Speed);
	/** Up onto a wave that moves with this speed. */
	void StartRide(FSurfer& S, const FVector2f& Direction, float Seconds);
	void Anger(FSurfer& S);
	/** Back to the very start of its road, near the ship. */
	void BlowToSea(FSurfer& S, float Along);
	void Celebrate();

	template <class F> void Near(const FVector2f& At, float Radius, F&& Do)
	{
		const int32 X0 = CellOf(At.X - Radius), X1 = CellOf(At.X + Radius), Y0 = CellOf(At.Y - Radius), Y1 = CellOf(At.Y + Radius);
		const float R2 = Radius * Radius;
		for (int32 x = X0; x <= X1; ++x) for (int32 y = Y0; y <= Y1; ++y)
			if (const TArray<int32>* Cell = Cells.Find(FIntPoint(x, y)))
				for (const int32 i : *Cell)
					if (Surfers.IsValidIndex(i) && !Surfers[i].bDead && FVector2f::DistSquared(Surfers[i].Flat(), At) <= R2) Do(Surfers[i]);
	}
	/** Same, but gathered first, for actions that move or beat surfers while looping. */
	TArray<FSurfer*> Gather(const FVector2f& At, float Radius);

	TArray<FSurfer> Surfers;
	/** From the F1 menu. */
	float SpeedScale = 1.f;
	int32 Alive() const { return AliveCount; }
	double Clock() const { return Now; }
	float Ground(const FVector2f& At, float FromZ);
	static FVector2f CarBox() { return FVector2f(190.f, 125.f); }

private:
	static int32 CellOf(float V) { return FMath::FloorToInt(V / 300.f); }
	void FillCells();
	void Move(FSurfer& S, float Dt);
	void MoveFlying(FSurfer& S, float Dt);
	void Swing(FSurfer& S, float Dt, bool bAtCar);
	void Beat(FSurfer& S, const FDamageFrom& From);
	void SetMood(FSurfer& S, ESurferMood Mood);
	void Play(FSurfer& S, ESurferClip Clip, float Rate = 1.f, bool bRestart = false);
	void PickTankSlot(FSurfer& S);
	void LoadClips();
	int32 PickLook(const FSurfer& Me);
	TArray<FString> LookNames;

	struct FClip { float Start = 0, Count = 1, Fps = 24; bool bLoop = true, bReal = false; };
	FClip Clips[(int32)ESurferClip::Num];

	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Meshes;
	/** The beach ball that surfers get stuffed into. It follows the same bones. */
	FInstancePool Suit;
	/** Every look is its own set of four meshes, from close up to far away. They share one skeleton and all clips. */
	struct FLook { FInstancePool Pools[4]; };
	TArray<FLook> Looks;

	ARoundGame* Round = nullptr;
	const FRoadMap* Map = nullptr;
	TMap<FIntPoint, TArray<int32>> Cells;
	TMap<FIntPoint, float> Heights;
	TSet<int32> TakenSlots;
	double Now = 0;
	int32 NextId = 1, AliveCount = 0, Swinging = 0;
	FRandomStream Dice;
};
