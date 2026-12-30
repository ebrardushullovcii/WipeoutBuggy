#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstancePool.h"
#include "MapForces.h"
#include "MapKeep.h"
#include "MapTables.h"
#include "PropArt.h"
#include "Subsystems/WorldSubsystem.h"
#include "MapTrick.generated.h"

class ABuggyPawn;
class ACrowd;
class FWalkGrid;
class AMapTricks;
class ARoundGame;
class FTunePage;
class UStaticMesh;
class UStaticMeshComponent;
class UTunePanel;
struct FSurfer;

/** Plain shapes of the engine, in cm around their middle. They stand in until a map's own pieces are there. */
enum class EToyShape : uint8 { Cube, Cylinder, Cone, Sphere, Num };

/** A line on the minimap, in the game's own axes and in cm. */
struct FMapLine
{
	TArray<FVector2f> Points;
	FLinearColor Color;
	float Width = 3.f;
};

/**
 * What only one map has: the ship leans, the corn lies flat, belts run, the moon pulls less, snow comes down.
 * The guide is docs/map-tricks.md. Every map has at most one trick, and only while a round is on. The rest of the game asks the functions at the top.
 * On a map without a trick they all give back what they got, so nothing changes there.
 */
class FMapTrick
{
public:
	virtual ~FMapTrick() = default;

	// ---- what the rest of the game asks. Always safe to call.
	/** The trick of the map that is open, or null. */
	static FMapTrick* Get() { return Live; }
	/** Share of the usual gravity for surfers who fly. */
	static float Falls() { return Live ? Live->SurferGravity : 1.f; }
	/** How many times their usual pace somebody walks. */
	static float PaceFor(const FSurfer& S) { return Live ? Live->Pace(S) : 1.f; }
	/** Which way somebody off the roads walks, given the way they had in mind. */
	static FVector2f WayFor(FSurfer& S, const FVector2f& Wants) { return Live ? Live->Way(S, Wants) : Wants; }
	/** After somebody's own step. */
	static void AfterMove(FSurfer& S, float Dt) { if (Live) Live->Moved(S, Dt); }
	/** Only looks: so many cm above where they are. */
	static float LiftFor(const FSurfer& S, double Clock) { return Live ? Live->Lift(S, Clock) : 0.f; }
	/** Loose things that lie on the ground: XP and chests. Moves them along the ground and returns how much higher or lower they lie now, in cm. */
	static float Carry(FVector& At, const FWalkGrid& Grid, float Dt);
	/** A boss's own piece, such as the sand that the shark rider throws up. True if the map shows one of its own there, so the usual one stays away. Id tells one boss from another. */
	static bool ShowsInstead(FName Piece, const FTransform& At, FName Clip, float Time, int32 Id) { return Live && Live->Instead(Piece, At, Clip, Time, Id); }
	/** Metres the camera goes farther back on a long flight. */
	static float BackFor() { return Live ? Live->Back() : 0.f; }
	/** Why nobody may build here, short and ready for the screen, or null. */
	static const TCHAR* NoBuildFor(const FVector2f& At, FName Type, float Yaw, bool bMerged = false) { return Live ? Live->NoBuild(At, Type, Yaw, bMerged) : nullptr; }
	/** Degrees the picture leans for a camera that looks this way. */
	static float RollFor(const FVector& Look) { return Live ? Live->Roll(Look) : RaceLeans * float(Look.GetSafeNormal2D().X); }
	/** Degrees the picture leans in a race through a leaning ship, see RaceLean.h. A race has no map trick. */
	static inline float RaceLeans = 0.f;

	/** Hazards the car's collision queries cannot see when looking for open ground. Positions and radius in cm. */
	virtual bool CanPutBack(const FVector& At, float Radius) const { return true; }

	// ---- what a map fills in
	/** Once, when the level opens. The round and its crowd are there. */
	virtual void Begin() {}
	/** At the start of every round. */
	virtual void NewRound() {}
	/** A wave begins, or the round was picked up in it. */
	virtual void NewWave(int32 Wave) {}
	/** Once a frame while the round runs, with the seconds on its clock. */
	virtual void Step(float Dt) {}
	/** Once a frame, also in a pause. */
	virtual void Draw() {}
	/** The big event of the map. Soon: everybody can see it coming. Past: it was here before this round was picked up. */
	virtual void EventSoon() {}
	virtual void EventBegins() {}
	virtual void EventStep(float Dt) {}
	virtual void EventEnds() {}
	virtual void EventPast() {}
	/**
	 * What a round that is picked up later needs from the map, and that NewRound(), NewWave() and the event's clock don't bring back:
	 * the running event's own things, and what still lies around between waves. One list for both ways, see MapKeep.h.
	 * A save from before the map kept a thing leaves that thing as it is. The map's dice are kept for it.
	 */
	virtual void Keep(FMapKeep& K) {}
	/** The round was picked up while the big event runs, before Keep() reads. A map sets its stage here like in EventBegins(), without the noise and without paying again. */
	virtual void EventResumes() {}
	/** After Keep() read, or after a save that had nothing from the map. For what follows from the things that were read. */
	virtual void Restored() {}

	virtual float Pace(const FSurfer& S) { return 1.f; }
	virtual FVector2f Way(FSurfer& S, const FVector2f& Wants) { return Wants; }
	virtual void Moved(FSurfer& S, float Dt) {}
	/** Before a beaten boss or held surfer changes pose. Leaving the map is a separate path. */
	virtual void Beaten(const FSurfer& S) {}
	virtual float Lift(const FSurfer& S, double Clock) { return 0.f; }
	/** How far something loose that lies here slides in this step, in cm. */
	virtual FVector2f Slide(const FVector2f& At, float Dt) { return FVector2f::ZeroVector; }
	virtual float Roll(const FVector& Look) { return 0.f; }
	virtual float Back() const { return 0.f; }
	virtual const TCHAR* NoBuild(const FVector2f& At, FName Type, float Yaw, bool bMerged) const { return nullptr; }
	/** Something heavy went or blew over the ground from one place to the other, Half cm to each side: Big Brenda's wings, for example. */
	virtual void Flatten(const FVector2f& From, const FVector2f& To, float Half) {}
	/** Called before or after this frame's Draw(), so keep it for the next one. */
	virtual bool Instead(FName Piece, const FTransform& At, FName Clip, float Time, int32 Id) { return false; }
	/** What the minimap shows below everybody else. */
	virtual void Lines(TArray<FMapLine>& Out) {}

	/** What the car feels. Handed over once a frame. */
	FMapForces Car;
	float SurferGravity = 1.f;

protected:
	friend class AMapTricks;
	ARoundGame& Round() const;
	ACrowd& Crowd() const;
	/** The player's car, or null. */
	ABuggyPawn* Buggy() const;
	/** The ground's height at a place on the walking grid, in cm. */
	float High(const FVector2f& At) const;
	FVector OnGround(const FVector2f& At, float Up = 0.f) const { return FVector(At.X, At.Y, High(At) + Up); }
	/** How steep the ground is there: how much it rises per cm along X and Y. */
	FVector2f Slope(const FVector2f& At) const;
	/** Free ground, not under a tower or at the tank. */
	bool IsFree(const FVector2f& At, float FromTank = 3000.f) const;
	/** Something loose slides on: pulled sideways (cm/s2) and downhill, held back by rubbing (a share of its weight) and by the air (a share per second). It bounces off whatever nobody can walk on. */
	void SlideOn(FVector2f& At, FVector2f& Vel, const FVector2f& Pull, float Rub, float Air, float Dt) const;
	/** Moves somebody along the ground, unless there's something in the way. */
	bool Shove(FSurfer& S, const FVector2f& By) const;
	/** Somebody on foot who can be pushed around: no boss, not in the air, not held. */
	bool IsLight(const FSurfer& S) const;
	/** Chests from a big event, on the ground around a place. */
	void Chests(const FVector2f& At, int32 Count, float Ring, bool bGold = false);
	void Put(EToyShape Shape, const FVector& Middle, const FVector& Size, const FLinearColor& Color, const FQuat& Turn = FQuat::Identity, float Glow = 0.f, TOptional<bool> bShadow = {});
	/** The map's own models, from Content/Data/pieces-<Map>.json. Put them from Draw(). docs/map-pieces.md says how a map gets some. */
	FPropArt& Art() const;
	/** The model is there and the map's F1 page doesn't ask for plain shapes. */
	bool Shows(FName Piece) const;
	/** Something invisible that stops only cars, and that they can drive on. Size in cm. It moves with SetWorldLocationAndRotation. */
	UStaticMeshComponent* Wall(EToyShape Shape, const FVector& Size);
	/** The same in the shape of a mesh, in its own size. What stops cars are the mesh's own collision settings. */
	UStaticMeshComponent* Wall(UStaticMesh* Mesh);
	/** Puts a wall somewhere, or away. Moving walls shove the car. */
	static void Place(UStaticMeshComponent* Solid, const FTransform& At, bool bThere);
	/** Seconds on the round's clock. */
	double Now() const;
	bool IsEventOn() const;
	/** 0 when the big event begins, 1 when its time is up. */
	float EventShare() const;
	float EventSeconds() const;

	AMapTricks* Home = nullptr;
	FRandomStream Dice;

private:
	static inline FMapTrick* Live = nullptr;
};

/** Registers a map's trick: static FMapTrickMaker Maker(TEXT("Moon"), [] { return MakeUnique<FMoonTrick>(); }); */
struct FMapTrickMaker
{
	FMapTrickMaker(const TCHAR* InMap, TFunction<TUniquePtr<FMapTrick>()> InMake) : Map(InMap), Make(MoveTemp(InMake)) { All().Add(this); }
	static TArray<FMapTrickMaker*>& All() { static TArray<FMapTrickMaker*> List; return List; }
	const TCHAR* Map;
	TFunction<TUniquePtr<FMapTrick>()> Make;
};

/** Runs the trick of the map that is open, and its big event. Only there on maps that have one. */
UCLASS()
class AMapTricks : public AActor
{
	GENERATED_BODY()

public:
	AMapTricks();
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** Null on maps without a trick. */
	static AMapTricks* Get(const UWorld* World);
	static bool IsOn(const UWorld* World, const TCHAR* Map);

	/** From the F1 menu. */
	void StartEvent() { Clock.StartNow(); }
	/** For the round's save: the map's dice and what its trick names in Keep(). Empty before the trick has begun. */
	TSharedRef<FJsonObject> Kept(const TMap<int32, int32>* Who = nullptr);
	/** A saved round was put back, between two waves. Own is what Kept() gave then, or nothing for a save from before maps kept anything. */
	static void PickedUp(ARoundGame& InRound, const TSharedPtr<FJsonObject>& Own, const TArray<int32>& Ids = {});
	bool EventByHand() const { return bByHand; }
	FString EventText() const;
	/** The first and the last lines of every map's page: start the event now, and in which wave it comes by itself. */
	static void EventLines(FTunePage& P, UTunePanel& Panel, const TCHAR* Map);
	static void WaveLines(FTunePage& P, const TCHAR* Map);
	/** Runs What with the map's trick, if that is the one that is open. For lines that do something. */
	template <class T> static TFunction<void()> Do(UTunePanel* Panel, TFunction<void(T&)> What);
	static FMapTrick* On(UTunePanel* Panel);

	/** F1 "What costs speed": 0 all shapes cast shadows, 1 big 3D shapes only (default), 2 no trick shadows. */
	static inline int32 ShadowMode = 1;

	/** F1, on the map's own page: the map's own models, or the plain shapes that stood in for them. */
	bool bModels = true;
	static inline TSet<FName> PlainMaps;

	/** Keeps a component alive that a trick made itself. */
	void Keep(UInstancedStaticMeshComponent* Mesh) { Meshes.Add(Mesh); }

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	FMapEventClock Clock;
	const FMapEventPlan* Plan = nullptr;

private:
	friend class FMapTrick;
	friend class FRoundSave;
	friend class UMapTrickStarter;
	void Open(FName Map);
	void Run(float Dt);
	void HandOver();
	void ApplyRestored(ARoundGame& InRound, double Now, const TSharedPtr<FJsonObject>& Own, const TMap<int32, int32>* Who = nullptr);
	void KeepAll(FMapKeep& K);
	void KeepClock(FMapKeep& K);
	void PickUp(ARoundGame& InRound);

	TUniquePtr<FMapTrick> Trick;
	FName MapName;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Walls;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Meshes;
	FInstancePool Shapes[(int32)EToyShape::Num];
	FInstancePool PlainShapes[(int32)EToyShape::Num];
	FPropArt Pieces;
	int32 Serial = -1, SeenWave = -1;
	double Seen = -1.;
	bool bBegun = false, bFought = false, bByHand = false;
	/** What the save that was put back last had from the map. A moment sets the event's clock after that and reads it once more. */
	TSharedPtr<FJsonObject> LastKept;
	/** The round that LastKept belongs to, while its map hasn't read it yet. */
	int32 KeptFor = -1;
	bool bKeptWaits = false;
	TMap<int32, int32> KeptIds;
};

template <class T> TFunction<void()> AMapTricks::Do(UTunePanel* Panel, TFunction<void(T&)> What)
{
	return [Panel, What] { if (FMapTrick* Is = On(Panel)) What(static_cast<T&>(*Is)); };
}

/** Puts AMapTricks into every level whose map has a trick. */
UCLASS()
class UMapTrickStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
