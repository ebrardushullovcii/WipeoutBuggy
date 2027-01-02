#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "RoadMap.h"
#include "TideDefense.h"
#include "TideMarks.h"
#include "TidePlays.h"
#include "TideCrew.generated.h"

class ARoundGame;
class ATowerActor;
class FTunePage;
class UBoxComponent;
struct FSurfer;

/**
 * Everybody in a game of tower defense, in 3D: the tank, the towers, the surfers and what flies between them.
 * It takes over the level's round, which never begins there (ARoundGame::bStage), and uses its crowd, towers, tank and effects, so all of them are the very same as on the driving maps.
 * Tide::Match alone decides who walks where and who gets hit. The towers here aim and fire at whoever the match picks, but their hits only show.
 */
UCLASS()
class ATideCrew : public AActor
{
	GENERATED_BODY()

public:
	ATideCrew();
	/** From the match's 1920 by 1080 places to the world, with the height of the ground there. */
	using FPlace = TFunction<FVector(Tide::Point)>;
	/** Once an island stands. Unit is how many cm one step on the board is. */
	/** Everything a match can show, for FRoundArt::Stage: the towers as they are built and the drivers in their cars. What comes later is asked for in AskNext. */
	static void ArtOf(TArray<FString>& Things);
	void Setup(const Tide::Match* InMatch, float InUnit, FPlace InPlace);
	/** After every Match::Advance. Dt is how much the match has moved on, so nothing at all while it's paused. */
	void Show(float Dt);
	void Clear();
	/** For pictures: puts everybody at this share of a step, 0 to 1, in the clothes with this number, also 0 to 1. The next Show(0) draws it. */
	void Pose(float Share, float Clothes);
	/** A see-through tower where somebody is about to build one, green or red. Tools count the towers first and then the heroes, and below 0 is none. */
	void Ghost(int32 Tool, Tide::Point Where, bool bGood);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	ARoundGame* Stage() const { return Round; }
	/** The actor of a tower in Match::Towers, for whoever wants to light it up. */
	ATowerActor* TowerOf(unsigned Id) const;

	static void Tuning(FTunePage& P);
	/** Seen from up there a surfer of his real size is a dot, so everybody is drawn this many times as big. */
	static inline float SurferSize = 4.4f, BossSize = 1.5f, KiteSize = .45f, CrowdSize = .6f, Spread = 10.f, TowerSize = 1.38f, MergedSize = .95f, LegendSize = 1.28f, CarSize = 3.f, HeroGround = .5f, EngineLoud = 1.f, TankSize = .55f, GnomeSize = 8.f, GnomeHides = 5.f;
	/** How fine the models are: at 100 they look like they do from as far away as it takes to look this big in a round. */
	static inline float Fine = 150.f;
	/** Splashes, sparks and shots, compared to a round. Up there they'd be a few pixels. */
	static inline float ShowSize = 2.6f;
	/** From behind the wheel everybody is close, so they and all effects come down to this share of their size from above. ATideWorld says how far down the camera is. */
	static inline float WheelSize = .42f;
	float Down = 0.f;
	float Share() const { return FMath::Lerp(1.f, WheelSize, Down); }
	/** Ice, flames, stars, swim rings and armour on whoever has them. */
	static inline bool bStatesShow = true;
	/** What towers throw, in their own color, and how big. */
	static inline bool bTracers = true;
	static inline float TracerSize = 1.f;
	/** Surfers flash and jump a little when they're hit. */
	static inline bool bHitsShow = true;
	/** Stars and a pop when somebody is beaten, and what abilities, heroes and bosses do. */
	static inline bool bPopsShow = true, bTricksShow = true;
	/** 0 to 1, for the camera: how much the ground shakes right now. */
	float Rumble = 0.f;
	/** The driver's car, for the camera behind it: where, which way, how fast in cm/s. False without one. */
	/** Towers between this camera and the driver's car turn see-through, and solid again. Without a camera all of them are solid. Slim is how near to the line of sight they have to be: the real car of a race is smaller and passes them closely. */
	void Veil(const FVector* From, float Dt, double Slim = 1.); void LookOver(const FVector& From, float Dt); /* the same from above: towers that hide a tank, while somebody is close to it */
	bool Car(FVector& At, float& Yaw, float& Speed) const;
	/** The real car of a race is out there, so the one from the board stays out of the picture. And which car and driver somebody is. See TideRaceWorld.h. */
	static inline bool bHeroAway = false;
	/** Discs, beams and sparks, for whoever else draws on the island. */
	class AFxField* Glitter() const;
	static FName CarOf(int32 Star);
	static FName DriverOf(int32 Star);
	static inline bool bWipeouts = true, bTowerShots = true;
	/** What level 6 and the top level look like on a driver's car. */
	static inline bool bRanks = true;
	/** The last stretch of a road and its tank show that a crowd gets close. See TideDanger.cpp. */
	static inline bool bDanger = true;
	/** A talent's thing flies, slams or grows when the talent works. */
	static inline bool bTalentWork = true;
	/** How many talents have just landed in the last picture, for the tests. */
	static inline int32 TalentsLanded = 0;
	/** Where the driver's face belongs right now, because that was the driver and no tower: Share goes from 0 to 1. The level's paint draws them. */
	struct FTalentFace { Tide::Point Where; int32 Driver = 0; float Share = 0.f; FLinearColor Color; };
	static inline TArray<FTalentFace> TalentFaces;
	/** Wide towers stand a little back from the road. */
	static inline bool bStepAside = true; static inline float TankView = .35f; /* how solid a tower in front of a tank stays; 1: always solid */ double TankBusy[2] = { -10., -10. };
	/** One small thing for each path, until the tower itself shows it. See TideKeepsake.cpp. */
	static inline bool bKeepsakes = true;
	/** Somebody of their own on top of every legendary tower, and a big trick that nothing else does. */
	static inline bool bLegendShow = true;
	static inline float LegendMascot = 1.f;
	/** Everybody flinches in the way of the tower that hits them, and bosses stagger. */
	static inline bool bFlinch = true;
	/** What a hit leaves on a surfer for a moment. See TideAftermath.cpp. */
	static inline bool bAftermath = true;
	static inline float AftermathSeconds = 1.3f, AftermathSize = 1.f;
	/** Bosses burst each time another quarter of their health is gone. */
	static inline bool bBossActs = true;
	static inline bool bBossMoves = true;
	/** While a boss winds up, everything else gets quieter: curbs, what talents leave behind, and the marks of hits. 0 to 1, how much right now. */
	static inline bool bHush = true;
	float Hush = 0.f;
	/** How much the beaten fly off in the way of the tower that got them, 0 to 1 and more. */
	static inline float WipeStyle = 1.f;
	/** What a driver has learned rides along on, behind and above the car, this many times as big. */
	static inline float TalentSize = 1.f;
	/** For the picture test: models and clips to show side by side. */
	static inline TArray<TPair<FName, FName>> Parade;

private:
	/** A talent at work: how long already, or below 0 for not at all. Share is for the ones that help the towers around. */
	struct FTalentWork { float Age = -1.f, Wait = 0.f, Share = 0.f, Glow = 0.f; bool bLanded = false; unsigned Whom = 0; Tide::Point Spot; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; };
	struct FTalentsSeen { int32 Shots = 0, Role = -2, Crates = 0; float Clock = 0.f, Ready = 0.f, Again = 0.f; };
	struct FTowerShown
	{
		/** Where a merged one stands so that its one big thing is in the middle of its stage. */
		FVector Stand = FVector::ZeroVector;
		TWeakObjectPtr<ATowerActor> Actor;
		/** The two inside a merged one. */
		TWeakObjectPtr<ATowerActor> Halves[2];
		/** A hero sits in a buggy. */
		TWeakObjectPtr<AActor> Car;
		FName Name;
		int32 A = 0, B = 0, Merge = -1;
		float Kick = 0.f, Special = 0.f, Yaw = 180.f, Jump = 0.f, Leap = 0.f;
		/** A driving hero: how it steers, leans and dips right now, and the dust still to come. */
		float Steer = 0.f, Lean = 0.f, Dip = 0.f, Pace = 0.f, Dust = 0.f, Course = 0.f;
		/** Over an edge it flies: how high it is and how fast it goes up or down. */
		double High = 0, Rise = 0, Ground = 0;
		float Aloft = 0.f;
		FQuat Slope = FQuat::Identity;
		bool bAsleep = false, bLegend = false;
		/** Above 0 right after an upgrade. */
		float Pop = 0.f;
		/** 1 the moment it fires: it rears up and settles. */
		float Recoil = 0.f, Traced = 0.f;
		/** How far it stands back from the road, and for which of its looks that was worked out. See StepAside. */
		FVector Place = FVector::ZeroVector, Aside = FVector::ZeroVector, AsideTo = FVector::ZeroVector;
		int32 AsideLooks = -1, Level = -1;
		float AsideWait = 0.f, Peak = 1500.f; // and how high it is, in cm
		bool bAsideNew = true;
		/** When a legend did its big trick, in which picture, and how many of its hits have been shown. */
		double Tricked = -100.;
		uint64 TrickFrame = 0;
		int32 Hits = 0;
		FPropMemo Top;
		/** What a hero has learned, and where the thing behind the car is. */
		FPropMemo Carried[3];
		FVector Tail = FVector::ZeroVector;
		/** What its talents are doing right now, and the numbers of the last picture. See TideTalentWork.cpp. */
		FTalentWork Work[3];
		FTalentsSeen Talents;
	};
	/** What stands for a talent, out of the things in props.json. */
	struct FTalentThing { FName Piece, Idle, Busy; float Tall = 400.f; };
	struct FRiderShown
	{
		int32 Id = 0;
		float Along = 0.f, Yaw = 0.f, Pace = 0.f, Size = 1.f, Fit = 1.f, Lying = 0.f, Hop = 0.f, HopSpeed = 0.f, Health = 0.f, Hit = 0.f, Rested = 0.f, Rammed = 0.f;
		uint32 Seen = 0;
		bool bNew = true;
		/** Who hit them last and when, the flinch that is still to go, and how far that hit has moved them. See TideHitShow.cpp. */
		int32 By = -1;
		double ByAt = -100.;
		float Flinch = 0.f, FlinchRest = 0.f;
		FVector Push = FVector::ZeroVector;
		/** A boss: the health of the last picture, how much has gone lately, and how much it staggers right now. */
		float Was = 0.f, Taken = 0.f, Stagger = 0.f, StaggerRest = 0.f;
		/** A boss with less than half of its health left. */
		bool bFurious = false;
		/** How many quarters of its health a boss had lost in the last picture. */
		int32 Act = -1;
		/** The movement a boss is in, for how long, and what follows. What it was winding up in the last picture, how worn it looks, and seconds until that changes. See TideBossShow.cpp. */
		FName Move, MoveNext;
		float MoveTime = 0.f, Tears = 0.f, Looms = 0.f;
		int32 Plan = 0, Worn = 0, DidMoves = 0;
		bool bStopped = false;
		/** Where a charge took it, and how far it still is from there back to the road. */
		FVector Stood = FVector::ZeroVector, Back = FVector::ZeroVector;
		/** Which kind of tower left something on them, for how long already, and how much of it is there. */
		int32 Left = -1;
		float LeftFor = 0.f, LeftShare = 0.f;
	};
	FSurfer* SurferOf(FRiderShown& R) const;
	/** How high its head is above the ground. Bosses are everything from a van to a king on a wave, so it's where they would wear a party hat. */
	float Crest(const FSurfer& S, bool bBoss) const;
	void ShowAct(const Tide::Unit& U, const FSurfer& S, int32 Act);
	void MakeRoads();
	void SetTowers();
	void AskNext(const Tide::Structure& S);
	ATowerActor* Raise(FName Name, const FVector& Where, int32 A, int32 B);
	static void Grow(ATowerActor& T, FName Name, int32 A, int32 B);
	static void Enlarge(ATowerActor& T, float Recoil = 0.f, float Big = 1.f);
	/** From the tower to whoever it hits, in the tower's color. */
	struct FTracer { FVector From, To; int32 Type = 0; float Time = 0.f, Flight = .2f; /* how far up the better of its two sides is */ int32 Step = 0; };
	TArray<FTracer> Tracers;
	void Trace(const Tide::Effect& E);
	void DrawTracers(float Dt);
	void Fell(ATowerActor* T);
	static FLinearColor HeroColorOf(int32 Who);
	void DrawRank(const Tide::Structure& S, FTowerShown& Shown, float Dt);
	void StepAside(const Tide::Structure& S, FTowerShown& Shown, const ATowerActor& T, float Dt);
	void SetHero(const Tide::Structure& S, FTowerShown& Shown, float Dt);
	void DrawThings();
	/** The crates from the sky: the very ones from the rounds, with their column of light. */
	void DrawCrates();
	/** Fireworks over the tank, or all of its water at once. */
	void End(bool bWon);
	bool bEnded = false;
	/** Seconds since the tank burst, for the waves that run away from it. Below zero is not at all. */
	float Flood = -1.f;
	FTidePlays Plays;
	/** Legendary towers, see TideLegendShow.cpp. */
	void DrawLegend(const Tide::Structure& S, FTowerShown& Shown, const FVector& Foot, double Top);
	/** What a merged tower's big trick looks like where it hits. See TideMergeShow.cpp. */
	void MergeTrick(const Tide::Effect& E);
	void LegendTrick(const Tide::Structure& S, FTowerShown& Shown);
	bool LegendCue(const Tide::Effect& E, const Tide::Structure& S, FTowerShown& Shown);
	void DrawParade();
	/** See TideTalentShow.cpp. */
	void DrawTalents(const Tide::Structure& S, FTowerShown& Shown);
	static FTalentThing TalentThing(int32 Driver, int32 Tier, int32 Choice);
	void WorkTalents(const Tide::Structure& S, FTowerShown& Shown, float Dt);
	bool Helped(const Tide::Structure& Driver, const Tide::Structure& Tower) const;
	void Feel(const Tide::Effect& E);
	void NeedAftermath();
	void Aftermath(FRiderShown& R, FSurfer& S, float Dt);
	void DrawAftermath(float Dt);
	bool Flinches(const Tide::Unit& U, FRiderShown& R, FSurfer& S, float Dt);
	void Flavour(FSurfer& S, const FRiderShown& R, const FVector2f& Dir, const FRandomStream& Luck);
	uint64 Flavoured = 0;
	int32 Flavours = 0;
	int32 Paraded = 0;
	FPropArt Signs;
	bool bSigns = false;
	TArray<FPropMemo> Memos, States;
	void DrawNests();
	/** What bosses are about to do, and what has been done to everybody. */
	void DrawStates(float Dt);
	/** Gnorman, and his line once a boss is on it. */
	void DrawGnome();
	FTransform GnomePlace() const;
	/** Where he is in his move. From up here his rod would be longer than the island, so it only comes out a quarter of the way. */
	static float GnomeMove(float Time);
	/** Puts a boss on the hook where the line has them. */
	void Hang(const Tide::Unit& U, FSurfer& S) const;
	void DrawStages(float Dt);
	void NeedKeepsakes();
	void DrawDanger(float Dt);
	bool BossMove(const Tide::Unit& U, FRiderShown& R, FSurfer& S, float Dt);
	void BossPose(FSurfer& S, FName Clip, float Time);
	float BossSeconds(const FSurfer& S, FName Clip) const;
	TArray<float, TInlineAllocator<4>> Dangers;
	float DangerRun = 0.f, Spills[2] = { 0.f, 0.f };
	bool bKeepsakesAsked = false;
	void DrawKeepsakes(const Tide::Structure& S, const FVector& Foot, float Pop);
	FTideMarks Marks;
	void SetRiders(float Dt);
	void Fight(float Dt);
	void Wipe(FRiderShown& R, unsigned Id);
	void Fall(float Dt);
	void Draw(float Dt);
	void HurtTank(const Tide::Unit& U);
	/** What the match has just reported: who was beaten, which ability began. Dt as in Show. */
	void ShowCues(float Dt);
	void ShowTrick(const Tide::Effect& E, const Tide::Structure* By);
	void ShowHeroShot(const Tide::Effect& E, const Tide::Structure& Hero);
	/** Everything that lasts longer than one moment. */
	void DrawCues(float Dt);
	/** Something small that flies from here to there: a coconut, a handbag, a bubble, or the star somebody loses. */
	struct FToss { FVector From, To; float Time = 0.f, Flight = .4f, High = 300.f, Size = 1.f; FName Strip, Paint, Lands; float Landing = 1.f; int32 Star = 0; TOptional<FLinearColor> Color; };
	/** A column of light on whoever does something big. */
	struct FBeacon { FVector At; float Time = 0.f, Lasts = .8f, Wide = 400.f; FLinearColor Color; };
	TArray<FToss> Tosses;
	TArray<FBeacon> Beacons;
	/** Things that begin a moment later, so that ten explosions aren't one. */
	struct FLater { float Wait; TFunction<void()> Do; };
	TArray<FLater> Laters;
	FVector At(Tide::Point P) const { return Place(P); }

	const Tide::Match* Match = nullptr;
	FPlace Place;
	float Unit = 12.f;
	UPROPERTY() TObjectPtr<ARoundGame> Round;
	/** Shots and splashes ask the world how high the ground is. This is what they find when the island itself has nothing to feel. */
	UPROPERTY() TObjectPtr<UBoxComponent> Floor;
	/** The second tank, where the road forks. The first is the round's own. */
	UPROPERTY() TObjectPtr<class ATankActor> Other;
	/** How full each of them was, and when somebody last got there. */
	float TankWas[2] = { 1.f, 1.f };
	double TankHits[2] = { -100, -100 };
	TArray<ATankActor*, TInlineAllocator<2>> Tanks() const;
	/** The round has one tank, so it has to know each one's health and last hit just before that one moves. */
	void Mind(int32 Tank) const;
	TMap<unsigned, FTowerShown> Towers;
	TArray<int32> FreeSites;
	TMap<unsigned, FRiderShown> Riders;
	TArray<int32> PackNear;
	UPROPERTY() TObjectPtr<AActor> Ghostly;
	FTowerSite GhostSite;
	int32 GhostTool = -1;
	bool bGhostGood = false;
	/** Brenda's eggs, by the number the match gave them. */
	TMap<uint32, FVector> Eggs;
	TMap<unsigned, double> Castles;
	int32 Life = 0;
	uint32 Turn = 0;
	double Clock = 0, Heard = -1;
	/** Of the picture strips and puffs. */
	float WasReach = 14000.f, WasBigger = 1.f;
	int32 WasPuffs = 0;
	/** What the other game modes use, put back when this one closes. */
	float WasNear = 1.f, WasMerged = 1.f, WasFar = 120.f;
	bool bWasSkins = true;
	bool bWasThrottled = true, bWasCulled = true;
	bool bTook = false;
};
