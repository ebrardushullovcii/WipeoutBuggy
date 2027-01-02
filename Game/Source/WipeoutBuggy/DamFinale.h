#pragma once

#include "CoreMinimal.h"
#include "FinalePlan.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "Subsystems/WorldSubsystem.h"
#include "DamFinale.generated.h"

class ABuggyPawn;
class ADriveMap;
class ARoundController;
class ARoundGame;
class ASea;
class AWaterSkin;
class SFinaleScreen;
class SWidget;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UTexture2D;
struct FSurfer;

enum class EFinaleAct : uint8 { None, Win, Lose };

/** What the F1 menu switches. */
struct FFinaleWishes
{
	/** All of it: the falling lake, the entrance and the endings. */
	bool bOn = true;
	bool bFloods = true, bOldBosses = true, bThings = true, bToys = true, bLongEnd = true;
	/** The lake and the king's wave stay at this stage, 1 to 5. Zero means whatever the wave says. */
	int32 Stage = 0;
	/** Compared with how it was made. */
	float WaveSize = 1.f, RideSpeed = 1.f;
	/** So many surfers already sit on the board when the ride begins. */
	int32 Passengers = 0;
};

/**
 * The giant dam's finale. The king drinks the lake in four gulps while his wave grows at the horizon, he comes down it in the last wave,
 * and whoever wins, that wave breaks. It watches the round from outside and tells it as little as possible. What happens when is in data/finale*.csv,
 * the story is in art/map-dam/finale.md. DamFinale.cpp has the lake and the last wave, FinaleEnd.cpp both endings, and FinaleWave.cpp the big wave.
 */
UCLASS()
class ADamFinale : public AActor
{
	GENERATED_BODY()

public:
	ADamFinale();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	static ADamFinale* Get(const UWorld* World);
	static inline FFinaleWishes Wish;

	// ---- for the round and its menus
	/** The page with the results has to wait: the ending isn't over. */
	static bool HoldsResults(const UWorld* World);
	/** Whether this tower square is dry yet. Always on other maps. */
	static bool IsDry(const ARoundGame& Round, int32 Site);
	/** Which wave on the walking grid's 15-wave water scale matches the lake right now. Raw wave on other maps. */
	static int32 GridWave(const ARoundGame& Round);
	/** Surfers stand on their boards at this height while the lake is back, in cm. Far below everything at any other time. */
	static inline double FloodZ = -1e9;
	/** He has already shown his whole entrance in the last pool, so the crowd doesn't play it again on his road. */
	static inline bool bKingShown = false;

	// ---- for the screen
	EFinaleAct Act() const { return Now; }
	/** Seconds since the king or the tank was beaten. */
	float EndSeconds() const { return EndT; }
	ARoundGame* GetRound() const { return Round; }
	ARoundController* Player() const;
	class SMenuScreens* Menu() const;
	/** Where the king is, for the arrow. Only while he comes. */
	bool KingComes(FVector& Out) const;
	/** 0 to 1: how much foam covers the picture. */
	float White() const;
	/** The hint that a key skips this, and how long it has been held, from 0 to 1. */
	bool CanSkip() const;
	float SkipShare() const { return SkipHeld; }
	bool ShowsCard() const { return CardAt >= 0.f; }
	/** Seconds since the picture froze, and since the results came. Below zero before that. */
	float CardSeconds() const { return ShowsCard() ? EndT - CardAt : -1.f; }
	float ResultSeconds() const;
	UTexture2D* Photo() const { return Picture; }
	UTexture2D* PhotoSoft() const { return Soft; }
	/** One per ring and per lift, in the order in which they come. */
	const TArray<bool>& Rings() const { return GotRing; }
	/** By surfer: Kip, Coco, Finn, Luna, Bo and June. */
	const TArray<bool>& Lifts() const { return GotLift; }
	int32 PointsForRide() const;
	int32 PointsForRound() const { return FMath::Max(PaidRound, 0); }
	int32 Choice() const { return Chosen; }
	/** 0 endless, 1 garage, 2 main menu. */
	void Press(int32 Button);
	/** The window is gone: the whole world waits, and goes on with the next press once it is back. Not on the page with the results, where nothing runs. */
	void Hold();
	bool Holds() const { return bHolds; }
	/** A finger once the king is beaten: it steers the ride, holds the skip and presses the buttons of the postcard. False when a touch only means "go on". */
	bool Finger(ETouchType::Type Type, FVector2f Pixels, FVector2f Window);
	/** One press is enough, because he has seen the ride before. */
	bool SkipsAtOnce() const { return Now == EFinaleAct::Lose || bWonBefore; }

	// ---- for the F1 menu
	void TryFall(int32 Stage);
	void TryLastWave();
	void TryKing(float HealthShare);
	void TryWin(float FromSecond);
	void TryLose(float FromSecond);
	void TryFlood();
	void TryBoss(int32 Which);
	void TryBurst();
	void TryPlughole();
	/** Freezes any moment in the postcard. Again takes the card away. */
	void TryCard();
	bool CanWaitOnTitle() const;
	void WaitOnTitle();
	float LakeMetres() const { return Lake; }
	float WaveMetres() const { return WaveH; }
	FString Where() const;

private:
	friend class FRoundSave;
	bool FindAll();
	/** A new round, or the end of this one: everything is as the map was made. */
	void NewRound();
	/** A place on the map in metres, with the art's own direction turned by this many degrees. */
	static FTransform Place(float X, float Y, float Z, float Yaw = 0.f, float Scale = 1.f);
	static FVector Spot(float X, float Y, float Z) { return FVector(X, -Y, Z) * 100.; }
	/** True in the one frame in which the clock passes this second. */
	bool Passes(float Second) const { return Was < Second && Clock >= Second; }
	void SetClock(float To) { Was = Clock; Clock = To; }
	void Noise(const TCHAR* Sound, float Volume = 1.f);
	void Hum(FName Loop, float Volume);

	// The lake and the last wave
	int32 WaveOfFifteen(int32 Wave) const;
	int32 StageOf(int32 Wave) const;
	bool IsLast(int32 Wave) const;
	int32 NextWave() const;
	void SetLake(float Metres);
	void KeepDry(float Metres);
	void Lakes(float Dt);
	void LastWave(float Dt);
	void Floods(float Dt);
	void OldBosses(float W);
	void DrawKing(float W);
	FSurfer* KingOf() const;
	void SplashHigh(const FVector& At, float Metres);
	void FindDuck();

	// The endings
	void Begin(EFinaleAct What);
	/** The king is beaten, and that is enough: the round is won, whoever is left. */
	void WinRound(bool bStay);
	void Win(float Dt);
	void Lose(float Dt);
	void TakeSeat();
	void LeaveSeat();
	void RideOn(float Dt);
	void ThingsOnTheWay(const FTransform& Board, const FVector& At);
	void Plughole(float T, float EmptyFrom);
	void DamBreaks(float T);
	void Look(const FVector& From, const FVector& At, float Fov);
	void Keys(float Dt);
	void TakePhoto();
	/** Pictures go to their files again, for the tests. */
	void ForgetShot();
	void Finish(bool bToStart);
	void Speed(float Share);

	// The big wave
	void MakeWave();
	/** Its foot in map metres, how high it is, how far it leans over, how much it trembles, and how green it is. */
	void ShowWave(float FootY, float High, float Lean, float Shake, float Green);
	/** The row of foam at the foot of a wave, and its crest if it is high enough. During a flood it stays low. */
	void ShowFoam(float FootY, float High, float T, bool bCrest, bool bFlood = false);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	UPROPERTY() TObjectPtr<ADriveMap> Map;
	UPROPERTY() TObjectPtr<ASea> Sea;
	UPROPERTY() TObjectPtr<AWaterSkin> Skin;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Wave;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> WaveLook;
	/** Stands where the car would on the golden board. The visible parts of the car hang here during the last ride. */
	UPROPERTY() TObjectPtr<USceneComponent> Seat;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Borrowed;
	UPROPERTY() TObjectPtr<UTexture2D> Picture;
	UPROPERTY() TObjectPtr<UTexture2D> Soft;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Duck;
	FVector DuckAt = FVector::ZeroVector;
	int32 DuckOf = INDEX_NONE;
	FPropArt Art;
	TSharedPtr<SFinaleScreen> Screen;
	TSharedPtr<SWidget> Holder;
	FDelegateHandle Shot;

	int32 Serial = -1;
	float Lake = 20.f, WaveH = 0.f, HushNow = 1.f, FullDepth = 110.f;
	TArray<FTransform> Dry;
	float DryFor = -1000.f;
	double SeenCleared = -100;
	int32 ClearedWave = -1, SeenWave = -1;
	/** The clock of whatever is running, and what it said a frame ago. */
	float Clock = 0.f, Was = 0.f;

	// The last wave
	bool bKingCame = false;
	/** Seconds that the F1 menu skipped. */
	float Ahead = 0.f;
	float KingShare = 1.f, FloodT = -1.f, NextCrumble = 0.f, NextGroan = 0.f, LostFor = 0.f, DeepFor = 0.f, Leans = 0.f;
	int32 FloodsDone = 0;
	TSet<int32> BossesDone;
	FVector KingAt = FVector::ZeroVector;
	float KingYaw = 0.f;

	// The endings
	EFinaleAct Now = EFinaleAct::None;
	float EndT = 0.f, RealT = 0.f, CardAt = -1.f, SkipHeld = 0.f, Slide = 0.f, SlideSpeed = 0.f, Flip = 0.f, FlipSpeed = 0.f, UsualSound = .4f, UsualSpeed = 1.f;
	void LetGo();
	bool bHolds = false;
	/** The thumb on the ride: where it landed and where it is, in pixels, and how far it goes for everything. */
	FVector2f ThumbFrom = FVector2f::ZeroVector, Thumb = FVector2f::ZeroVector;
	float ThumbReach = 150.f;
	int32 ThumbOn = INDEX_NONE;
	bool bThumb = false, bThumbSkips = false, bThumbHit = false;
	bool bSkipReleased = false, bWonBefore = false, bSeated = false, bCleared = false, bSlow = false, bPaid = false, bOver = false, bLoneCard = false, bShotDone = false;
	int32 BankBefore = 0, PaidRound = -1, Chosen = 0;
	TArray<bool> GotRing, GotLift;
	struct FGot { bool bIs = false; float At = 0.f; int32 Seat = INDEX_NONE; FVector From = FVector::ZeroVector; };
	TArray<FGot> Got;
	TArray<int32> FreeSeats;
	FVector EyeAt = FVector::ZeroVector, EyeTo = FVector::ZeroVector;
	bool bCut = true;
	/** From the F1 menu: only the wall bursts, or only the Plughole turns. */
	float BurstT = -1.f, WhirlT = -1.f;
};

/** Puts the finale on the giant dam and the surfing water on every map, before anything there begins to play. */
UCLASS()
class UFinaleStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
