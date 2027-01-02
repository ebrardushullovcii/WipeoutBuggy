#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"
#include "PropArt.h"

class ABuggyPawn;
class ACrowd;
class ARoundGame;
class ATowerActor;
class FEnemyDress;
enum class ESurferClip : uint8;
struct FDamageFrom;
struct FSurfer;
struct FWaveGroup;

/** What an enemy does besides walking and hitting. From the column Kind of data/enemies.csv. */
enum class ESpecialJob : uint8 { None, Thief, Thrower, Helper, Sneak, Hitcher, Builder, Balloon, Singer, Twin, Roller };

/** Something far away that the player should know about. The screens draw an arrow to it. */
struct FFarNews
{
	FVector At = FVector::ZeroVector;
	const TCHAR* Word = TEXT("");
	/** Whose work it is. */
	FName Who;
};

/**
 * The ten enemies with a job of their own: beachcomber, melon dad, worried mum, cardboard sneak, hitchhiker, sandcastle builder, balloon seller, lullaby singer,
 * get-along twins and tire roller. They live in the crowd like everyone else, and this knows what is special about them.
 * The crowd owns one of these and asks it in a few places. docs/newest-enemies.md lists them, and says how a finished model gets in.
 * Every number comes from data/enemies.csv and data/enemy_moves.csv. Without that table all of them are ordinary surfers.
 */
class FSpecialEnemies
{
public:
	~FSpecialEnemies();
	/** Keep is the crowd's list of meshes, so nobody throws away what they carry. */
	void Setup(ACrowd& InCrowd, ARoundGame& InRound, FEnemyDress& InDress, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep);
	void Detach();
	/** After spawning the saved crowd, put each surfer back in the job they had. */
	void SaveProgress(struct FMapKeep& K);
	/** Everyone is gone, and the numbers may have changed. */
	void Clear();

	// ---- asked by the crowd
	void Spawned(FSurfer& S);
	/** Once a step, before anyone moves. May add surfers, so nobody may hold on to one across it. */
	void Advance(float Dt);
	/** Once a step, after everyone has moved. */
	void After(float Dt);
	/** Times the usual speed. */
	float Pace(const FSurfer& S) const;
	/** Moves whoever is busy with their job. False for everyone else. */
	bool Move(FSurfer& S, float Dt, float Pace, const FVector2f& Away);
	/** What is left of some damage. */
	float Takes(FSurfer& S, float Damage, const FDamageFrom& From);
	/** Beaten, but not gone: the other twin may still wake him up. */
	bool Saves(FSurfer& S);
	/** Towers can't aim at this one. Whatever they fire at others can still hit him. */
	bool Hides(const FSurfer& S) const;
	/** In the middle of a job of their own, such as throwing, building or singing. Then they stand where they are on purpose. */
	bool AtWork(const FSurfer& S) const;
	/** What the gear that somebody handed out adds on top of a surfer's health, as a share of it. */
	float Armour(const FSurfer& S) const;

	// ---- asked by the crowd while it draws
	void BeginDraw();
	/** Whoever sits on the car turns with it. */
	void Stand(const FSurfer& S, FQuat& Turn, FVector& At) const;
	/** Shows their own movements: frames A and B of the picture, and how far it is from one to the other. */
	void Pose(const FSurfer& S, float& A, float& B, float& Blend);
	/** Where to measure from how far away somebody is. The twins share a shirt, so they need the same distance version. */
	FVector SeenAt(const FSurfer& S) const;
	/** What they carry, with the same place, the same distance version and the same numbers as the body. */
	void Carry(const FSurfer& S, int32 Lod, const FTransform& At, const FTransform& Was, TConstArrayView<float> Numbers);
	void EndDraw();
	/** Draws special-enemy props only (used when sparse active-pool tracking already ended active Pieces pools). */
	void EndDrawPropsOnly();
	/** Visits every carried-piece pool (for sparse active-pool binding). */
	void ForEachPool(TFunctionRef<void(FInstancePool&)> Fn);

	// ---- asked by the round and the towers
	/** What the wave wants, without whoever is left out. Everyone in the game's waves goes through here. */
	TArray<FWaveGroup> InWave(const TArray<FWaveGroup>& Planned) const;
	/** Beaten for good. Opens the sack, lets go of the twin and so on. */
	void Beaten(FSurfer& S, const FDamageFrom& From);
	/** How high somebody who flies is above the ground, in cm. The balloon seller sinks with every balloon. */
	float FliesAt(const FSurfer& S, float Usual) const;
	/** The car drives into this one with this speed in cm/s. True if that is all that happens: no damage to the car, and no slowing down. */
	bool Rammed(FSurfer& S, const FVector2f& Speed);
	FName NearbyLoop(const FSurfer& S, float& Tone) const;
	bool Snores(const ATowerActor& T) const;
	/** Sleeping towers do nothing. */
	bool Sleeps(const ATowerActor& T) const;
	/** False while there is no table for them, so everybody stays an ordinary surfer. */
	static bool HasNumbers() { return Table().Num() > 0; }
	/** An open sandcastle: the wave isn't over. */
	bool KeepsWave() const { return Castles.ContainsByPredicate([](const FCastle& C) { return C.Left > 0; }); }
	void ClearCastles() { Castles.Reset(); }
	// ---- for Road Trip, which moves them itself. TripFolk.cpp
	struct FTripCastle { FVector At = FVector::ZeroVector; float Yaw = 0.f, Built = 0.f; double Opened = -100; };
	/** What stands on a trip right now, for the drawing. */
	TArray<FTripCastle> TripCastles;
	/** The pieces fly towards Way. */
	void BreakCastle(const FVector& At, float Yaw, float Way, bool bThrough);
	/** Shows one of their own movements. */
	void Act(const FSurfer& S, FName Clip) { if (FJob* J = Find(S); J && J->Shown != Clip) Show(*J, Clip); }
	/** The twin who walks, and how much of the time is left until he has woken the other one, from 1 to 0. Less than 0 while both are up. */
	bool Leads(const FSurfer& S) const { const FJob* J = Find(S); return !J || J->bLeads; }
	float TwinWakes(const FSurfer& S) const;
	/** For a trip, which moves everybody itself: twins get their other half, and the two stay together. */
	void TwinsOnTrip();
	TArray<FFarNews> FarAway() const;
	/** For whoever wants to build a tower there. */
	bool IsCastle(const FVector2f& At, float Within) const;

	/** For weapons that take what hangs on the bone "board", such as the burglar gulls: whoever loses their things stops their job for a while, or for good. */
	void Rob(FSurfer& S);
	/** A tower is gone and the ones after it moved up one place. */
	void ForgetTower(int32 Index)
	{
		for (TPair<int32, FJob>& Pair : Jobs)
		{
			int32& T = Pair.Value.ByTower;
			if (T == Index) T = INDEX_NONE; else if (T > Index) --T;
		}
	}

	// ---- numbers
	/** From data/enemy_moves.csv, unless the F1 menu says otherwise. */
	static float Num(FName Stat);
	static void SetNum(FName Stat, float Value);
	/** Reads the table again, after the numbers in data have changed. */
	static void TakeNumbers() { Table(true); }
	/** The number from the table, whatever the F1 menu says. What isn't there counts as Or. */
	static float Usual(FName Stat, float Or = 0.f);
	static ESpecialJob JobOf(FName Enemy);
	/** All of them that data/enemies.csv knows. */
	static TArray<FName> Known();
	/** Whether this enemy may come in the waves. From the rows InWaves of data/enemy_moves.csv, unless the F1 menu says otherwise. Whoever has no row there comes. */
	static bool Comes(FName Enemy);
	static void SetComes(FName Enemy, bool bThey) { SetNum(WaveStat(Enemy), bThey ? 1.f : 0.f); }
	static FName WaveStat(FName Enemy) { return FName(*(TEXT("InWaves_") + Enemy.ToString())); }
	/** False until the model is in the game. A normal surfer with a few simple shapes stands in. */
	bool HasModel(FName Enemy) const;

	/** True when any special enemy job is currently active (fast skip for Hides()). */
	bool HasJobs() const { return !Jobs.IsEmpty(); }
	bool HasJob(int32 Id) const { return Jobs.Contains(Id); }
	// ---- for the F1 menu
	static FSpecialEnemies* Get() { return Current; }
	static inline bool bInWaves = true, bWithoutModel = true, bShapes = true;
	static inline float HowMany = 1.f;
	/** The closest one with a model shows its next movement. Returns what it is called, or nothing. */
	FString ShowOff();
	/** The closest one loses his things. */
	bool RobClosest();
	/** Every sneak loses his cardboard. Returns how many. */
	int32 ExposeAll();
	/** The closest hitchhiker within 30 m jumps onto the car, however fast it is. */
	bool JumpOnNow();
	/** The closest tire roller within 60 m rolls away, as if the car had hit him. */
	bool RamNow();
	/** The closest balloon seller loses one balloon. */
	bool PopNow();
	FString Say() const;

private:
	friend class ATideCrew;
	/** Something that hits every frame counts as one steady hit. */
	struct FHitBy { uint32 Who = 0; double At = -100; };
	struct FJob
	{
		ESpecialJob Is = ESpecialJob::None;
		/** Where they are in their job, since when, and when it may start again. 0 is walking like everybody. */
		int32 Phase = 0;
		double Since = 0, Next = 0, RobbedUntil = 0;
		/** Knocked about or stopped in the last step, and whether the one thing in this phase that happens only once has happened. */
		bool bLoose = false, bStopped = false, bDone = false;
		float Timer = 0.f, Size = 1.f;

		// Beachcomber: XP in the sack, and how far he has run home with it
		float Sack = 0.f, Ran = 0.f;
		/** What his sack looks like it holds. He first has to pick it up and drop it in, and beaten he keeps the sack until it bursts. */
		float SackSeen = 0.f;
		// Melon dad: at the car this time. Worried mum: which gear she holds up, and how much time she has to catch up
		bool bAtCar = false;
		int32 Holds = 0;
		float Behind = 0.f;
		// Cardboard sneak, sandcastle builder, tire roller
		bool bFound = false, bBuilt = false, bNoTire = false;
		/** The cardboard is still in his hands, although everybody knows by now. */
		bool bHolds = false;
		// Balloon seller
		FHitBy Hits[3];
		double LastPop = -100;
		bool bPopsOne = false, bPopsAll = false;
		// Lullaby singer
		TWeakObjectPtr<ATowerActor> Tower;
		// Whoever falls on others when they land, and whose work that was
		bool bLandsOn = false;
		int32 ByTower = INDEX_NONE;
		FName ByWeapon;
		// Hitchhiker: her place on the car, how big she is on the ground, and whether her tent is up
		int32 Seat = 0;
		float Walks = 1.f;
		bool bTent = false;
		FVector From = FVector::ZeroVector;
		// Get-along twins. Leads: the one who walks. The other one goes along
		int32 Partner = INDEX_NONE;
		bool bRight = false, bLeads = true, bHangs = false;
		/** Both do what the crowd does right now, because somebody has them or they are hitting something. And one place for both to be seen from, so they always look equally far away. */
		bool bCrowds = false;
		FVector Middle = FVector::ZeroVector;
		float Force = 1.f;
		// Tire roller
		FVector2f Way = FVector2f::ZeroVector;
		float Left = 0.f, Slope = 0.f;
		/** How far the tire has turned, in tenths of a turn, and where it was then. */
		float Turned = 0.f;
		FVector2f Rolled = FVector2f::ZeroVector;
		TSet<int32> Bowled;

		/** Which movement of their own they show instead of the crowd's, since when, and what was there before. Asked is from the F1 menu. */
		FName Shown, Asked;
		double ShownAt = 0, AskedAt = 0, AskedUntil = 0, Changed = -100;
		FName Was;
		float Frame = 0.f, FromFrame = 0.f;
	};
	struct FMelon { FVector From, To; float Time, Flight, Damage; bool bAtCar; FName Who; };
	struct FCastle
	{
		FVector At;
		float Yaw = 0.f;
		int32 Builder = INDEX_NONE, Road = 0, Left = 0;
		/** The builder was walking over the open ground, so his guests do too, and on the same way. */
		bool bOffRoad = false;
		int32 Gate = INDEX_NONE;
		float Along = 0.f, Health = 1.f, Hits = 1.f;
		/** How far it is built, from 0 to 1. */
		float Built = 0.f;
		double Next = 0, Opened = -100, Guest = -100;
		/** Which of the four doors is next. */
		int32 Door = 0;
	};
	struct FNap { TWeakObjectPtr<ATowerActor> Who; double Since = 0, Until = 0, AwakeUntil = 0; bool bAwake = false; FVector Top = FVector::ZeroVector; FQuat Turn = FQuat::Identity; float Size = 2.f; };
	/** A model that plays one movement, holds its last frame and is gone after so many seconds. Since may lie in the future. */
	struct FShow
	{
		FName Piece, Clip;
		FTransform At;
		double Since = 0;
		float Seconds = 1.f;
		/** Flies off with this speed, turns over, and lies flat after Lands seconds. */
		FVector Speed = FVector::ZeroVector;
		float Lands = 0.f;
		/** Pops up from nothing, like her tent. */
		bool bGrows = false;
		/** Height of the pivot above flat ground after landing. Negative keeps a wall or airborne pose. */
		float RestHeight = -1.f;
	};
	/** A place on the car for a hitchhiker, from art/hitchhiker/places.json. In the car's own space, like the places for weapon parts. */
	struct FSeat { FTransform At; bool bSits = false, bInTheWay = false; TArray<FString> Blocked; TArray<int32> NotWith; };
	struct FPiece { FInstancePool Pools[4]; };


	// SpecialEnemies.cpp
	static const TMap<FName, float>& Table(bool bAgain = false);
	FJob* Find(const FSurfer& S);
	const FJob* Find(const FSurfer& S) const;
	FSurfer* ById(int32 Id) const;
	FSurfer* Closest(TFunctionRef<bool(const FSurfer&, const FJob&)> Which) const;
	/** Walks like everybody, so there is time for the job. */
	bool IsFree(const FSurfer& S) const;
	static bool IsLoose(const FSurfer& S);
	bool IsRobbed(const FJob& J) const;
	/** The car stands or drives right beside them, so they hit it before they go on. */
	bool CarBeside(const FSurfer& S) const;
	/** Somebody pushed, lifted, stunned or froze them. */
	void Disturb(FSurfer& S, FJob& J, bool bLoose);
	/** The next part of the job, with this movement of their own if the art has it. */
	void Enter(FJob& J, int32 Phase, FName Clip = NAME_None);
	void Show(FJob& J, FName Clip);
	/** How long this movement takes. Or, as long as there is no art for it. */
	float Seconds(const FSurfer& S, FName Clip, float Or) const;
	void Play(FSurfer& S, ESurferClip Clip, float Rate = 1.f) const;
	/** False if they fell over an edge. */
	bool Step(FSurfer& S, const FVector2f& Speed, float Dt) const;
	static void Look(FSurfer& S, const FVector2f& To, float Dt, float Rate = 9.f);
	/** Stands there, looks that way and makes room. */
	bool Wait(FSurfer& S, const FVector2f& To, const FVector2f& Away, float Dt) const;
	/** Whoever is close to where this one lands loses this share of their health. */
	void LandOn(FSurfer& S, FJob& J, float Reach, int32 Most, float Share, bool bKnocks);
	void Shapes(const FSurfer& S, const FJob& J, const FVector& At) const;
	void Things(const FSurfer& S, const FJob& J, TFunctionRef<void(const TCHAR*)> Put) const;
	void AddPiece(FName Name, int32 Lod, const FTransform& At, const FTransform& Was, TConstArrayView<float> Numbers);
	void DrawProps();
	/** Later: in so many seconds. */
	void ShowOnce(FName Piece, FName Clip, const FVector& At, float Yaw, float Lasts, float Size = 1.f, float Later = 0.f);
	/** The version of this model that belongs to the map, or the one from the coast. */
	FName Local(const TCHAR* Piece) const;
	void PoseOwn(const FSurfer& S, FJob& J, float& A, float& B, float& Blend);

	// SpecialJobs.cpp
	bool MoveThief(FSurfer& S, FJob& J, float Dt, float Pace, const FVector2f& Away);
	bool MoveThrower(FSurfer& S, FJob& J, float Dt, const FVector2f& Away);
	bool MoveHelper(FSurfer& S, FJob& J, float Dt, const FVector2f& Away);
	bool MoveSneak(FSurfer& S, FJob& J, float Dt, const FVector2f& Away);
	bool MoveBuilder(FSurfer& S, FJob& J, float Dt, const FVector2f& Away);
	bool MoveSinger(FSurfer& S, FJob& J, float Dt, const FVector2f& Away);
	/** The closest normal surfers without all the gear, at most Count. */
	TArray<FSurfer*> Needy(const FSurfer& S, int32 Count) const;
	void HandOut(FSurfer& S);
	void TakeOffWashed();
	void Throw(FSurfer& S, const FJob& J);
	void FlyMelons(float Dt);
	/** bFlies: somebody hit him, so there is no time to look surprised. */
	void Uncover(FSurfer& S, FJob& J, bool bFlies = false);
	void DropBoard(const FSurfer& S, FJob& J, bool bFlies);
	bool MayBuild(const FVector2f& At, float Z) const;
	FCastle* CastleOf(const FSurfer& S);
	void RunCastles();
	bool CanSleep(const ATowerActor& T) const;
	void RunNaps();
	/** Where the nightcap goes on this tower with the upgrades it has. */
	static void PlaceCap(FNap& N, const ATowerActor& T);

	// SpecialStunts.cpp
	bool MoveHitcher(FSurfer& S, FJob& J, float Dt);
	/** Reads the places for the car the player drives. */
	void LoadSeats();
	/** The first free place that no weapon needs, or INDEX_NONE. Not counting the one she has herself. */
	int32 FreeSeat(const FJob* Mine = nullptr) const;
	bool GetOn(FSurfer& S, FJob& J);
	bool Sits(int32 Seat) const;
	void PutUpTent(const FSurfer& S, FJob& J);
	/** How fast up, to be on the ground again after this time. */
	float FallsIn(const FSurfer& S, float Time, float Or) const;
	bool MoveRoller(FSurfer& S, FJob& J, float Dt, const FVector2f& Away);
	void RunRiders(float Dt);
	void GetOff(FSurfer& S, FJob& J, const FVector& Speed, FName Clip);
	void ThrowOff(FSurfer& S, FJob& J);
	int32 Riders() const;
	/** The place on the car, which way she looks there, and how big she is. */
	FTransform SeatOf(const FJob& J) const;
	void Bowl(FSurfer& S, FJob& J);
	void TurnTire(const FSurfer& S, FJob& J) const;
	/** Which movement fits what he is doing, with the tire or without it. */
	FName RollerClip(const FSurfer& S, const FJob& J, double& Time) const;
	void LoseTire(const FSurfer& S, FJob& J);
	float Pop(FSurfer& S, FJob& J, const FDamageFrom& From);
	int32 Balloons(const FSurfer& S) const;
	/** Which movement fits, in the air and pulled down. */
	FName BalloonClip(const FSurfer& S, double& Time) const;
	void ShowPop(const FSurfer& S, int32 Which);
	void PairUp();
	void RunTwins();
	void KeepTogether(FSurfer& Lead, FJob& JL, FSurfer& Other, FJob& JO);

	TMap<int32, FJob> Jobs;
	TArray<FMelon> Melons;
	TArray<FCastle> Castles;
	TArray<FNap> Naps;
	TArray<FShow> Shows;
	TArray<FSeat> Seats;
	/** Whose places those are. */
	FName SeatsOf;
	/** Twins who are still alone. */
	TArray<int32> Alone;
	bool bPairing = false;
	double NextSweep = 0;
	/** How long the car has been doing it, for the hitchhikers. */
	float CarInAir = 0.f, CarDrifts = 0.f;
	int32 NextShown = 0;

	struct FCarryKey
	{
		FName Enemy;
		const TCHAR* Thing = nullptr;
		int32 Model = 0;
		bool operator==(const FCarryKey& O) const { return Enemy == O.Enemy && Thing == O.Thing && Model == O.Model; }
		friend uint32 GetTypeHash(const FCarryKey& K)
		{
			return HashCombineFast(HashCombineFast(GetTypeHash(K.Enemy), PointerHash(K.Thing)), GetTypeHash(K.Model));
		}
	};
	TMap<FName, FPiece> Pieces;
	TMap<FCarryKey, FName> CarryCache;
	/** Things that stand or fly on their own: castle, melon, nightcap. */
	FPropArt Props;

	ACrowd* Crowd = nullptr;
	ARoundGame* Round = nullptr;
	FEnemyDress* Dress = nullptr;
	static inline FSpecialEnemies* Current = nullptr;
	static inline TMap<FName, float> Mine;
};
