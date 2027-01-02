#pragma once

#include "CoreMinimal.h"
#include "DriveGameMode.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "RoundGame.h"
#include "TripFoes.h"
#include "TripMeta.h"
#include "TripSettings.h"
#include "HeldKeys.h"
#include "TripJobs.h"
#include "TripRoute.h"
#include "TripScreens.h"
#include "TripExits.h"
#include "TripShows.h"
#include "TripToys.h"
#include "RoadTrip.generated.h"

class FEndlessLand;
class FTripGround;
class FTripFilm;
class FTripTest;
class FTripWalk;
class STripHud;
class SWidget;

UCLASS()
class ATripGameMode : public ADriveGameMode
{
	GENERATED_BODY()
public:
	virtual void InitGame(const FString& MapName, const FString& Options, FString& Error) override;
	virtual void StartPlay() override;
};

UCLASS()
class ATripController : public APlayerController
{
	GENERATED_BODY()
public:
	ATripController();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual bool InputKey(const FInputKeyEventArgs& Args) override;
	/** Also while the trip stands still. */
	virtual void PlayerTick(float Dt) override;
	bool UsingGamepad() const { return bPadNow; }
	/** Nobody is there to drive: the window or the pad went away. */
	void PauseAway();
private:
	FMenuPointer Pointer;
	FHeldKeys Held;
	FDelegateHandle WindowFocus, Pads;
	bool bWatchesWindow = false;
	FVector2f Looked = FVector2f::ZeroVector;
	bool bPadNow = false, bMouseFree = false, bPageWas = false, bStickFree = false, bBoostWas = false;
	float StepWait = 0.f, BoostRest = 0.f, SeenSpeed = -1.f;
	double SeenHit = -100;
};

UCLASS()
class ATripHud : public AHUD
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
	TSharedPtr<SWidget> Holder;
};

/** Reuse combat, car, XP, loot and art. The trip owns its clock, population and ending.
 * Never enter the defense level's BeginPlay, Restart, wave or tower code. */
UCLASS()
class ARoadTrip : public ARoundGame
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	/** The cards on the screen come from a new level, not from a chest. */
	bool IsLevelPick() const { return bLevelPick; }
	bool HasWon() const { return bWonTrip; }
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** Also remembers from where, so that the screen can show the side a hit came from. */
	virtual void HurtCar(float Damage, const FString& By = TEXT("Other"), const FSurfer* Who = nullptr) override;
	virtual float CalmAround() const override;
	virtual float CalmLeast() const override;
	virtual float MostOfView() const override;
	virtual float BossFirst() const override { return BossId ? TripSettings::BossFirst : 0.f; }
	virtual float ReachOf(FName Pattern, float Reach) const override;
	virtual float WeaponMore(const FSurfer& S, FName Weapon) const override;
	/** data/trip_weapons.csv: what a weapon's hits are worth in a trip, and a boss. */
	static FVector2f Worth(FName Weapon);
	/** How much faster a car's first weapon fires while it's still small. Gone at level 5. */
	static float FirstHelp(FName Weapon, int32 Level);
	/** With a boss in reach, weapons whose trick does nothing to him go for him the way they did before it. */
	void PlainForBoss();
	virtual void WeaponHit(FSurfer& S, FName Weapon, float Damage) override;
	virtual void WentDown(const FSurfer& S, const FDamageFrom& From) override { Meta.Sets.Beaten(*this, S); Meta.WentDown(*this, S, From); }
	/** Repairs in a trip. A dare can make them smaller. */
	void HealCar(float By) { ARoundGame::HealCar(By * FMath::Max(1.f + Meta.Sum("Repairs"), 0.f)); }
	static bool StartTrip(UWorld* World);
	static ARoadTrip* In(UWorld* World);
	void SkipToBoss();
	/** This one, even when another is still here. */
	void CallBoss(FName Who);
	void OfferRule();
	FTripMeta& Upgrades() { return Meta; }
	FTripPages& Screens() { return Pages; }
	/** The route, its stretches and the exits. */
	FTripJourney Journey;
	/** What there is to do on the way. */
	FTripJobs Jobs;
	void GiveLevel();
	void SendPrize();
	void CrossRoad();
	/** 0 a row that rides across, 1 a wall, 2 two packs. */
	void CrossKind(int32 Kind);
	FTripFoes& Enemies() { return Foes; }
	/** The two gates to the next lands. */
	FTripExits Exits;
	/** What the lands do to everybody. */
	FTripShows Shows;
	/** What the things along the road do when the car comes by. */
	FTripToys Toys;
	/** On to another land, with the car at its start. Whoever is around stays where he is, so do it while nobody matters. */
	void Visit(int32 Zone);
	/** The crowd puts on what people wear in this land. */
	void Dress();
	/** F1: whether this trip has been to that kind of land. */
	FString StopLabel(int32 Zone) const;
	float FloorAt(const FVector2f& At) const;
	void PayStop(FName Prize, const FString& Where);
	/** F1: puts the car in front of the nearest sight that still has its prize, and the scenery down again with new numbers. */
	void VisitSight();
	/** Puts the car in front of the nearest small place of this kind, a line's Place in data/trip_places.csv. False if none is near. */
	bool VisitPlace(int32 Kind);
	void NextPlace();
	/** The kind that F1 went to last. */
	FString PlaceName() const;
	int32 PlaceSeen = INDEX_NONE;
	void Replant();
	/** Whose prize is taken. */
	TSet<FIntPoint> DoneStops;
	/** The sight you could head for: its name, how far, and how far to the right of the nose in degrees. */
	/** How fast time runs. The second after a boss goes down is a slow one. */
	float Pace() const;
	/** For the test menu. */
	void BeatBoss();
	FString StopName;
	float StopMetres = 0.f, StopTurn = 0.f;

	struct FCarHurt { double At = 0.; float Share = 0.f; FVector From = FVector::ZeroVector; bool bFrom = false; };
	/** The hits of the last moment, the newest at the end. Small ones from the same side come together as one. */
	TArray<FCarHurt> Hurts;
	static constexpr float HurtLasts = .9f;

private:
	friend class STripHud;
	friend class ATripController;
	friend class FTripFilm;
	friend struct FTripDriver;
	friend class FTripTest;
	friend class FTripWalk;
	friend struct FTripFoes;
	friend struct FTripFolk;
	friend struct FTripMeta;
	friend struct FTripJourney;
	friend struct FTripJobs;
	friend struct FTripStunts;
	friend struct FTripSets;
	friend struct FTripSpecial;
	friend struct FTripMoney;
	friend struct FTripPages;
	friend struct FTripDeck;
	friend class FTripTips;
	friend class FTripExits;
	friend class FTripShows;
	friend class FTripToys;
	friend struct FTripSave;
	friend struct FTripLadders;
	friend struct FTripDares;
	friend struct FTripDaily;
	friend struct FTripDetours;
	friend struct FTripVacation;
	friend struct FTripLaps;
	friend struct FTripSecrets;
	friend struct FTripDeals;
	friend struct FTripCurios;
	friend struct FTripCurios2;
	friend struct FTripScrapbook;
	friend struct FTripTrims;
	friend struct FTripBossPhotos;
	friend struct FTripRecipes;
	friend struct FTripPacking;
	friend struct FTripOwnRoute;
	friend struct FTripMapDesk;
	friend struct FTripDriverRanks;
	friend struct FTripSecondHalf;
	/** Enemies and bosses, and what stays between trips. Whatever they need to remember goes into their own headers, not in here. */
	FTripFoes Foes;
	FTripMeta Meta;
	FTripPages Pages;
	TSharedPtr<const FEndlessLand> Land;
	TSharedPtr<FTripGround> Ground;
	TSharedPtr<FTripTest> Test;
	TSharedPtr<FTripWalk> Walk;
	TSharedPtr<FTripFilm> Film;
	int32 Moves = 0;
	int32 ZoneIndex = 0, SeenZones = 0, Rank = 1, BossCount = 0, BossId = 0;
	int32 Chain = 0, WasRammed = 0, Collected = 0, Record = 0, HuntId = 0;
	float AddTime = 0.f, NextRow = 24.f, NextPrize = 12.f, LastBoss = 0.f;
	float ChainLeft = 0.f, DriftTime = 0.f, TraitTime = 0.f, RushLeft = 0.f;
	float NoticeLeft = 0.f, FirstPick = -1.f;
	FString Notice;
	/** A boss that has just come or just gone: the big sign, the slow second, the wave through the crowd, and how long the cards wait for all that. */
	struct FTripMoment
	{
		FString Title, Line, Name;
		FName Who;
		FVector At = FVector::ZeroVector;
		float SignLeft = 0.f, SlowLeft = 0.f, HoldLeft = 0.f, Wave = -1.f;
		bool bGood = false, bMerge = false;
	} Moment;
	/** Two weapons have just become this one. It shows off as soon as the cards are gone. */
	FName Merged;
	void MergeLands();
	void LeaveLand(int32& Left, int32& LeftGold);
	static constexpr float SlowPace = .3f;
	void BossLands(FSurfer& S, const FString& Line);
	void BossFalls(const FString& Name, const FString& Line);
	void MomentStep(float Dt);
	void MomentDraw() const;
	/** A pool of light under the car, brighter the more people are around it, so one look finds it. In TripFeel.cpp. */
	void CarLightDraw(float Dt);
	float CarCrowd = 0.f;
	/** Tilts the camera up when a boss ahead is so tall that the picture or his own health bar would cut off his head. */
	void FaceBoss(float Dt);
	/** The land whose music plays: it changes once the car has really arrived, and coming back brings that land's other song. */
	virtual FName SoundPlace() const override;
	virtual int32 Song() const override;
	virtual FName CalmTune() const override;
	virtual int32 SongTurn() const override { return SongVisits.IsValidIndex(SongZone) ? SongVisits[SongZone] : 1; }
	int32 SongZone = 0;
	float SongHere = 0.f, SongTime = 0.f;
	TArray<int32> SongVisits;
	/** Until the driver says something about the end, in seconds. The world stands still by then. */
	float LastWords = 0.f;
	void Quiet(float RealDt);
	/** Hits, streaks, stars and the breath after the cards. In TripFeel.cpp. */
	struct FTripFeel
	{
		FString Call;
		int32 Step = 0, Hits = 0, Paid = 0, Note = 0;
		float KickWait = 0.f, CallLeft = 0.f;
		double StarAt = -10., SafeUntil = -1.;
	} Feel;
	void FeelRams(int32 Many, float Dt);
	virtual void HearStar() override;
	void Breathe();
	bool bWonTrip = false, bAtFinish = false, bStopping = false, bLevelPick = false, bSaved = false;
	/** Somebody really drives this one, and whoever starts over or takes another car gives it up instead of leaving it for later. */
	bool bBegan = false, bGivesUp = false;
	FDelegateHandle Closing;
	/** The level is about to go: what isn't over waits for the player. */
	void Close();
	bool bPauseTrip = false;
	int32 SelectedCard = 0, LastMinute = 0;
	float TravelXp = 0.f, NextForecast = 0.f;
	/** The car is in bad shape: every sight on the road fixes it while you hold your ground there, and its arrow says so. */
	bool bNeedsFix = false;
	/** Another land begins right ahead. */
	bool bBorder = false;
	FString Forecast;
	bool bWasBoosting = false;
	FName Pocket;
	int32 LevelCost = 0; // of the level whose cards are up, for a trip that is left in front of them
	int32 Need() const;
	/** How much more the big ones take by now. */
	float ToughNow() const;
	virtual float CarLasts() const override;
	virtual FVector RamThrow(const FVector2f& V, const FVector2f& Out) const override;
	/** How far the danger has come, in minutes. Quick at first, slower until the win, and a little quicker again after it. It stretches with the length of the trip, so that one setting moves everything. */
	float Heat() const;
	/** When the boss with this number comes, in seconds. The first one after BossPeriod, the last one when it's time to win. */
	float BossTime(int32 Turn) const;
	FName NextHunter();
	void TravelStep(float Dt);
	void Hunt(float Dt);
	void CrowdStep(float Dt);
	void MoveHunter(FSurfer& S, float Dt, const FVector& CarAt, const FVector& Motion);
	FSurfer& Send(FName Enemy, const FVector2f& Where, float Tough = 1.f);
	FVector2f Ahead(float Metres, float Offset = 0.f) const;
	void ChangeLand(float Dt);
	void Landed(const FBuggyLanding& Touch, float Earned);
	void Blast(float Metres, float Damage);
	/** Sights: hold the ground around one for a few seconds and it pays out, once. In TripStops.cpp. */
	void StopStep(float Dt);
	FIntPoint StopPatch = FIntPoint(MAX_int32, MAX_int32);
	float StopHeld = 0.f, NextStopRing = 0.f;
	void OfferLevel();
	void Choose(int32 Index);
	bool Press(const FKey& Key);
	void PauseTrip();
	void Show(ETripPick About);
	/** What the cards are about once every merge is answered. */
	ETripPick Wanted = ETripPick::None;
	void SaveTrip();
	/** One line in the middle. While a boss is here the line is his, and only what can't wait gets in. */
	void Say(const FString& Line, bool bCantWait = false);
};
