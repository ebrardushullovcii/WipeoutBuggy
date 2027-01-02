#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RaceBrain.h"
#include "RaceBonuses.h"
#include "CornField.h"
#include "RaceCorn.h"
#include "RaceSetup.h"
#include "RaceDirector.generated.h"

/** The finish can move, and a race can end without you: art/race-airport/game/plane.patch. */
#define WB_RACE_PLANE 1

class FJsonObject;
class UInstancedStaticMeshComponent;
class UPuffField;
class URaceSound;
class USkeletalMeshComponent;
class UStaticMeshComponent;
struct FBuggyLanding;

enum class ERacePhase : uint8 { Count, Race, Done };

/** A line in the list of points on the right. */
struct FRaceFeed { FString Text; FString Worth; float Age = 0.f; FName Key; int32 Count = 1; };

/** An arrow at the edge of the screen: something is about to happen to you. */
struct FRaceWarning
{
	float Angle = 0.f; // around the car, 0 ahead, 90 right
	ERaceItem Item = ERaceItem::None;
	int32 Racer = -1;
	bool bRed = true;
	FString Tag;
	FVector At = FVector::ZeroVector;
	int32 Source = -1;
};

struct FRaceResultLine { FString Text; int32 Points = 0; FString Plain; };

/** Balloons, bananas, waves and gulls that are out in the world. */
struct FRaceThing
{
	/** The same in every game of an online race. */
	int32 Id = 0;
	ERaceItem Kind = ERaceItem::None;
	int32 Owner = -1, Target = -1, Victims = 0, Stage = 0, Cut = -1;
	FVector From = FVector::ZeroVector, To = FVector::ZeroVector, Pos = FVector::ZeroVector;
	float Age = 0.f, Life = 1.f, S = 0.f, U = 0.f;
	TSet<int32> Hit;
	/** A gull: their game has said what it got, which happens once. */
	bool bLooted = false;
	USceneComponent* Look = nullptr;
};

struct FRaceBridge
{
	enum class EStage : uint8 { Ready, Creak, Fall, Gone } Stage = EStage::Ready;
	float Time = 0.f;
	int32 By = -1, Victims = 0;
	bool bEscaped = false;
	TSet<int32> Hit;
	FTransform Home;
};

/** Runs the race: who is where, what they carry, what hits whom, and when it is over. */
UCLASS()
class ARaceDirector : public AActor
{
	GENERATED_BODY()

public:
	ARaceDirector();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	/** Puts everyone back on the grid and starts the lights. Takes no loading. */
	void Restart();
	/** For trying things out: everyone is on the move around this station already. */
	void StartFrom(float S);
	/** The same, with the player on a shortcut, so many metres after its fork. Without a shortcut it's the station closest to Near. */
	void StartOnCut(int32 Cut, float CutS, const FVector& Near);
	/** The player picked up something hidden: confetti, and the sound that climbs with every one. */
	void CheerFind(const FVector& At, bool bLast);
	void GiveItem(ERaceItem Item);
	void WipeOutPlayer();
	/** Goes up with every start, so others notice a new one. */
	int32 GetRuns() const { return Runs; }
	/** Big words on the left of the screen, with a smaller line below. */
	void Shout(const FString& Words, const FString& Sub, bool bLong = false) { Call = Words; CallSub = Sub; CallAge = 0.f; if (bLong) LongCall = Words; }
	/** The finish left without the player: they get their place and the pay for taking part, but no time. */
	void EndMissed() { if (Phase == ERacePhase::Race) { bMissed = true; EndRace(); } }
	bool IsMissed() const { return bMissed; }
	/** The station where this racer has finished. The end of the course, unless Flight 10 rolls. */
	float LineFor(const FRacer& X) const;
	/** One rival goes for the player right now. Returns false if nobody is close enough. */
	bool SendRival(EHuntMove Move) { return Phase == ERacePhase::Race && Hunt.Send(Racers, *Track, PlayerId, Move); }
	const FRaceHunt& GetHunt() const { return Hunt; }
	/** The car's numbers have changed: it takes them at once. */
	void TuneAgain();
	/** How much of all garage upgrades the player's car has in this race, 0 to 1. */
	float Upgraded() const;
	/** The player is about to reach the finish. Nobody attacks or throws anything then, because there's no time left to make up for it. */
	bool IsLastPeace() const { return PlayerId >= 0 && Racers[PlayerId].Spot.S > Track->Length - Hunt.PeaceMetres(); }
	/** From the F1 menu, all as shares of normal. */
	static inline bool bBoxesAboveRoofs = true;
	static inline float RivalSpeed = 1.f, RivalFight = 1.f, RivalMistakes = 1.f, BoxWait = 1.f;
	/** Backing out of trouble and when the rescue steps in, also in the F1 menu. */
	static inline bool bRivalBackOut = true;
	static inline float BackOutSeconds = 0.7f, StuckSeconds = 3.f;
	/** A rival that was put back passes through everyone for a moment, and for as long as another car is still inside it. Off: only for the moment, as before 30 December. */
	static inline bool bGhostWaits = true;
	/** A car has made way when it is this many metres on, by itself: from the spot in any direction, and along the road. Faster than this many metres a second it is under way. */
	static inline float StuckRoom = 3.f;
	/** F1: a race is over after this long, whoever is where. */
	static inline float MostSeconds = 400.f;
	static inline int32 RivalCount = 7;
	/** Off for tests: nobody slows down for anything. */
	static inline bool bBrakes = true;
	static inline bool bEndlessHealth = false, bDropBridges = true;
	/** Pays garage points for ramming and dropping things on rivals, up to a limit. */
	int32 StyleMost() const;
	/** Test races leave the garage and the records alone. A trip through the menus is the one test that plays for real, with a folder of its own. */
	bool IsTest() const { return bFromMoment || ((bBot || bBenched) && !FParse::Param(FCommandLine::Get(), TEXT("RaceTrip"))); }
	bool FromMoment() const { return bFromMoment; }

	// ---- For the drivers
	const ARaceTrack* GetTrack() const { return Track; }
	const TArray<FRacer>& GetRacers() const { return Racers; }
	/** Seconds since GO. Negative during the countdown. */
	float GetClock() const { return Clock; }
	int32 BoxAhead(float From, float To, float Lane, float& OutS) const;
	float BoxLane(int32 Box) const { return Boxes[Box].U; }
	int32 PlateAhead(float S, float Reach) const;
	/** The plates take turns: right, left, right. */
	float PlateLane(int32 Bridge) const { return Bridge % 2 ? -4.2f : 4.2f; }
	/** Who sits in the player's car. */
	FName GetDriver() const { return Driver; }
	/** When Kevin drives, which other driver's race bonus he drew for this race. */
	FName GetRacePick() const { return RacePick; }
	/** Switches who sits in the player's car and re-applies their race bonus right away. */
	void SetDriver(FName Who);
	/** What the tables say about this course: name, texts, places. */
	const FRaceTrackRow& Course() const;
	int32 CountBehind(const FRacer& Me, float Near, float Far, bool& bPlayer) const;
	/** The lane to dodge into if a banana lies ahead, or 0. */
	float BananaAhead(const FRacer& Me, float Near, float Far) const;
	bool WorthUsing(const FRacer& Me) const;
	/** Rivals don't open a way through standing corn: when they did, the player won 20 points fewer races (docs/balance.md). Always true where a shortcut has no corn. */
	bool IsOpen(int32 Cut) const { return Lanes.Open(Field.Lanes, Cut) >= RaceCorn.Share; }

	// ---- For the screen
	ERacePhase GetPhase() const { return Phase; }
	/** Makes one of each item and a seagull, hidden, so that nothing about the first one is new in the middle of the driving. Needs their files. */
	void ReadyItems();
	const FRacer* GetPlayer() const { return PlayerId >= 0 ? &Racers[PlayerId] : nullptr; }
	/** Garage points from stylish hits so far. */
	int32 GetScore() const { return Score; }
	float GetPlaceAge() const { return PlaceAge; }
	float GetHurtAge() const { return HurtAge; }
	float GetItemAge() const { return UsedAge; }
	const TArray<int32>& GetFinal() const { return Final; }
	float GetBest() const { return BestTime; }
	/** The best time on any course, 0 when there is none. For the menus. */
	static float BestOn(FName Course);
	static bool WriteBest(FName Course, float SecondsTaken);
	bool IsNewBest() const { return bNewBest; }
	/** Did the last race count, or had F1 changed something? */
	bool DidCount() const { return bCounted; }
	float GetScoreAge() const { return ScoreAge; }
	const TArray<FRaceFeed>& GetFeed() const { return Feed; }
	const TArray<FRaceWarning>& GetWarnings() const { return Warnings; }
	const FString& GetCall() const { return Call; }
	const FString& GetCallSub() const { return CallSub; }
	float GetCallAge() const { return CallAge; }
	/** How long the big words stay, in seconds. Something you unlocked takes longer to read than a hit. */
	float GetCallStay() const { return !LongCall.IsEmpty() && Call == LongCall ? 6.f : 1.9f; }
	/** Screen wipe while the player is being put back, 0 to 1. */
	float GetWipe() const { return Wipe; }
	bool IsWrongWay() const { return WrongWay > 1.1f; }
	/** Most races have none. */
	bool HasCorn() const { return Field.IsThere(); }
	bool CornStands(const FVector& At) const { return Field.IsStanding(FVector2f(At.X, At.Y)); }
	/** From the F1 menu: every shortcut is flat, or all corn stands again. */
	void OpenShortcuts();
	void StandCornUp();
	bool HasCornTracks() const { return CornTracks != nullptr; }
	int32 ShowCornTracks();
	bool BridgeUp(int32 i) const { return Bridges[i].Stage == FRaceBridge::EStage::Ready; }
	/** Everyone in finishing order. Those still driving are ranked by where they are. */
	TArray<int32> GetOrder() const;
	const TArray<FRaceResultLine>& GetResultLines() const { return ResultLines; }
	int32 GetGaragePoints() const { return GaragePoints; }
	float GetDoneAge() const { return DoneAge; }
	void UseItem(FRacer& R);

	/** The player's car is driven by a brain: 0 nobody, or how human it is. Set by the test. */
	void SetBot(const FRaceRivalRow* Who, float Human);
	/** For tests: the simulated player brakes and stands still for as long as this is on. */
	bool bBotStands = false;
	/** For films: the test driver keeps the boost button down. */
	bool bBotBoosts = false;
	/** For tests: the simulated player gets this car from the garage, 0 brand new or 2 fully upgraded. None for the usual one. */
	FName TestCar;
	int32 TestStage = 0;
	/** For tests: what somebody owns who has spent this many garage points, always on the cheapest upgrade. Below 0 is the stage above. */
	int32 TestPoints = -1;
	/** For tests: the simulated player gets this driver's race bonus. None for the usual one. */
	FName TestDriver;
	/** Leaves the player out, for races between rivals only. */
	void BenchPlayer();
	int32 Seed = 0;

	// ---- a race with rules of its own, in RaceClubDirector.cpp
	/** What this race is. Without one it's the plain race of its course. Before BeginPlay. */
	void Give(const FRaceSetup& To);
	const FRaceSetup* GetSetup() const { return bSetup ? &Setup : nullptr; }
	/** Seconds until whoever is last has to go, below 0 if that doesn't happen here. */
	float GetNextOut() const;
	/** This race has been written down at the club, so driving it again takes that back first. */
	bool HasSettled() const { return bSettled; }
	URaceSound* GetSound() const { return Sound; }

	/** Tests only: a robot drives the player's car, and this makes its hands less steady. */
	static inline TFunction<void(FBuggyInput&)> Hands;
private:
	friend struct FRaceMoment;
	friend class ATrapTest;
	// ---- Online races, see RaceNet.h. Null in every other race.
	friend class FRaceNet;
	class FRaceNet* Net = nullptr;
	/** When this player's race ends, a moment after their finish, so the times of others just ahead have arrived. And who the Tank Chasers are after. */
	float EndAt = 0.f;
	int32 Hunted = -1;
	/** Things still happen. In an online race also after this player has finished, as long as somebody drives. */
	bool Live() const;
	FRacer* AddPlayer(int32 Grid);
	void Scored(FRacer& By, const FRacer& Victim, FName Points, bool bOut, int32 Victims);
	void RamSparks(const FRacer& By, const FRacer& To, const FVector& Point, float Power);
	void ThrowIn(FRaceThing T);
	void EmptyBox(int32 Box, float Ago);
	void CutBridge(int32 Bridge, int32 By, float Ago);
	void Slipped(FRaceThing& Banana);
	void Looted(FRaceThing& Gull, int32 Loot);
	void FellAway(FRacer& X);
	FRaceSetup Setup;
	bool bSetup = false, bSettled = false;
	float NextOut = -1.f;
	void BeginRules();
	void StepRules(float Step);
	void TakeOut(FRacer& X);
	void LastOneHome();
	void EndSetup();
	void Begin(FRacer& R);
	void StepRace(float Step);
	const UBuggyTuning& PlayerTuning() const;
	void TellTop(FRacer& X) const;
	void DressPlayer();
	void ApplyRaceCar(FName Who, const class UTunePanel* Garage = nullptr);
	void Look();
	/** The player starts another lap: other signs, and a call. */
	void NewLap();
	void Rank(float Dt);
	void LoadCorn();
	/** Standing corn slows everyone down, and whoever is on the ground lays it flat, until the race starts again. */
	void MowCorn(float Dt);
	void Drive(float Dt);
	void Watch(float Dt);
	void MoveItems(float Dt);
	void DrawItems(float Extra);
	void MoveBridges(float Dt);
	void DrawBridges(float Extra);
	void MakeWarnings();
	void MakeEffects(float Dt);
	void PlayerKeys(float Dt);
	void StartFall(FRacer& R, const TCHAR* Why, ERaceRecovery Cause = ERaceRecovery::Fall);
	void PutBack(FRacer& R, float Speed);
	void Finish(FRacer& R);
	void EndRace();

	void Touch(ARaceRival* Rival, AActor* Other, const FVector& Point, const FVector& Normal);
	/** Someone is hurt. Returns false if they were safe. */
	bool Hit(FRacer& Victim, int32 By, float Damage, const FVector& Push, float SpinSeconds, FName Points, int32& Victims);
	void WipeOut(FRacer& R, const FVector& Push);
	/** A line on the right, and garage points if this kind of hit pays. */
	void Award(FName Key, const FString& Sub = FString(), const FString& Worth = FString());
	void Landed(FRacer& R, const FBuggyLanding& L);
	void Splash(const FVector& At, float Size, const FLinearColor& Color, int32 Count = 26);
	void Bits(const FVector& At, float Size, const FLinearColor& Color, int32 Count, float Up);
	void Noise(FName What, const FVector& Where, float Volume = 1.f, float Pitch = 1.f);
	/** The bump, squeal or clang that belongs to this rival. How is "light", "hit" or "off". */
	void Bang(const FRacer& Rival, const TCHAR* How);
	UStaticMeshComponent* TakeProp(UStaticMesh* Mesh);
	USkeletalMeshComponent* TakeGull();
	void Drop(FRaceThing& T);
	FRacer* ByActor(const AActor* A);
	FString NameOf(int32 Id) const;

	UPROPERTY() TObjectPtr<ARaceTrack> Track;
	UPROPERTY() TArray<TObjectPtr<ARaceRival>> Rivals;
	UPROPERTY() TObjectPtr<UPuffField> Puffs;
	UPROPERTY() TObjectPtr<URaceSound> Sound;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> BoxFrames;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> BoxPanels;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> BoxMarks;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Plates;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Props;
	UPROPERTY() TArray<TObjectPtr<USkeletalMeshComponent>> Gulls;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> CornPlants;
	UPROPERTY() TMap<FName, TObjectPtr<UStaticMesh>> Meshes;

	struct FItemBox { FVector Pos; float S = 0.f, U = 0.f, Away = 0.f, DrawLift = 0.f; };
	TArray<FItemBox> Boxes;
	TArray<FRacer> Racers;
	TArray<FRaceThing> Things;
	TArray<FRaceBridge> Bridges;
	TArray<FRaceFeed> Feed;
	TArray<FRaceWarning> Warnings;
	TArray<FRaceResultLine> ResultLines;
	FString LongCall;
	/** The shopping cart got its last wheel in this race. */
	bool bFoundCart = false;
	TMap<uint32, float> Bumped;
	FRandomStream Dice;
	FRaceHunt Hunt;
	/** The top speed the player's car has in the garage, in m/s. 0 for a test's own car. */
	float GarageTop = 0.f;

	ERacePhase Phase = ERacePhase::Count;
	float Clock = 0.f, ScoreAge = 99.f, CallAge = 99.f, Wipe = 0.f, WrongWay = 0.f, DoneAge = 0.f, FirstFinish = -1.f, GasAge = -1.f, BounceClock = 0.f;
	/** Fixed 60 Hz race logic step so races play at every frame rate the way they play at 60 FPS. */
	static constexpr float RaceBeatStep = 1.f / 60.f;
	float BeatLeft = 0.f;
	bool bBeatStarted = false;
	int32 SeenTuning = 0;
	TArray<TPair<TWeakObjectPtr<AActor>, int32>> LapSigns;
	int32 ShownLap = 0;
	FCornField Field;
	FRaceLanes Lanes;
	/** Where each car was a frame ago, whether it was on the ground, and how much of its speed the corn leaves it. */
	struct FMower
	{
		FVector2f From = FVector2f::ZeroVector;
		bool bOn = false;
		float Through = 1.f;
		FVector Wheels[2] = { FVector::ZeroVector, FVector::ZeroVector };
		bool bRecording = false;
	};
	TArray<FMower> Mowers;
	/** First-lap rear tire contacts. None of this changes the field or the shortcuts. */
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> CornTracks;
	TArray<FTransform> CornPrints;
	TSet<int32> PrintedCells;
	float StrawTop = 0.f;
	void RecordCornTracks(FMower& Mower, const FRacer& Driver);
	/** Height of the sea. A race through dry land has it far below everything. */
	float SeaZ = 0.f;
	bool HasSea() const { return SeaZ > -1000.f; }
	bool bDressed = false;
	TArray<TPair<TWeakObjectPtr<class AStaticMeshActor>, FTransform>> Loose;
	FName Driver = "NanaNitro";
	FRaceBonuses Bonuses;
	FName RacePick;
	TMap<FName, int32> RaceLevels;
	bool bFromMoment = false;
	TSharedPtr<FJsonObject> KeptPlane;
	void ShowItem(FRaceThing& Thing);
	bool bFirstHitTaken = false;
	int32 PlayerId = -1, Score = 0, StyleHits = 0, GaragePoints = 0, Runs = 0;
	float PlaceAge = 99.f, HurtAge = 99.f, UsedAge = 99.f, BestTime = 0.f;
	bool bNewBest = false, bCounted = true, bTried = false, bMissed = false;
	/** Other numbers than a race comes with were used at some point of this one, so its time is no record, even if they were set back before the finish. */
	bool bOtherNumbers = false;
	TArray<int32> Final;
	FString Call, CallSub;
	bool bBot = false, bBenched = false, bFlying = false;
	FRaceRivalRow BotRow;
	float BotHuman = 1.f;
};
