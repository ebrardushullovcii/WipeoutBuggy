#pragma once

#include "CoreMinimal.h"
#include "CrowdFast.h"
#include "Tasks/Task.h"
#include "CrowdLookups.h"
#include "CrowdWorkers.h"
#include "FightBeat.h"
#include "FreshBosses.h"
#include "GameData.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "NewerEnemies.h"
#include "PropArt.h"
#include "RoadMap.h"
#include "SpecialEnemies.h"
#include "WalkGrid.h"
#include "Crowd.generated.h"

/** The bosses of the five new maps are hooked in: docs/new-bosses/game-code.md. */
#define WB_FRESH_BOSSES 1

/** The lines that call the ten newest enemies are in, so their own files can compile. */
#define WITH_SPECIAL_ENEMIES 1

class ARoundGame;

enum class ESurferMood : uint8 { Walk, Chase, GoHome, HitTank, HitTower, Ride, Slide, GetUp, Fly, Cheer, Held, Gather, Roam };
/** Tells SmallSurprises.h that the clips and the things in hand below are there. */
#define WB_SMALL_SURPRISES 1

enum class ESurferClip : uint8 { Run, Idle, Attack, Hit, Slide, GetUp, Ride, WipeoutA, WipeoutB, WipeoutC, Cheer, Arrive, SpecialIn, SpecialLoop, SpecialOut, Dazed,
	// What the car's weapons do to them
	Spun, Bubble, Dropped, Blasted, HotFeet, Loud, DancePoint, DanceSwim, DanceTwist, Dragged, Swatted, Stuffed, StadiumWave,
	// The mini evolutions Static Cling and Spare Sheets
	ClingToe, ClingShorts, Plop, SpareCatch, SpareRun, SpareBoo,
	// Gulp, Bouncy Whale, Bubble Wrap, Conga Line, Juggling Act and Gift Wrap
	Gulped, Burped, Boing, FlatOnWrap, Conga, CongaFirst, Juggled, Thrown, Huddled, Wrapped,
	// It's Catching, Hall of Mirrors and Finders Keepers
	Achoo, Admire, Dazzled, Robbed, ChaseBoard, ChaseFist,
	// Slip and slide, Flamingo blender and Crab bombers
	BobRide, CamelSpin, Pirouette, Kart, PitStop,
	// Whoever stepped on one of Auntie Ouch's children
	Hop,
	// Go With the Flow and Good Coach, Bad Coach
	Drift, DriftDown, WhichWay, Bonk,
	// What four merged towers do to the big enemies, and what the bosses make of it. From art/big-enemy-moves. Has() says who knows them.
	Caught, Guilty, Shaken, Trapped, Scrubbed, Lick, LickStuck, LickFree, Souvenir, Wash, Refuse,
	// Tied into a hay bale by the lawnmower
	Baled,
	// One of Tank Topps's shirts
	ShirtOn, ShirtProud,
	// What Whistler's lifeguards do to a crowd carrier, and The Big Hunk to a boss. Each follows a move of theirs frame by frame, see Pose()
	Grabbed, Carried, Tossed, Flying, Wrestled,
	// Lunch Break and Mirage, from art/small-surprises
	LunchSit, LunchChew, LunchChewFast, LunchGetUp, MirageDive, MirageStuck, MirageOut,
	// The big moves of the kite captain, the shark rider and the surfer king
	Dash, Crash, TakeOff, Dive, Pop, BigWave, Drop, Tantrum,
	// Fighting over Nana's Handbag, from art/road-items
	Tug,
	// What the other merged towers do to everybody with a surfer's body. Speed Trap, Snow Globe, Car Wash and Free Samples use the moves from Caught to LickFree for them too
	SlushCaught, SlushStuck, Hugged, Charged, Clinging, LightWalk, LightFly, LightZap, BallThrow, Dunked, FlumeRide, FlumeOut, LookUp, Copycat, Jackpot,
	// Popsicle in endless: frozen into a giant ice pop, from art/endless/ice-pop. The crowd draws the pop around him while one of these plays
	IcePopFreeze, IcePop, IcePopBump, Num };
/** In Show a boss stands still and plays one move for the player. Smash is everybody's hit at the car, whatever the move looks like. */
enum class EBossAct : uint8 { Arrive, None, DoorsOpen, Unload, DoorsClose, Warn, Charge, Shield, Smash, Show,
	// The kite captain: to another road, and down to the ground and up again. FBossMoves::IsDown counts on this order.
	Switch, Fall, Crash, Down, TakeOff,
	// The shark rider
	Dive, Under, Pop,
	// The surfer king
	BigWave, Drop, Tantrum };

/** Who caused some damage: the car's weapon, or a tower by its index in the round. */
struct FDamageFrom
{
	int32 Tower = INDEX_NONE;
	FName Weapon;
	/** Something thrown from the car. Nobody gets angry at the driver because of a goat. */
	FName Item;
	/** Step length for continuous tower damage over time, or 0 for a discrete hit. */
	float Step = 0.f;
	/** Plughole has already checked the health threshold. Keep ordinary XP and death handling. */
	bool bPlughole = false;
	/** The map itself did it, like a boat of the regatta. It's nobody's weapon: nobody gets angry at the car, and no upgrade adds to it. Whoever it beats still pays XP. */
	bool bEnvironment = false;
	bool IsCar() const { return !bEnvironment && Tower == INDEX_NONE && Item.IsNone(); }
};

/** What a boss is up to besides walking its road. */
struct FBossState
{
	EBossAct Act = EBossAct::Arrive;
	float Time = 0.f, Haste = 1.f, Wait[3] = {};
	int32 Count = 0;
	FVector2f Aim = FVector2f::ZeroVector;
	ESurferClip Shows = ESurferClip::Num;

	// ---- on the way somewhere else: from where, to where, how long, and where that is on which road
	FVector From = FVector::ZeroVector;
	FVector2f To = FVector2f::ZeroVector;
	float Long = 0.f, Along = 0.f;
	int32 Road = INDEX_NONE, Tower = INDEX_NONE;
	/** How high it has to fly on the way, from start to end. */
	TArray<float> Path;
	/** Something has just brought a flyer down. It gets up again at Until, and until Rest nothing can do that to it again. */
	bool bFalls = false;
	double Until = 0, Rest = 0;
};

struct FSurfer;
struct FBossStrike;
struct FBossWave;

/**
 * Something surfers leave the road for: a decoy, a shrine, the music of the ice cream truck. They run there, stand around it, and walk back to their road.
 * Hand it to ACrowd::Attract() and keep the number it returns. While they are there, everything else works on them as usual.
 */
struct FAttraction
{
	/** After it, a surfer ignores this kind for Rest seconds. Other kinds still work. "Fooled" is for everything that holds them, and shares its rest with Fool(). */
	FName Kind;
	FVector At = FVector::ZeroVector;
	/** For places that move. Asked every step. */
	TFunction<FVector()> Where;
	/** In metres: from how far it pulls them in, and how close they come. */
	float Reach = 30.f, Ring = 4.f;
	/** How many at once, how much faster than usual they run there, how long each one stays once it has arrived, and the longest it may take to get there. */
	int32 Holds = 10;
	float Speed = 1.f, Stay = 4.f, Rest = 12.f, Walk = 15.f;
	/** Car hunters fall for it too. */
	bool bHunters = false;
	/** Off: nobody new comes by itself, only whoever Lure() sends. */
	bool bPulls = true;
	/** Grounded enemies only (skips airborne kites), ignores surfer chains, checks straight walkability, keeps Clip instead of interrupting with Swing when the enemy has Clip. */
	bool bGroundOnly = false, bNoChains = false, bDirectWay = false, bKeepClip = false;
	/** Whose work this is, for the tower's own XP. */
	int32 Tower = INDEX_NONE;
	/** What they do there. With Poke they also hit it now and then. */
	ESurferClip Clip = ESurferClip::Cheer;
	/** Some stand at exactly this distance in cm and do something else there. Below 0 for everybody else. */
	TFunction<float(const FSurfer&)> Own;
	ESurferClip OwnClip = ESurferClip::Cheer;
	/** How they get there, for whoever has that move, and the cm a second it's made for. */
	ESurferClip GoClip = ESurferClip::Run;
	float GoStride = 400.f;
	TFunction<void(FSurfer&)> Falls, Arrives, Poke, Leaves;
	/** When it is over, with everybody who is there. */
	TFunction<void(const TArray<FSurfer*>&)> Ends;
	/** Over by itself after so many seconds. 0 lasts until StopAttracting(). */
	float Seconds = 0.f;

	// Kept by the crowd
	int32 Id = 0, Coming = 0, There = 0;
	double Began = 0, Next = 0;
};

struct FSurfer
{
	// Cache line 0 (64 bytes): everything read by IsFoe, Near/Gather/OnRoad, tower target scoring, and CrowdSpacing::Read.
	FVector Pos = FVector::ZeroVector;
	const FEnemyInfo* Info = nullptr;
	int32 Id = 0;
	float Health = 1.f;
	/** Metres to walk to the tank, whichever way they go. Kept up to date for everybody. */
	float Left = 0.f;
	float Along = 0.f; // metres
	int32 Road = 0;
	/** Which sort of enemy it is. */
	int32 Kind = 0;
	ESurferMood Mood = ESurferMood::Walk;
	bool bDead = false;
	/** Wears a shirt from Tank Topps and is on your team. He holds it, nobody finds it with Near or Gather, and nobody can hurt it. */
	bool bOurs = false;
	/** A boss under the ground. Nobody sees, finds, hurts or stops it, and only its own move brings it back up. */
	bool bUnder = false;
	/** The crest carries a whole landing group. The last stretch is straight, even if the driver turns. */
	bool bInBreaker = false;
	bool bSurfsToCar = false; // own board, as opposed to being swept away by a weapon
	/** Stays with this surfer if the next wave starts before he falls. */
	bool bChestCarrier = false;
	/** Leaves the road once it has come this far along it, and walks to a gate first. No gate means straight to the tank. */
	bool bFree = false;

	// Cache line 1: common movement, status and draw checks.
	float MaxHealth = 1.f, Hits = 1.f;
	/** One of a flood is only this much of a surfer: in health and hits, which have it in them already, and in XP and what ramming him costs the car. */
	float Part = 1.f;
	float Off = 0.f;   // cm to the side
	float WantOff = 0.f;
	float Yaw = 0.f, WasYaw = 0.f, Tilt = 0.f, Spin = 0.f, SpinSpeed = 0.f;
	float Look = 0.f, Size = 1.f;
	int32 Model = 0;
	/** Phone CPU: last LOD bucket drawn into (-1 = culled/unseen, 0..1 = 60 Hz near, 2..3 = 20 Hz far). */
	int8 DrawLod = -1;
	FVector Was = FVector::ZeroVector, Vel = FVector::ZeroVector;
	double StopUntil = 0, StaggerUntil = 0, SlowUntil = 0, SquareSlowUntil = 0;
	float Slow = 0.f, SquareSlow = 0.f;
	bool IsSlowed(double Clock) const { return Clock < SlowUntil || Clock < SquareSlowUntil; }
	float Slowed(double Clock) const { return FMath::Max(Clock < SlowUntil ? Slow : 0.f, Clock < SquareSlowUntil ? SquareSlow : 0.f); }

	float MoodTime = 0.f;
	int32 TankSlot = INDEX_NONE;
	float LeaveAt = 0.f;
	int32 Gate = INDEX_NONE;
	FVector2f StuckAt = FVector2f::ZeroVector;
	float StuckTime = 0.f;
	double EscapeUntil = 0;
	/** Seconds in a row at a place that no way leads away from. See ACrowd::BringBack. */
	float OutOfReach = 0.f;
	/** A boss the whirlpool flushed is safe from the next Royal Flush until then. */
	double FlushRest = 0;
	/** Turned to the car because it came near: how far away it may get before they give up, in m, and when they may turn to it again. 0 while they aren't. */
	float CarLeash = 0.f;
	double CarAgain = 0;
	int32 Tower = INDEX_NONE, CheckedTower = INDEX_NONE;

	double IceRest = 0;
	/** The freezer whose snowmen or Ice Age held them last. */
	int32 IcedBy = INDEX_NONE;
	double AngryUntil = 0, StopRest = 0, FrozenUntil = 0, WetUntil = 0, PushRest = 0, BurnUntil = 0, NextAttack = 0, HeldUntil = 0, RammedUntil = 0;
	float Burn = 0.f, Brittle = 1.f, ShatterShare = 0.f, ShatterRadius = 0.f;
	int32 HeldBy = INDEX_NONE, BurnBy = INDEX_NONE, FrozenBy = INDEX_NONE;
	/** A frozen boss takes this much once, from the first car that rams it. For Absolute Zero, the freezer FrozenBy. */
	float Smash = 0.f;
	// ---- from the car's weapons
	/** While held, whoever holds them sets the position. HotUntil: hopping over burning ground. FlatUntil: pressed flat, drawn by the weapon. */
	double HoldUntil = 0, HotUntil = 0, FlatUntil = 0;
	/** From CrowdTricks.cpp: metres left to run back and how often it did, running the wrong way, taking more damage, hitting less hard, and dizzy with the board going round. */
	float BackLeft = 0.f, Worn = 1.f, LitTaken = 1.f, Weak = 1.f, DizzyDamage = 0.f;
	double WrongUntil = 0, WornUntil = 0, LitUntil = 0, WeakUntil = 0, DizzyUntil = 0, NextBonk = 0;
	int32 Turns = 0, DizzyBy = INDEX_NONE;
	/** Carried off in one piece: nobody jumps out of it. */
	bool bWhole = false;
	/** Its armor is gone. */
	bool bWashed = false;
	/** What of his things this one wears, by bit: 1 the shirt, 2 the captain's gear. After the shirt has shrunk it sits on the head until ShrunkUntil. */
	uint8 Kit = 0;
	double ShrunkUntil = 0;
	/** Which attraction it has fallen for, 0 for none, until when, and whether it has arrived. Kinds it is tired of, and until when. */
	int32 Lure = 0;
	double LureUntil = 0;
	float LureStay = 0.f;
	bool bLureThere = false;
	TArray<TPair<FName, double>> Tired;
	/** Nothing that holds surfers can catch this one again before then. */
	double FooledRest = 0;
	/** What they do while they can't move, and how they go down when the next hit beats them. Num means the usual. */
	/** The last trick of the car that reached them, so each one counts once. */
	int32 TrickUse = -1;
	ESurferClip StopClip = ESurferClip::Hit, HoldClip = ESurferClip::Bubble, EndClip = ESurferClip::Num;
	/** Where that hit throws them, if it has an opinion. */
	FVector Kick = FVector::ZeroVector;
	/** Small things they wear for a moment, by bit: see OnSurfer in CarEffects.h. */
	uint8 Wears = 0;
	/** The flavour of the giant ice pop he is frozen into, 0 to 2. Endless picks it, so two pops side by side differ. */
	uint8 Pop = 0;
	/** Sandwiches and hard hats, by bit: see SmallCrowd in SmallSurprises.h. */
	uint8 Props = 0;
	bool bSwinging = false;
	float SwingTime = 0.f;
	float KiteLands = 0.f; // locked at takeoff so a live F1 edit can't land the same hit twice
	bool bSwingAtCar = false;
	bool bRodeToCar = false;
	/** On a board over the first part of the way, to a place on the way to the tank that was chosen before setting off. Has nothing to do with the car. */
	bool bRidesIn = false;
	bool bCommitted = false, bExtraRider = false;
	uint8 CrestLane = 0;
	FVector2f CrestStart = FVector2f::ZeroVector;
	double GroggyUntil = -1.;
	float WalkShare(double Clock) const { return (1.f - Slowed(Clock)) * (Clock < GroggyUntil ? .5f : 1.f); }
	FVector2f CrestCentre = FVector2f::ZeroVector, CrestSlot = FVector2f::ZeroVector;
	double SoftUntil = -1.;
	FVector2f RideTo = FVector2f::ZeroVector;
	float RideSide = 0.f;
	/** Own-board attacks commit to one crossing. A dodge can take the car out of reach. */
	float RideCrossing = 0.f;
	uint8 RiderSwings = 0;

	ESurferClip Clip = ESurferClip::Run, LastClip = ESurferClip::Run;
	/** Bosses shrug off short stops: whatever they are doing pauses for a blink, and goes on. */
	double StaggerRest = 0;
	float ClipTime = 0.f, LastClipTime = 0.f, ClipBlend = 1.f, ClipRate = 1.f, WasFrame = 0.f;
	/** Only for the picture: how big they are drawn while they stand between the camera and the car, and how long that lasts at least. See SeeCar.h. */
	float ViewSize = 1.f, ViewHold = 0.f;
	float Flash = 0.f;
	/** Until then no other hit turns them white, see FClearFight. */
	double FlashRest = 0;
	/** Phone CPU: cached blob shadow position and opacity for held 20 Hz far surfers so StandInBlobs never flickers. */
	FVector3f HeldBlobPos = FVector3f::ZeroVector;
	float HeldBlobAlpha = 0.f;
	/** How high a flyer hangs right now, in cm. Anything that knocks it down keeps it low until DownUntil. */
	float Lift = 0.f;
	double DownUntil = 0, GoneAt = 0;
	/** How much harder hits land while it is pulled down. */
	float DownTaken = 1.f;
	/** For the pictures between two steps, see FightBeat.h. */
	FSurferGlide Glide;
	FBossState Boss;

	FVector2f Flat() const { return FVector2f(Pos.X, Pos.Y); }
};

/** All surfers. One actor moves, hurts and draws every one of them, so hundreds stay cheap. */
UCLASS()
class ACrowd : public AActor
{
	GENERATED_BODY()

public:
	ACrowd();
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Setup(ARoundGame* InRound, const FRoadMap* InMap);
	/** Builds crowd ISM pools and enemy visual subsystems once (deferred on phone Title startup until play begins). */
	void EnsureArtReady();
	bool bArtReady = false;
	void Clear();
	/** Restores a set of surfers after Clear()/SendHome() and rebuilds AliveCount, IdIndex, Bosses and spatial cells. */
	void RestoreSurfers(TArray<FSurfer>&& Kept);
	/** Live F1 switch: walk only active crowd instance pools per frame instead of all ~471 pools. */
	static inline bool bActivePools = true;
	/** Re-syncs sparse active-pool tracking when CrowdActivePools is toggled live in F1. */
	void SyncActivePools();
	/** Begins active crowd pools (or all pools when bActivePools is off). */
	void BeginCrowdDrawPools(bool bHoldFar = false);
	/** Ends active crowd pools and retires newly dormant ones (or all pools when bActivePools is off). */
	void EndCrowdDrawPools(bool bHoldFar = false);

	FSurfer& Spawn(FName Enemy, int32 Road, float Along, float Off, float HealthScale, float HitScale);
	/** The clock runs in every picture, also when nobody moves in it. */
	void PassTime(float Dt) { Now += Dt; }
	FCrowdWorkers Workers;
	/** Moves everyone. Called by the round, so pausing stops them. Dt may be more than one picture, see FightBeat.h. */
	void Advance(float Dt);
	/** On a glide, after gameplay and before temporary display positions are installed. */
	void PrepareStep();
	void ForgetStep() { SpacingWork = {}; }
	/** Fills the instanced meshes. Runs while paused too, so the camera can fly around. */
	void Draw(float Dt);
	/** Lightweight 120 Hz in-between smoothing: glides active near/mid instance pools without running full Draw(). */
	void GlideBetween(float Share);
	/**
	 * For tests: draws the same crowd the slow way (ACrowd::Draw) and the fast way (CrowdFast.cpp), and shows every pool after each one. The surfers are put back as they were in between,
	 * so both start from the same crowd, and the fast switch is left as it was. Pools are counted in the order of ForEachCrowdPool. See harness/CrowdBothWays.cpp.
	 */
	void DrawBothWays(float Dt, TFunctionRef<void(bool bFast, int32 PoolIndex, const FInstancePool& Pool)> Show);

	// ---- things that happen to surfers. All take an index from Near or Alive.
	float Hurt(FSurfer& S, float Damage, const FDamageFrom& From);
	/** Slides them back. Direction zero means back down the road. */
	void Push(FSurfer& S, float Metres, const FVector2f& Direction, int32 ByTower = INDEX_NONE, bool bForce = false);
	void Stop(FSurfer& S, float Seconds, bool bFrozen, int32 ByTower = INDEX_NONE, bool bForce = false);
	/** Whether a normal stop would work on it right now. */
	/** Snowmen and Ice Ages stop everybody, also those who are still resting from the last stop. With several freezers that never ended. So whoever one freezer held this way is safe from the snowmen and Ice Ages of all the others for a while. The same freezer may always hold them again. */
	bool CanIce(const FSurfer& S, int32 ByTower) const { return S.IcedBy == INDEX_NONE || S.IcedBy == ByTower || Now >= S.IceRest; }
	void Iced(FSurfer& S, float Seconds, int32 ByTower) const;
	bool CanStop(const FSurfer& S) const { return Now >= (S.Info->bBoss ? FMath::Max(S.StaggerRest, S.StopUntil) : S.StopRest); }
	void Chill(FSurfer& S, float Share, float Seconds, int32 ByTower = INDEX_NONE);
	void KnockDown(FSurfer& S, const FVector& Speed);
	/** Somebody has them: a bubble, a tornado, a dog. The holder sets Pos and Yaw until then. False when they can't be held right now. */
	bool Hold(FSurfer& S, float Seconds, ESurferClip Clip, bool bForce = false);
	/** Lets go of them early, with this speed. */
	void LetGo(FSurfer& S, const FVector& Speed, ESurferClip Clip = ESurferClip::Dropped);
	/** Up onto a wave that moves with this speed. */
	void StartRide(FSurfer& S, const FVector2f& Direction, float Seconds);
	void Anger(FSurfer& S);
	/** Back to the very start of its road, near the ship. */
	void BlowToSea(FSurfer& S, float Along);
	/** Where along the road the wind drops this one when it blows Together back at once, over the whole width: 14 metres as always for a few, and a longer stretch the more they are. Never further up than they were. */
	float PlaceAtSea(FSurfer& S, int32 Together);
	/** After a heap: everybody goes a way of their own, and for so many seconds nobody holds them or pushes them together again. */
	void Scatter(FSurfer& S, float Seconds);
	/** The one rule for everything that sends people back: is there room in the 10 metres where this one would come down? Then the place is taken. */
	bool TakeRoom(const FSurfer& S, const FVector2f& To);
	/** So many of these metres back as there is room for, by BackFrom. */
	float RoomBack(const FSurfer& S, float Metres);
	/** Brings a flyer down to the ground for a while. */
	void Ground(FSurfer& S, float Seconds, float Taken = 1.f);
	/** Out of reach for water on the road and for anyone who isn't jumping. */
	bool InAir(const FSurfer& S) const { return S.Info->bFlies && Now >= S.DownUntil; }
	void Celebrate();
	/** Gone without being beaten, so for nobody's XP. */
	void Leave(FSurfer& S, float Seconds);
	/** Clears pending surfer bursts, sandcastles and unhatched eggs when a boss kill ends the wave. */
	void DropPending() { Births.Reset(); Special.ClearCastles(); Fresh.ClearEggs(); }
	/** Forgets the tank, a tower or the car, and goes on from here: along the road, or over the open ground. */
	void BackToRoad(FSurfer& S);
	/** False while a normal surfer stands in for this enemy. */
	bool HasModel(FName Enemy) const { return KindOf(Enemy) > 0; }

	// ---- what towers talk them into, in CrowdTricks.cpp
	/** Where this one would be if it went back so many metres, and how far it still has to go to the tank. */
	FVector2f BackFrom(const FSurfer& S, float Metres) const;
	float LeftToTank(const FSurfer& S) const;
	/** Walks over the open ground instead of along a road. Along doesn't change for these, so never put them somewhere by it. */
	bool IsOffRoad(const FSurfer& S) const { return OnTheWay(S) == ESurferMood::Roam; }
	/** Where somebody who walks freely will be after so many centimetres, around houses and cliffs. For whoever aims ahead. */
	FVector2f Farther(const FSurfer& S, float Far) const;
	/** On the own feet to the tank, on whichever way, and nothing else in mind. */
	static bool IsWalking(const FSurfer& S) { return S.Mood == ESurferMood::Walk || S.Mood == ESurferMood::GoHome || S.Mood == ESurferMood::Roam; }
	/** Lets them go on from wherever they are: over the open ground, or back to the closest bit of their road within so many metres. */
	void WalkOn(FSurfer& S, float Window = 60.f) { if (!IsOffRoad(S)) { S.Along = Nearest(S, Window); MarkRoadDirty(); } SetMood(S, OnTheWay(S)); }
	/** Wherever they land now, they have so many metres more to go. For everybody who is thrown or carried to BackFrom(). */
	void SetBack(FSurfer& S, float Metres) const { S.Tower = INDEX_NONE; if (!IsOffRoad(S)) { S.Along = FMath::Max(S.Along - Metres, 0.f); MarkRoadDirty(); } }
	/** Runs back towards the beach for a while. False if this one can't or won't. */
	bool TurnBack(FSurfer& S, int32 ByTower = INDEX_NONE);
	/** Runs the wrong way for a moment. */
	void WrongWay(FSurfer& S, float Seconds);
	/** Lands on the nose. */
	bool Slip(FSurfer& S, float Seconds, int32 ByTower = INDEX_NONE);
	/** Takes so many times the damage. Doesn't add up with ice or light, the strongest one counts. */
	void Wear(FSurfer& S, float Taken, float Seconds, bool bWash = false);
	/** Only hits with this share of its strength. */
	void Weaken(FSurfer& S, float Share, float Seconds);
	void MakeDizzy(FSurfer& S, float Seconds, float DamagePerSecond, int32 ByTower = INDEX_NONE);
	float Taken(const FSurfer& S) const;
	float Force(const FSurfer& S) const;
	bool IsTricked(const FSurfer& S) const;

	// ---- one rest for everything that holds surfers, so nobody is held forever
	/** False for bosses, for whoever is busy with something else, and during the rest. Kites can be fooled too. */
	bool CanFool(const FSurfer& S) const { return !S.bDead && !S.Info->bBoss && !S.Lure && S.Mood != ESurferMood::Held && Now >= S.FooledRest; }
	/** Call it when you start to hold one, with the longest time it may take, and with 0 when you let go early. The rest starts after that. Below 0 it's the usual one, DecoyRestSeconds. */
	void Fool(FSurfer& S, float Seconds, float Rest = -1.f);

	// ---- things to gather around
	int32 Attract(FAttraction A);
	/** Tells it who is there, and sends them back to their roads. */
	void StopAttracting(int32 Id);
	/** To change its numbers on the way. None once it is over. */
	FAttraction* Attraction(int32 Id) { return Id ? Attractions.FindByPredicate([Id](const FAttraction& A) { return A.Id == Id; }) : nullptr; }
	/** Sends this one, however far away it is. Stay below 0 takes the usual time. */
	bool Lure(FSurfer& S, int32 Id, float Stay = -1.f);
	/** True when every grid step between From and To is walkable (used to skip pulling through houses). */
	bool DirectWalk(const FVector2f& From, const FVector2f& To) const;
	/** Everybody who stands there right now. */
	TArray<FSurfer*> Fans(int32 Id);
	/** A tower is gone and the ones after it moved up one place. Everybody who remembers one by its place catches up. */
	void ForgetTower(int32 Index)
	{
		const auto Fix = [Index](int32& T) { if (T == Index) T = INDEX_NONE; else if (T > Index) --T; };
		for (FSurfer& S : Surfers) { Fix(S.Tower); Fix(S.CheckedTower); Fix(S.HeldBy); Fix(S.BurnBy); Fix(S.FrozenBy); Fix(S.DizzyBy); Fix(S.IcedBy); Fix(S.Boss.Tower); }
		for (FAttraction& A : Attractions) Fix(A.Tower);
		Special.ForgetTower(Index);
		MarkTowersDirty();
	}
	/** Call whenever a tower is built, sold, merged, split, knocked out, repaired, or moves. */
	void MarkTowersDirty() { bTowersDirty = true; }
	/** Call whenever an ECC_WorldStatic collider is added, removed, or toggled during a round. */
	void MarkWorldStaticDirty() { AirClear.Reset(); }
	/** True when at least one living flying surfer exists in the crowd. */
	bool HasFlyers() const { return LiveFlyers > 0; }
	/** Call whenever a surfer's Road or Along changes outside ACrowd::Advance(). */
	void MarkRoadDirty() const { bRoadDirty = true; }
	/** First non-knocked-out tower within 20 m of Road and within 3 m of Along. */
	int32 TowerBeside(int32 Road, float Along) const;
	/** Bosses are bigger than the usual bump: this one checks their whole body against the car. */
	void BossMeetsCar(FSurfer& S);

	// ---- moves for any boss, in BossMoves.cpp. How to use them is in docs/boss-moves.md
	/** Hits the car, if it is on the ground, and standing towers on a strip in front of this boss. True when the car was hit. */
	bool StrikeAhead(FSurfer& S, const FBossStrike& Hit);
	/** A wave rolls off. It moves, hits, sounds and draws itself from here on, also when whoever sent it is gone. */
	void SendWave(const FBossWave& Wave);
	/** So many jump off a boss. Seats are in m from the middle of its feet: to the side, forward, up. When there are more people than seats, the rest follows 0.3 s later. */
	void DropCrew(FSurfer& S, TConstArrayView<FVector> Seats, int32 Many, FName Enemy = "Surfer");
	/** Glides on along the road while it does something else, at this share of its usual speed. Does nothing off the road and close to the tank. */
	void Coast(FSurfer& S, float Dt, float Share = 1.f);
	/** One hit of a boss at a tower. However hard it is, it only takes the share TowerHitMost in rules.csv, if that is there. */
	void HitTower(int32 Index, float Damage);
	/** Does this move right now, whatever it was busy with. False when it can't here, for example with no other road to fly to. */
	bool StartMove(FSurfer& S, EBossAct Move);
	/** The closest living boss of this kind to a place, or none. */
	FSurfer* BossNamed(FName Name, const FVector& To);
	/** What belongs to the moves: waves, the fin, bursting sand, the captain's shadow. Between Begin and End of the props. */
	void DrawMoves(FPropArt& Art);
	/** Sound loops of the bosses and how loud they should be right now. */
	TMap<FName, float> Hums;
	/** Where a hat sits on this one right now, in the space of its model. The scale is how big the hat has to be. False if it has no place for one. */
	bool Hat(const FSurfer& S, FTransform& Out) const;
	/** Whether this one's model knows a move, without anything standing in for it. */
	/** The six basic looks freeze, scream and get dizzy in the face. F1 > Newer enemies. 0 by what happens to them, 1 to 4 gives everybody one face. See art/surfers/faces. */
	static inline bool bFaces = true;
	static inline int32 FaceAll = 0;
	float FaceOf(const FSurfer& S) const;
	/** Flavour of the ice pop: 0 for each surfer's own, or 1 to 3. */
	static inline int32 PopFlavor = 0;
	bool HasIcePop() const { return PopSuits[0][0].Mesh && PopSuits[1][0].Mesh && PopSuits[2][0].Mesh; }
	static bool PopPose(ESurferClip Clip) { return Clip >= ESurferClip::IcePopFreeze && Clip <= ESurferClip::IcePopBump; }
	static int32 FlavorOf(int32 Own) { return PopFlavor > 0 ? (PopFlavor - 1) % 3 : FMath::Abs(Own) % 3; }
	static bool InIcePop(const FSurfer& S) { return S.Clip >= ESurferClip::IcePopFreeze && S.Clip <= ESurferClip::IcePopBump && S.Kind == 0; }
	bool Has(const FSurfer& S, ESurferClip Clip) const { return Kind(S).Clips[(int32)Clip].bReal; }
	/** For the merged towers, from art/big-enemy-moves/moves.json: how big a small snow globe has to be to fit around this one, and how far it stands from a small cone and from Big Phony, in metres. */
	struct FAtTowers { float Globe = 1.f, Cone = 0.f, Phony = 0.f, /** From The Big Hunk while they wrestle. 0 for whoever can't. */ Wrestle = 0.f; };
	const FAtTowers& AtTowers(const FSurfer& S) const { return Kind(S).Towers; }
	/** Where something that belongs to its move sits in the world right now: "Foam" while it is washed, "Globe" on a boss with a souvenir. False at any other moment. */
	bool Wears(const FSurfer& S, FName Thing, FTransform& Out) const;
	/** Exactly this moment of a move, for somebody who is held or a boss who is stopped, so that it fits whoever has got hold of him. Call it every step. bCut is for a new place where the picture stays the same. */
	void Pose(FSurfer& S, ESurferClip Clip, float Time, bool bCut = false);
	/** A boss stops and plays this once. False when it doesn't know the move or is busy with something else. */
	bool Show(FSurfer& S, ESurferClip Clip, int32 ByTower = INDEX_NONE);
	/** Frozen all over. Whoever only hangs on the ice by the tongue still moves. */
	bool Stiff(const FSurfer& S) const { return Now < S.FrozenUntil && !(S.StopClip >= ESurferClip::Lick && S.StopClip <= ESurferClip::LickFree && Has(S, S.StopClip)); }
	/** How icy they look, 0 to 1. */
	float Icy(const FSurfer& S) const;
	const FSurfer* Boss() const
	{
		for (const int32 Idx : Bosses)
		{
			if (Surfers.IsValidIndex(Idx) && !Surfers[Idx].bDead && Surfers[Idx].Info->bBoss) return &Surfers[Idx];
		}
		return nullptr;
	}
	const TArray<int32>& BossIndices() const { return Bosses; }
	/** F1 "What costs speed": skip shadows on 3-LOD enemies past 60 m and on hats/shirts/gear drawn atop shadowed surfers. */
	static inline bool bTrimExtraShadows = true;
	void SyncExtraShadows();
	/** One simple mesh per kind of surfer casts the shadow for all its looks and levels, instead of up to 18 (F1, "Light & shadows"). */
	static inline bool bShadowStandIns = false;
	void SyncShadowStandIns();
	void TrackExtraShadow(UInstancedStaticMeshComponent* Comp) { if (Comp) ExtraShadowPools.Add(Comp); }

	/** Whether a surfer is an enemy that towers, weapons and effects may hit, hold or push. */
	static bool IsFoe(const FSurfer& S) { return !S.bDead && !S.bOurs && !S.bUnder && !S.bInBreaker; }

	template <class F> void Near(const FVector2f& At, float Radius, F&& Do)
	{
		if (Radius < 0.f) return;
		const float R2 = Radius * Radius, R2Pad = (Radius + 1.f) * (Radius + 1.f);
		const auto Visit = [&](int32 i)
		{
			if (Surfers.IsValidIndex(i) && IsFoe(Surfers[i]) && FVector2f::DistSquared(Surfers[i].Flat(), At) <= R2) Do(Surfers[i]);
		};
		const auto Search = [&](const auto& Buckets)
		{
			const int32 X0 = Buckets.Of(At.X - Radius), X1 = Buckets.Of(At.X + Radius), Y0 = Buckets.Of(At.Y - Radius), Y1 = Buckets.Of(At.Y + Radius);
			if ((int64)(X1 - X0 + 1) * (Y1 - Y0 + 1) > Surfers.Num()) return false;
			for (int32 x = X0; x <= X1; ++x)
			{
				const float DX = FMath::Max(x * Buckets.Step - At.X, FMath::Max(At.X - (x + 1) * Buckets.Step, 0.f));
				const float Rem = R2Pad - DX * DX;
				if (Rem < 0.f) continue;
				for (int32 y = Y0; y <= Y1; ++y)
				{
					const float DY = FMath::Max(y * Buckets.Step - At.Y, FMath::Max(At.Y - (y + 1) * Buckets.Step, 0.f));
					if (DY * DY <= Rem) Buckets.In(x, y, Visit);
				}
			}
			return true;
		};
		if (Radius <= 900.f ? Search(Cells) : Search(WideCells)) return;
		// So wide (or so few alive) that asking everyone is quicker than looking into every cell.
		for (int32 i = 0, Count = Surfers.Num(); i < Count && i < Surfers.Num(); ++i)
			if (IsFoe(Surfers[i]) && FVector2f::DistSquared(Surfers[i].Flat(), At) <= R2) Do(Surfers[i]);
	}
	/** The first few that Gather() would find, without looking at the rest. In a thick crowd that's three instead of a hundred. */
	void GatherFirst(const FVector2f& At, float Radius, int32 Most, int32 Except, TArray<FSurfer*, TInlineAllocator<8>>& Out)
	{
		Out.Reset();
		if (Most > 0) AnyNear(At, Radius, [&](const FSurfer& S) { if (S.Id != Except) Out.Add(const_cast<FSurfer*>(&S)); return Out.Num() >= Most; });
	}
	/** Same as Near(), but stops as soon as Match(S) returns true. */
	template <class F> bool AnyNear(const FVector2f& At, float Radius, F&& Match) const
	{
		if (Radius < 0.f) return false;
		const float R2 = Radius * Radius, R2Pad = (Radius + 1.f) * (Radius + 1.f);
		const auto Test = [&](int32 i)
		{
			return Surfers.IsValidIndex(i) && IsFoe(Surfers[i]) && FVector2f::DistSquared(Surfers[i].Flat(), At) <= R2 && Match(Surfers[i]);
		};
		const auto Search = [&](const auto& Buckets, bool& bFound)
		{
			const int32 X0 = Buckets.Of(At.X - Radius), X1 = Buckets.Of(At.X + Radius), Y0 = Buckets.Of(At.Y - Radius), Y1 = Buckets.Of(At.Y + Radius);
			if ((int64)(X1 - X0 + 1) * (Y1 - Y0 + 1) > Surfers.Num()) return false;
			for (int32 x = X0; x <= X1; ++x)
			{
				const float DX = FMath::Max(x * Buckets.Step - At.X, FMath::Max(At.X - (x + 1) * Buckets.Step, 0.f));
				const float Rem = R2Pad - DX * DX;
				if (Rem < 0.f) continue;
				for (int32 y = Y0; y <= Y1; ++y)
				{
					const float DY = FMath::Max(y * Buckets.Step - At.Y, FMath::Max(At.Y - (y + 1) * Buckets.Step, 0.f));
					if (DY * DY <= Rem && Buckets.InUntil(x, y, Test)) { bFound = true; return true; }
				}
			}
			bFound = false;
			return true;
		};
		bool bFound = false;
		if (Radius <= 900.f ? Search(Cells, bFound) : Search(WideCells, bFound)) return bFound;
		for (int32 i = 0, Count = Surfers.Num(); i < Count && i < Surfers.Num(); ++i)
			if (IsFoe(Surfers[i]) && FVector2f::DistSquared(Surfers[i].Flat(), At) <= R2 && Match(Surfers[i])) return true;
		return false;
	}
	/** Same, but gathered first, for actions that move or beat surfers while looping. */
	TArray<FSurfer*> Gather(const FVector2f& At, float Radius);
	/** Same, reusing the caller's list to avoid a heap allocation every step. */
	void Gather(const FVector2f& At, float Radius, TArray<FSurfer*>& Out);
	/** Surfers inside a beam from From along unit Dir of Length and HalfWidth, walking only the 3 m cells the beam touches. */
	void Along(const FVector2f& From, const FVector2f& Dir, float Length, float HalfWidth, TArray<FSurfer*>& Out);
	/** Enemy surfers on Road with Along in [MinAlong, MaxAlong], via lazy 10 m road buckets. */
	template <class F> void OnRoad(int32 Road, float MinAlong, float MaxAlong, F&& Do)
	{
		if (MinAlong > MaxAlong) return;
		if (bRoadDirty) RebuildRoadSurfers();
		RoadSurfers.In(Road, MinAlong, MaxAlong, [&](int32 i)
		{
			if (Surfers.IsValidIndex(i) && IsFoe(Surfers[i]) && Surfers[i].Road == Road && Surfers[i].Along >= MinAlong && Surfers[i].Along <= MaxAlong) Do(Surfers[i]);
		});
	}
	/** O(1) lookup by Id. Skips dead surfers unless bIncludeDead is true. */
	FSurfer* Find(int32 Id, bool bIncludeDead = false)
	{
		if (Id <= 0) return nullptr;
		const int32* At = IdIndex.Find(Id);
		if (!At || !Surfers.IsValidIndex(*At) || Surfers[*At].Id != Id) return nullptr;
		FSurfer& S = Surfers[*At];
		return bIncludeDead || !S.bDead ? &S : nullptr;
	}
	const FSurfer* Find(int32 Id, bool bIncludeDead = false) const { return const_cast<ACrowd*>(this)->Find(Id, bIncludeDead); }

	/** The rubber surfer, the leader, the chain and the tough ones. */
	FNewerEnemies Newer;
	/** The ten with a job of their own, from the beachcomber to the tire roller. */
	FSpecialEnemies Special;
	/** The bosses of the five new maps. */
	FFreshBosses Fresh;
	friend class FFreshBosses;
	friend class FRoundSave;
	TArray<FSurfer> Surfers;
	/** From the F1 menu. */
	/** Whoever roams freely goes around towers and what they stand on. Off: straight through, as before. */
	inline static bool bAroundTowers = true;
	/** The share of basic surfers that leaves the roads, how far around the tank they go in degrees, how long a detour may be, how many share a plan, and how much they weave. */
	inline static float FreeShare = -1.f, Around = 180.f, Detour = 1.7f, Weave = 30.f;
	/** What counts: the number from the F1 menu, or below 0 the one from rules.csv. */
	static float Leaving();
	/** How much likelier the way in on the car's side of the tank is for whoever leaves the road: 0 is not at all, 3 is four times as likely as the far side. */
	inline static float CarSide = -1.f;
	static float GateToCar();
	inline static int32 GroupSize = 8;
	inline static bool bCalmStart = true;
	/** Soft round ground shadow under each boss. Leaves the 700 small surfers alone so virtual shadow maps stay cheap. */
	inline static bool bBossShadows = true;
	/** Its strong middle lies hidden under the boss, so it has to be wider than the boss itself. */
	inline static float BossShadowSize = 1.25f, BossShadowDark = 1.f;
	/** Scales how close big ones have to come to a tower before they turn on it. */
	inline static float AggroScale = 1.f;
	FWalkGrid Grid;
	/** Where somebody of the coming wave would walk, from the landing place to the tank. */
	struct FTrail { int32 Road = 0; float LeaveAt = 0.f; bool bFree = false; TArray<FVector> Points; };
	/** A hundred made-up surfers, spread over the open landing places like in the wave. For showing where a tower is worth it. Worked out again only when something changes. */
	const TArray<FTrail>& Trails(int32 ForWave = 0);
	/** The way somebody came from, for pushing them back. */
	FVector2f Uphill(const FSurfer& S) const;
	inline static float SpeedScale = 1.f;
	/** Everybody hits the car while it is within reach of their own attack, not only those who are after it. How hard, as a share. */
	inline static bool bAllHitCar = true;
	inline static bool bKiteDives = true;
	inline static float KiteWarning = 0.7f;
	inline static float CarHitPower = 1.f;
	/** Geese never run faster than this share of what the car could do on its ground, so nobody who keeps moving gets caught. */
	inline static float GoosePace = 0.85f;
	/** From this speed on, in m/s, a car flattens small surfers in one go, and a crowd crusher like the monster truck shrugs off part of the hits. */
	inline static float FastFrom = 12.f;
	inline static bool bFlattenSmall = true;
	inline static float CrusherHits = 0.5f;
	/** What moving and drawing everyone cost in the last frame, for the speed test. */
	double MoveMs = 0, DrawMs = 0;
	int32 Alive() const { return AliveCount + Births.Num() + Fresh.Pending(); }
	/** The crowd's own seeded dice, for whatever decides something in play. Looks and sound use FMath's. */
	FRandomStream& Luck() { return Dice; }
	/** Later groups wait on the ship while this many are alive. From the F1 menu, and 0 there means the number in rules.csv. */
	static int32 MostAtOnce();
	/** For each road, how many stand in its fullest 10 metres near the landing. */
	void FullestAtLandings(TArray<int32>& Out) const;
	/** How far a push really throws somebody, and which way: never into 10 metres that are full already. 0 if there's no room anywhere on the way. */
	float RoomToSlide(const FSurfer& S, FVector2f& Way, float Metres);
	TMap<FIntPoint, int32> Standing; // who stands or will come to rest in each 10 metres, for TakeRoom
	double StandingAt = -1.;
	/** The last Count who landed on this road take their boards over the first part of the way. */
	int32 ExtraRiders(int32 Road, FName Name, int32 Count) const;
	void RideIn(int32 Road, int32 Count, int32 Extra = 0);
	inline static bool bBreakingWaves = true, bSmallWeapons = true;
	bool BreakingWave(int32 Road, int32 Count);
	void RideBreaker(FSurfer& S, float Dt);
	double NextCrestSound = 0., NextSmallCrest = 0., NextCrestImpact = 0.;
	void RidingIn(FSurfer& S, float Dt);
	FVector2f RideGoal = FVector2f::ZeroVector; // where the last group went, for the ones who land right after it
	double RideGoalUntil = -1.;
	int32 RideGoalLeft = 0;
	inline static int32 MostHere = 0;
	double Clock() const { return Now; }
	float Ground(const FVector2f& At, float FromZ);
	/** Fast visual-only ground height: checks cached Heights, then WalkGrid when near FromZ, falling back to Ground(). */
	float VisualGround(const FVector2f& At, float FromZ);
	/**
	 * For whoever knows the place but not how high it is. Never ask Ground from a height that merely sounds high enough: Ski Lift's roads start 40 m up,
	 * and somebody who asks from below the ground gets put inside the mountain.
	 * RoadGround asks from the height MeasureRoads found there. GroundHere does the same beside a road, and asks from above the walking grid everywhere else.
	 */
	float RoadGround(int32 Road, float Along, float SideCm = 0.f);
	float GroundHere(const FVector2f& At);
	/** After the F1 switch between the round's shared height map and the crowd's own one: the roads as the way that's in use now sees them. */
	void MeasureAgain();

private:
	friend struct FCrowdFast;
	static int32 CellOf(float V) { return FCrowdCells<300>::Of(V); }
	void FillCells();
	void Move(FSurfer& S, float Dt, const FVector2f* PrecomputedAway = nullptr);
	// ---- away from the roads, in CrowdWalk.cpp
	struct FPlan { int32 Left = 0, Gate = INDEX_NONE; double Until = 0; bool bFree = false; float LeaveAt = 0.f; };
	TMap<FString, FPlan> Plans;
	float ShareOf(const FEnemyInfo& Who, int32 Road, int32 ForWave = 0) const;
	void PlanWalk(FSurfer& S);
	int32 PickGate(int32 Road, float LeaveAt, FRandomStream& Luck) const;
	TArray<FTrail> Guesses;
	uint32 GuessedFor = 0;
	void MeasureLeft(FSurfer& S) const;
	FVector2f Heading(FSurfer& S, float Dt);
	/** What surfers chasing the car do once it's gone or they've had enough. */
	void LeaveCar(FSurfer& S);
	void SendRiders();
	double RiderWait = 0.0;
	/** OutOfReachSeconds in the rules table: nobody holds a wave open from a place that no way leads away from. */
	void BringBack();
	double BringBackWait = 0.5;
	void SurfToCar(FSurfer& S, float Dt);
	float SurfSpeed = 0.f, SurfLead = 0.f, SurfBrake = 0.f, SurfLand = 0.f, SurfSeconds = 0.f;
	/** Read once a tick for riders chasing the car. */
	float CarDrawCm = 0.f, CarDrawSeconds = 0.f, CarDrawRest = 0.f, CarDrawPace = 1.f;
	/** The same way, but around towers and what they stand on. */
	FVector2f AroundTowers(const FSurfer& S, const FVector2f& Way) const;
	int32 TowerNear(const FSurfer& S) const;
	void RebuildTowers() const;
	void RebuildRoadSurfers() const;
	/** Back to whatever they were doing before something got in the way. */
	ESurferMood OnTheWay(const FSurfer& S) const { return S.bFree && S.Along >= S.LeaveAt ? ESurferMood::Roam : ESurferMood::GoHome; }
	void MoveFlying(FSurfer& S, float Dt);
	void RestWipeout(const FSurfer& S, FTransform& BodyPose, FTransform& Was) const;
	void Swing(FSurfer& S, float Dt, bool bAtCar);
	void Beat(FSurfer& S, const FDamageFrom& From);
	void SetMood(FSurfer& S, ESurferMood Mood);
	void Play(FSurfer& S, ESurferClip Clip, float Rate = 1.f, bool bRestart = false);
	bool MoveTricked(FSurfer& S, float Dt, float Pace, const FVector2f& Away);
	double& RestOf(FSurfer& S, FName Kind) const;
	void Allure();
	void Unlure(FSurfer& S);
	TArray<FAttraction> Attractions;
	int32 NextAttraction = 1;
	void PickTankSlot(FSurfer& S);
	void LoadClips();
	/** Measures how far from the middle of each road the ground goes on, so nobody walks on air beside a bridge. */
	void MeasureRoads();
	float Room(int32 Road, float Along) const { const TArray<float>& R = Rooms[Road]; return R[FMath::Clamp(FMath::RoundToInt(Along), 0, R.Num() - 1)]; }
	TArray<TArray<float>> Rooms;
	/** How high each road lies, for every metre of it. */
	TArray<TArray<float>> Levels;
	/** The nearest spot on its road. Height counts too, so somebody below a bridge isn't on it. */
	float Nearest(const FSurfer& S, float Window) const;
	int32 PickLook(const FSurfer& Me);
	void Burst(const FSurfer& S);
	bool MoveBoss(FSurfer& S, float Dt);
	void Act(FSurfer& S, EBossAct Next);
	/** The end of a move, whether it ran through or was cut short. Either way the next one has to be waited for. */
	void EndAct(FSurfer& S);
	float BossTakes(FSurfer& S, float Damage, const FDamageFrom& From);
	// ---- in BossMoves.cpp
	/** Where the car is, seen from this boss, in cm. */
	struct FCarSeen { FVector2f To = FVector2f(1e6f, 0.f); float Far = 1e6f; bool bDown = false; };
	FCarSeen SeeCar(const FSurfer& S) const;
	void TurnBoss(FSurfer& S, const FVector2f& To, float DegreesPerSecond, float Dt);
	float SlowedBy(const FSurfer& S) const { return 1.f - S.Slowed(Now); }
	/** The hit at the car, the same for everybody who has one: when it is time for it, and one step of it. */
	bool WantsSmash(const FSurfer& S, const FCarSeen& Car) const;
	void MoveSmash(FSurfer& S, float Dt, float Was, const FCarSeen& Car);
	bool MoveCaptain(FSurfer& S, float Dt, float Was, const FCarSeen& Car);
	bool MoveShark(FSurfer& S, float Dt, float Was, const FCarSeen& Car);
	bool MoveKing(FSurfer& S, float Dt, float Was, const FCarSeen& Car);
	/** Lets a flyer drop. True once it is on the ground. */
	bool Sink(FSurfer& S, float Dt);
	bool FindRoad(FSurfer& S, bool bAnyRoad);
	bool FindWayUp(FSurfer& S);
	void MoveWaves(float Dt);
	void Hum(FName Loop, const FVector& At, float Volume);
	TArray<TSharedPtr<FBossWave>> Waves;
	/** Doors, dives and other wide things need this much ground on both sides of the road, in cm. Bridges have less. */
	static constexpr float LaneRoom = 400.f;
	struct FMovePieces { FPropMemo Fin, Sand, Wake, Shadow; };
	TMap<int32, FMovePieces> Pieces;
	float ClipSeconds(const FSurfer& S, ESurferClip Clip) const;

	struct FClip { float Start = 0, Count = 1, Fps = 24; bool bLoop = true, bReal = false; };
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Meshes;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> ExtraShadowPools;
	/** The beach ball that surfers get stuffed into. It follows the same bones. */
	FInstancePool Suit;
	/** The giant ice pop of Popsicle in its three flavours, near and far. On the same bones too. */
	FInstancePool PopSuits[3][2];
	/** Wet socks, notes and spines from the car's effects, on the same bones as well. */
	FInstancePool WornBits[5];
	/** A sandwich, a bitten one and a hard hat, each in three levels of detail. */
	FInstancePool PropBits[3][3];
	/** Optional Question-2 stand-in pools (lazy-created only when enabled in F1 / SpeedCompare). */
	FInstancePool StandInBlobs;
	FInstancePool StandInCards;
	void EnsureStandInPools();
	void ForEachCrowdPool(TFunctionRef<void(FInstancePool&)> Fn);
	void BindAllCrowdPools();
	TArray<FInstancePool*> ActivePools;
	bool bPoolsBound = false;
	bool bLastHideEmpty = true;
	bool bLastUnregEmpty = false;
	/** Every look is its own set of up to four meshes, from close up to far away. */
	struct FLook { FInstancePool Pools[4]; };
	/** One sort of enemy. All its looks share one skeleton and all clips. */
	struct FKind
	{
		FName Name;
		TArray<FString> LookNames;
		TArray<FLook> Looks;
		FInstancePool Shade; // the simple mesh that only casts shadows, see bShadowStandIns
		FClip Clips[(int32)ESurferClip::Num];
		TArray<FTransform> Hats; // where a hat sits in every frame, for the bosses
		FInstancePool Kit[5]; // Tank Topps's shirt from close up to far away, the captain's gear and the shrunk shirt, on the same bones
		struct FWorn { ESurferClip Clip = ESurferClip::Num; TArray<FTransform> At; };
		TMap<FName, FWorn> Worn; // the same for what they wear during one move
		FAtTowers Towers;
		float Lands = 0.667f; // seconds into the swing when it hits
		float Wide = 1.f;     // how much room it needs, next to a normal surfer
		float Kick = 1.f;     // how far it flies when beaten
		float Lasts = 1.15f;  // seconds before the foam takes it
		float Stride = 0.f;   // m/s at which its feet or wheels keep hold of the ground, if that isn't its usual speed
		float Breaks = 0.f;   // seconds into a boss's end when he changes to his last damage step
		float Stand = 0.f;    // cm it stops farther away from a tower, for a long reach
	};
	TArray<FKind> Kinds;
	int32 KindOf(FName Enemy) const;
	const FKind& Kind(const FSurfer& S) const { return Kinds[S.Kind]; }

	/** The ones about to jump out of a coat. They wait here, because adding someone in the middle of a loop would move the whole list. */
	struct FBirth { FName Enemy; int32 Road; float Along, Health, Hits; FVector At; double When; FVector Speed = FVector::ZeroVector; };
	TArray<FBirth> Births;
	/** The widest one alive, without bosses. Those have their own short list, so one of them doesn't make everybody search far around. */
	float Widest = 1.f;
	TArray<int32> Bosses;
	bool bHasDyingBoss = false;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	const FRoadMap* Map = nullptr;
	FCrowdCells<300> Cells;
	FCrowdCells<1200, 256, 4> WideCells;
	mutable FRoadBuckets RoadSurfers;
	mutable bool bRoadDirty = true;
	TMap<int32, int32> IdIndex;
	mutable TArray<FTowerSnap> TowerSnaps;
	mutable FCrowdCells<2400, 128> TowerCells;
	mutable TArray<TArray<TArray<FRoadTower>>> RoadTowers;
	mutable int32 BuiltForTowers = -1;
	mutable bool bTowersDirty = true;
	FGroundHeights Heights;
	struct FAirBand { float ZLo = 0.f, ZHi = 0.f; uint8 Retries = 0; };
	TMap<FIntPoint, FAirBand> AirClear;
	TSet<int32> TakenSlots;
	UE::Tasks::TTask<FCrowdFast::FSpacing> SpacingWork;
	TArray<FCrowdFast::FSepItem> SepScratch;
	TArray<FVector2f> AwayScratch;
	TArray<uint8> SerialScratch;
	TArray<FCrowdFast::FDrawPrep> DrawScratch;
	TArray<int32> AllureOverScratch;
	TArray<FSurfer*> AllureNearbyScratch, TrickCloseScratch;
	double Now = 0;
	int32 NextId = 1, AliveCount = 0, LiveFlyers = 0, Swinging = 0;
	FRandomStream Dice;
	/** How icy somebody frozen and somebody cold looks in this frame, from FClearFight. */
	float FrozenLook = 1.f, ColdLook = 0.35f;
};
