#pragma once

#include "RaceFeel.h"
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "BuggySim.h"
#include "MapForces.h"
#include "CarModels.h"
#include "DriveCamera.h"
#include "StripFx.h"
#include "PutBack.h"
#include "BuggyPawn.generated.h"

/** The maps' tricks are hooked into the game: docs/map-tricks.md. */
#define WB_MAP_TRICKS 1

class ADriveMap;
class ASea;
class UBoxComponent;
class UCameraComponent;
class UCapsuleComponent;
class UEngineSound;
class UInputAction;
class UInputMappingContext;
class UMaterialInterface;
class UPuffField;
class USkeletalMeshComponent;
class UStaticMeshComponent;
struct FInputActionValue;

/** The player's car: input, camera, tricks, recovery and looks. The driving itself is in BuggySim. */
UCLASS()
class ABuggyPawn : public APawn
{
	GENERATED_BODY()

public:
	ABuggyPawn();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float SimTime) override;
	virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
	virtual void PawnClientRestart() override;

	const FBuggyState& GetState() const { return State; }
	/** Switches to another car from data/cars.csv, on the same spot and at the same speed. */
	void DriveThis(FName Car);
	const FCarModel& Model() const { return *Shape; }
	/** After a switch, so the round can bring health and ramming along. */
	FSimpleMulticastDelegate OnCarChanged;
	FVector CameraSpot() const;
	FTransform CameraPlace() const;
	float CameraFov() const;
	/** How many degrees higher the camera looks than it would, for somebody very tall ahead. */
	float LookUp = 0.f;
	/** Degrees the camera turns aside from where it stands, for a boss at the edge of the picture on a trip. */
	float LookAside = 0.f;
	/** Free look and the crowd camera. The controller tells it what the mouse and the stick do. */
	FDriveCamera View;
	/** Broken cars don't drive. Smokes until it is whole again. */
	void SetWrecked(bool bOn);
	void BackToStart();
	/** Rolls the car to a spot and keeps it there, for the garage. */
	void HoldAt(const FVector& Where) { bHeld = true; HoldSpot = Where; }
	void LetGo() { bHeld = false; }
	/** Nobody sees the road yet, so the keys count from the moment they do. */
	bool bWaits = false;
	/** Neither held in place nor flying. */
	bool IsFree() const { return !bHeld && !Sim.bFly; }
	/** From the giant fan: how much gravity counts in the air, and whether the car flies like a plane right now, this many cm above the ground. */
	void SetAir(float Gravity, bool bFly, float High = 780.f);
	/** A trick that makes the car faster without boost: 1.2 is 20% more top speed and push. 1 is as always. */
	void SetPace(float To) { FScopeLock Lock(&Guard); Sim.Pace = To; }
	/** What the map does to the car, once a frame. See MapForces.h. */
	void SetPlace(const FMapForces& Is);
	/** The same map, felt by another car or with other numbers. In HomeCars.cpp, like SetPlace and SetThrough. */
	void FeelHome();
	/** What the map does to every car, before this one feels its own share of it. */
	const FMapForces& GetMapForces() const { return MapSays; }
	float GetThrough() const { return CornSays; }
	/** Share of the usual gravity that counts in the air on this map. 1 everywhere but on the moon. */
	float MapGravity() const { return Sim.Place.AirGravity; }
	/** Seconds that are left to start a flip in this jump. Below 0 it is too late. */
	float FlipTimeLeft() const { return Sim.LandsIn() - Sim.FlipNeeds(Tuning()); }
	/** Moves the car, its speed and the camera along with it, without a cut. For coming back in on the other side of the moon. */
	void Shift(const FVector& By);
	/** Helps the player steer: this many degrees a second to the right, until it is set again. */
	void SetGuide(float Degrees) { FScopeLock Lock(&Guard); Sim.Guide = FMath::DegreesToRadians(Degrees); }
	/** What the bosses of the new maps do to the car, once a step while they do something. See BossForces.h. */
	void SetBoss(const FBossForces& Is) { FScopeLock Lock(&Guard); Sim.Boss = Is; }
	/** For driving under something: the camera stays below this height for one frame. Call it every frame. */
	void KeepCameraBelow(float Z) { CamCeiling = Z; }
	/** A push straight up, in cm/s on top of what the car has. */
	void Hop(float Speed);
	/** Gives this car its own driving numbers, starting from today's buggy. The player's camera settings stay. */
	void SetTuning(TFunctionRef<void(UBuggyTuning&)> Change);
	/** Back to the shared numbers, which the F1 panel can change while driving. */
	void UseUsualTuning() { FScopeLock Lock(&Guard); Own = nullptr; }
	const UBuggyTuning& Tuning() const;
	/** Bolts a piece of art onto the body, for weapons. The place is in the art's own axes, in cm. */
	void Wear(const TCHAR* Mesh, const FVector& At);
	void ForgetKeys() { Wanted = StillHeld = FBuggyInput(); bBoostOn = bBoostHeld = false; }
	/** Whether somebody is driving right now, or just sitting there. */
	bool IsTouched() const { const FBuggyInput I = GetInput(); return FMath::Abs(I.Throttle) > .1f || FMath::Abs(I.Steer) > .1f || I.bBoost || I.bDrift; }
	/** Who sits behind the wheel, by the name in data/drivers.csv. */
	void SetDriver(FName Name);
	/** Takes the surfboard off the roof and rides on it, up on the heads of the crowd. Only looks: the wheels still drive on the ground. */
	void SetSurfing(bool bOn) { bSurfing = bOn; }
	/** The racks that weapons need to stand on, for the lawnmower and the bumper car. */
	void ShowRacks(const TArray<FString>& Names);
	/** Plain shapes stand in for a car whose model isn't imported yet. */
	bool HasPlainLooks() const;
	/** For a wheelie: the nose goes this many degrees up about the rear axle, smoothly. For a hammer throw: everything is turned this far, at once. Only looks, too. */
	void SetStunt(float InNoseUp, float InTurn) { WantNose = InNoseUp; StuntTurn = InTurn; }
	/** What the last SetStunt() asked for. */
	float StuntNose() const { return WantNose; }
	bool IsStunting() const { return WantNose != 0.f || StuntTurn != 0.f; }
	/** The same wheelie for a car that always does it on boost, so no trick has to know. For one frame, call it every frame. */
	void LiftNose(float Degrees) { Rears = Degrees; }
	static FString DriverFolder(FName Name);
	/** Where weapon parts are bolted on: the body, with its origin on the ground under the car. */
	USceneComponent* GetBody() const;
	/**
	 * Where the drawn car is, for everything that sits on it or comes out of it: a place on the car at rest, in cm from the middle of its hull, goes in, and the place in the world comes out.
	 * The picture leans into turns, does wheelies and stunts, grows in Giant mode and rides on a crowd, and the actor's own transform knows nothing about any of it.
	 * So flames, smoke and riders ask here, never GetActorTransform. The harness test fire_stays_on_the_drawn_car checks it for every vehicle.
	 */
	FTransform Drawn(FName MovingPart = NAME_None) const;
	FVector OnDrawn(const FVector& AtRest) const { return Drawn().TransformPosition(AtRest); }
	FVector DrawnWay(const FVector& AtRest) const { return Drawn().GetRotation().RotateVector(AtRest); }
	/** Weapon places use the art's axes. On the bike the lamps turn with the stem, and the saws ride the hubs without spinning with the tires. */
	FTransform HeadlightBody() const;
	FTransform SawHub(int32 Wheel, float Out, float Spread, float Scale) const;
	static inline bool bSteerLamps = true, bRideHubs = true;
	/** Where a wheel you see touches the ground. A bike has only one in front and one at the back, and a giant car's stand farther out. */
	FVector WheelGround(int32 Wheel) const;
	/** The lowest point of a wheel you see, also in the air and in a wheelie. */
	FVector WheelFoot(int32 Wheel) const;
	/** Is this wheel up in the air in the picture although the car drives on it, as in a wheelie? */
	bool IsWheelUp(int32 Wheel) const { return Wheel < 2 && NoseUp > 6.f; }
	/** For tests: where the jets of flame began in the last picture, and where they went. */
	struct FJetSeen { FVector At = FVector::ZeroVector, Way = FVector::ZeroVector; bool bBurns = false; float Long = 0.f; };
	const FJetSeen& LastJet(int32 i) const { return Jets[i]; }
	static inline bool bShowMyJets = false;
	static inline float BankWidth = .5f;
	/** Makes the world behind a menu soft, from 0 to 1. */
	void SetBlur(float Power);
	/** Rattles the camera, from 0 to 1. */
	/** The speed this car could reach on the ground it is on, without boost, in cm/s. */
	/** What a race adds to the picture, so it feels fast. All off in rounds. */
	FRaceFeel::FNow RaceNow;
	float CouldDrive() const { return Tuning().TopSpeed * State.GroundPace * 100.f; }
	/** The houses the camera looks through right now. */
	TArray<UPrimitiveComponent*> SeenThrough() const;
	void Shake(float Power) { CamKick = FMath::Max(CamKick, FMath::Min(Power, 1.f)); }
	/** Giant mode. Only the looks and the camera grow, so the car still fits everywhere it did before. */
	void SetSize(float To) { WantSize = To; }
	float GetSize() const { return Size; }
	/** The big tank: more seconds of boost, and every reward fills more of it. */
	void SetBoostTank(float ExtraSeconds, float ExtraRefill) { FScopeLock Lock(&Guard); Sim.ExtraBoostSeconds = ExtraSeconds; Sim.BoostGain = 1.f + ExtraRefill; Sim.DriveRefill = Sim.JumpRefill = 0.f; }
	/** Boost without tricks: a share of the tank for each second at good speed, and for each metre of a clean jump. Defence rounds set it after the tank. */
	void SetEasyBoost(float Driving, float Jumping) { FScopeLock Lock(&Guard); Sim.DriveRefill = Driving; Sim.JumpRefill = Jumping; }
	float GetBoostGain() const { FScopeLock Lock(&Guard); return Sim.BoostGain; }
	/** Something thick to drive through, like corn: the share of speed and push it leaves. 1 is nothing in the way. */
	void SetThrough(float Share);
	UEngineSound* GetSound() const { return Sound; }
	/** The round has music and a crowd, so the engine steps back there. */
	float SoundScale = 1.f;
	bool HasDriven() const { return bHasDriven; }
	bool UsingGamepad() const { return bGamepad; }

	/** Fired off a geyser or cannon. Speed in cm/s. */
	void LaunchFrom(const FVector& Speed, const FVector& From);
	/** Puts the car down upright, at rest or already moving. */
	void PlaceAt(const FVector& Where, const FVector& Heading, float Speed = 0.f, bool bCutCamera = true, bool bKeepSteering = false);
	/** Clears per-round/per-race driving, recovery and physics state before starting anew in the same process. */
	void ResetState(bool bForRound = false);
	/** Thrown with this speed in cm/s, without any show. */
	void Toss(const FVector& Speed);
	/** Slows the car by a share, down to a least speed in m/s. For running into things. */
	void Bump(float Keep, float Least);
	/** Back to the last good bit of ground. */
	void Recover(const TCHAR* Why = TEXT("asked"));
	void AddBoost(float Amount);

	// ---- For races
	/** Shoves the car by a change of speed in cm/s and, if asked, spins it out. */
	void Knock(const FVector& Push, float SpinSeconds = 0.f, float Side = 1.f);
	/** Decides where the car goes when it needs putting back. Return false to use the normal way. */
	TFunction<bool(const TCHAR* Why)> OnRecover;
	void SetOthers(const TArray<const AActor*>& Racers);
	/** Waiting for the start: the engine revs, the car stays. */
	bool bHold = false;
	/** What the player, or whoever drives instead, asks for. */
	FBuggyInput GetInput() const
	{
		if (bAutoDrive) return AutoInput;
		FBuggyInput In = Wanted;
		// Old news ends by itself, whatever happened to the controller or to this car.
		if (GFrameCounter > StillHeldAt + 2) return In;
		// It never adds to a stick or another key: those are newer and go first.
		if (FMath::Abs(In.Throttle) < .05f) In.Throttle = StillHeld.Throttle;
		if (FMath::Abs(In.Steer) < .05f) In.Steer = StillHeld.Steer;
		In.bBoost |= StillHeld.bBoost;
		In.bDrift |= StillHeld.bDrift;
		return In;
	}
	/** What actually drives the car after automatic gas and boost toggle. */
	const FBuggyInput& AppliedInput() const { return Used; }
	/** From keys that were held through a page. The controller says it again every frame, see HeldKeys.h. */
	void KeepHolding(const FBuggyInput& In) { StillHeld = In; StillHeldAt = GFrameCounter; }
	UPuffField* GetPuffs() const { return Puffs; }
	/** Shakes the camera, 0 to 1. */
	void Jolt(float Power) { CamKick = FMath::Max(CamKick, Power); }

	/** Lets a test or a replay drive instead of the player. */
	bool bAutoDrive = false;
	FBuggyInput AutoInput;
	/** When true, race AI inputs are latched on the race director's fixed 60 Hz step instead of every render frame. Human input is unaffected. */
	bool bRaceAutoLatch = false;
	bool bPaceAutoHold = false;
	bool bPendingPaceScrape = false;
	FVector PendingPaceScrapeAway = FVector::ZeroVector;
	void LatchAutoInput();
	// ---- For online races, see RaceNet.h
	void StartTape();
	bool LastMoment(struct FCarMoment& Out) const;
	const FBuggyInput& UsedInput() const { return SharedInput; }
	/** A car that only shows itself: somebody else's. It has no physics, camera or sound, and ShowAs says where it is and what it does. */
	static ABuggyPawn* MakeLook(UWorld* World, const FCarModel& Car, FName Who, const FTransform& At);
	void ShowAs(const FTransform& At, const FBuggyState& Does, const UBuggyTuning& Numbers, const FBuggyInput& In, float Dt);
	/** Disable unused overlap checks on buggy components and throttle Driver skeletal anim to 30 Hz (OPT: BuggyClean). */
	static inline bool bCleanBuggy = true;
	/** Metres. A car higher above the ground than this is in a jump, not lying on its roof or side, so it gets no hop. F1, page Driving. */
	static inline float LyingHigh = 2.5f;
	/** A car that is the right way up and moving up or down is in a bounce, and gets no such hop either. F1, page Driving. */
	static inline bool bUprightWaits = true;
	/** Touching something with its body starts the air time anew, so a car that hangs on an edge or rubs along a wall is in no bounce and still gets its hop. */
	static bool InBounce(const FBuggyState& S, double UpZ) { return bUprightWaits && UpZ > 0.7 && S.AirTime > 0.1f && FMath::Abs(S.Velocity.Z) > 30.; }
	/** F1 "Camera": the motorcycle is small, so its camera comes closer. A share of the distance and height the player has set, which stay as they are. */
	static inline float BikeCamera = 0.8f;
	/** What you see when a boost starts: the view opens wider for a moment, the car gets away from the camera, and the flames are long. 0 is without, as until 28 December. Less shake means less of it. F1, page Camera. */
	static inline float KickShown = 1.f;
	/** For measuring: every car's jets burn all the time. -SpeedCompare=BoostJets */
	static inline bool bJetsAlways = false;
	/** One jet of flame out of a pipe, for this one frame. Long is 1 for a buggy without upgrades, seen from 8.4 m. */
	static void Jet(const UObject* Where, const FVector& Pipe, const FVector& Way, float Clock, float Blue, float Long, float Width = 1.f);
	void SyncCleanBuggy();

	DECLARE_MULTICAST_DELEGATE_TwoParams(FOnBuggyLanded, const FBuggyLanding&, float /*Boost earned*/);
	FOnBuggyLanded OnLanded;
	/** The bumper car bounced off something, this fast in m/s. */
	DECLARE_MULTICAST_DELEGATE_OneParam(FOnBuggyBounced, float);
	FOnBuggyBounced OnBounced;
	int32 Recoveries = 0;
	/** How often it went into deep water. The rescue is so quick that nobody else may see it. */
	int32 Dips = 0;
	/** Times the car freed itself with a small hop. */
	int32 TotalHops = 0;
	/** What the car last ran into and what last pushed the camera in, for the tests. */
	FString Touched, CamBlock;
	/** Where and why the car had to be put back, in map coordinates. */
	TArray<FString> Troubles;

private:
	friend class ATrapTest;
	UFUNCTION() void HitBody(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
	void Bind();
	void MapKeys();
	int32 SeenKeys = 0;
	FName DriverNow = "NanaNitro";
	void LoadDriver();
	/** In NewCars.cpp. True when it bounced off instead of sliding along. */
	bool Bounce(const FVector& Away, const AActor* Off);
	double BounceRest = 0.0;
	float WallRumbleAt = -10.f;
	/** The parts that only one of the five newest cars has. Empty for all others. */
	TSharedPtr<struct FNewCarLooks> NewLooks;
	bool bFlopSound = false;
	bool bSurfing = false;
	/** How far the board is under the wheels, from 0 to 1, how long it has been swaying, and how high that lifts the car in cm. */
	float Surfed = 0.f, Swing = 0.f, SurfLift = 0.f;
	float WantNose = 0.f, NoseUp = 0.f, StuntTurn = 0.f, Rears = 0.f;
	bool bBoostHeld = false, bBoostOn = false;
	void ReadInput(float Dt);
	void HandleLanding(const FBuggyLanding& L);
	void WatchForTrouble(float Dt);
	void MoveParts(float Dt);
	void WearShape();
	void Dress();
	friend struct FMenuVehicle;
	bool bPortrait = false;
	FMapForces MapSays;
	float CornSays = 1.f;
	/** Leans everything visible of a bike about the line where it touches the ground. */
	void Pose(USceneComponent* Part, FVector At, FQuat Turn, const FVector& Scale = FVector::OneVector) const;
	void MakeEffects(float Dt);
	void MoveCamera(float Dt);
	/** True for a house: it turns see-through, so it may stand between the camera and the car. */
	bool MayFade(const UPrimitiveComponent* C) const;
	void FadeWalls(float Dt, const FVector& Aim, const FVector& Eye, const FVector& Way);
	void MakeNoise(float Dt);
	void Burst(const FVector& At, EBuggyGround Ground, int32 Count, float Power);
	static FLinearColor GroundColor(EBuggyGround Ground);

	UPROPERTY() TObjectPtr<UBoxComponent> Hull;
	UPROPERTY() TObjectPtr<UCapsuleComponent> Roof;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Board;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Wheels[4];
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Calipers[4];
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Driver;
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<UPuffField> Puffs;
	UPROPERTY() TObjectPtr<UMaterialInterface> ThinPaint;
	/** Dust and smoke: soft clouds instead of solid bits. */
	UPROPERTY() TObjectPtr<UPuffField> Dust;
	UPROPERTY() TObjectPtr<UEngineSound> Sound;
	UPROPERTY() TObjectPtr<ADriveMap> Map;
	UPROPERTY() TObjectPtr<ASea> Sea;
	UPROPERTY() TObjectPtr<UBuggyTuning> Own;

	UPROPERTY() TObjectPtr<UInputMappingContext> Keys;
	UPROPERTY() TObjectPtr<UInputAction> GasAction;
	UPROPERTY() TObjectPtr<UInputAction> SteerAction;
	UPROPERTY() TObjectPtr<UInputAction> BoostAction;
	UPROPERTY() TObjectPtr<UInputAction> DriftAction;
	UPROPERTY() TObjectPtr<UInputAction> ResetAction;
	UPROPERTY() TObjectPtr<UInputAction> HelpAction;

	// Shared with the physics thread
	mutable FCriticalSection Guard;
	friend struct FRaceMoment;
	friend struct FBuggyMoment;
	friend class ARaceRival;
	TSharedPtr<struct FRaceTape> Tape;
	FBuggySim Sim;
	FBuggyInput SharedInput;
	bool bReady = false;

	FBuggyState State;
	FBuggyInput StillHeld; uint64 StillHeldAt = 0;
	FBuggyInput Wanted, Used; // what the player asks for, and what the car gets after automatic gas, holding and so on
	bool bHasDriven = false, bWrecked = false, bHeld = false;
	FVector HoldSpot = FVector::ZeroVector;
	float SmokeDebt = 0.f;
	bool bGamepad = false;

	struct FSafeSpot { FVector Where; FVector Heading; double Time; };
	TArray<FSafeSpot> Safe;
	/** For a car that was stuck: changes Spot, the last good spot, into the nearest one that has open ground ahead, when something stands before it. */
	bool OpenGround(FSafeSpot& Spot);
	/** Where it was put back from for being stuck, so the next time at the same place it lands farther away. */
	PutBack::FTroubles Caught;
	PutBack::FNowhere GotNowhere;
	/** Whether its hops get it anywhere when it lies around. */ PutBack::FWedged Wedged;
	float SafeTimer = 0.f, StuckTime = 0.f, LyingTime = 0.f, HardTime = 0.f, HopRest = 0.f;
	double LastRecovery = -100.0;
	int32 Hops = 0;

	const FCarModel* Shape = nullptr;
	struct FPart { UStaticMeshComponent* Mesh; FCarPart Is; };
	TArray<FPart> Parts;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> PartMeshes; // keeps them alive
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Worn;
	float FullGas = 0.f; // seconds of it, for the pops when you let go
	bool bBoostWas = false;
	/** For the engine that steps back at steady speed: the last speed in m/s, how fast it changes, and how steady it is, 0 to 1. */
	float NoiseSpeed = 0.f, NoisePush = 0.f, NoiseSteady = 0.f;
	float BikeLean = 0.f, WeightUp = 0.f, WeightSpeed = 0.f, JawOpen = 0.f, JawSpeed = 0.f, FlapOpen = 0.f;
	float WheelTurn[4] = {};
	FJetSeen Jets[FCarModel::MaxJets];
	/** How much of each jet has room before the ground. */
	float JetRoom[FCarModel::MaxJets] = { 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f };
	float RoomForJet(const FJetSeen& J, float Far) const;
	/** How much of a boost's kick is left on the picture, 1 to 0, and seconds since the last boost. */
	float BoostKick = 0.f, KickLeft = 0.f, BoostRest = 9.f;
	void AdvanceKick(float Dt);
	float DustDebt = 0.f, FlameDebt = 0.f, Size = 1.f, WantSize = 1.f;
	bool bWasWet = false;
	FWheelStrips WheelStrips;

	FVector CamDir = FVector::ForwardVector;
	FVector CamFocus = FVector::ZeroVector;
	float CamAir = 0.f, CamSlope = 0.f, CamBack = 0.f, CamPull = 1.f, CamKick = 0.f, CamLift = 0.f;
	double CamClock = 0.0;
	bool bCutCamera = true;
	/** The way the car goes, for looking straight back. */
	FVector CamBehind = FVector::ForwardVector;
	/** The last step of every driving camera: below bridges, the shake, and the width. */
	void PlaceCamera(float Dt, FVector Eye, const FVector& ViewDir, const FVector& Look);
	float CamCeiling = 1e9f, CamDuck = 0.f;
	TArray<const AActor*> RacersNearby;
	struct FThinWall { TWeakObjectPtr<UStaticMeshComponent> Is; float Seen = 1.f, Hold = 0.f; };
	TArray<FThinWall> Thin;
	TSet<UStaticMeshComponent*> FadeInTheWay;
};
