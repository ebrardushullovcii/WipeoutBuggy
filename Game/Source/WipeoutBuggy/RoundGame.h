#pragma once

#include "CoreMinimal.h"
#include "BuildRules.h"
#include "CarTrick.h"
#include "Crowd.h"
#include "GameData.h"
#include "GameFramework/Actor.h"
#include "Nonstop.h"
#include "RoadMap.h"
#include "TowerArt.h"
#include "RoundGame.generated.h"

/** The parts in RoundSave.cpp and MenuContinue.cpp are hooked in. */
#define WB_ROUND_SAVE 1

class AArsenal;
class ABirds;
class ABuggyPawn;
class AItemThrower;
class AFxField;
class ALootField;
class AWildlife;
class FPropArt;
class ATankActor;
class ATowerActor;
class FTowerArt;
class USoundBoard;

enum class ERoundPhase : uint8 { Ready, Fighting, Won, Lost };

/** Water rolling along a road, hitting everyone once as its front passes. */
struct FRollingWave
{
	int32 Road = 0;
	float From = 0, To = 0, At = 0, Speed = 26, Size = 1; // metres along the road, metres per second
	float Damage = 0, Push = 0, Wet = 0, Slide = 0;
	int32 Tower = INDEX_NONE;
	bool bForce = false;
	float Life = 0;
	TSet<int32> Done;
};

/** A tornado from the giant fan. */
struct FTornado
{
	FVector2f At = FVector2f::ZeroVector;
	int32 Road = 0, Tower = INDEX_NONE;
	float Along = 0, Radius = 500, Dps = 0, Spin = 0;
	double Until = 0;
	/** Aimed at somebody with a kite, so it follows the straight line to the tank instead of a road. */
	bool bChases = false, bAir = false;
};

struct FXpDrop
{
	static inline bool bBirdLanding = true;
	static constexpr float PickupHeight = 900.f;
	/** Leave stars within pickup range alone. A bird over a cliff can drop its star on shore. */
	static FVector BirdLanding(const FWalkGrid& Grid, const FVector& Down, float Reach);
	FVector At = FVector::ZeroVector;
	float Xp = 5, Age = 0, Fly = -1.f;
	FVector FlyFrom = FVector::ZeroVector;
	/** The water reached it once. Since then it goes up and down with it. */
	bool bAfloat = false;
	/** How much of its way to the car it does in a second. From far away it takes longer, so many of them are a stream. */
	float Pace = 4.5f;
};

/** What the menus give a round. Without one, so in tests, a round picks for itself. */
struct FRoundSetup
{
	FName Map = "Coast", Difficulty = "Medium", Car = "Buggy", Driver = "NanaNitro";
	/** Garage levels by part. */
	TMap<FName, int32> Levels;
	TArray<FName> Towers;
	/** Set by the report loader, never by the file. F1 restarts reuse this setup. */
	bool bFromMoment = false;
};

/** Things the screens react to. */
struct FRoundNews
{
	int32 Kills = 0, WaveKills = 0, TricksLanded = 0, FreeUpgrades = 0;
	FString BestTrick;
	float BestTrickWorth = 0;
	float XpEarned = 0, RoundSeconds = 0, WaveSeconds = 0;
	/** RoundSeconds is added up here. A float drops a part of every frame once a round is half an hour old: 45 seconds in four hours at 60 pictures a second. */
	double ExactSeconds = 0;
	/** When the round began, in real time. */
	double Began = -100;
	double WaveStarted = -100, WaveCleared = -100, TankHit = -100, CarHit = -100, XpGained = -100, WeaponFired = -100, TowerHit = -100, Trick = -100, Ended = -100, TankLookChanged = -100;
	FString TrickText, TrickWorth;
	/** A call that takes longer to read, such as the critics' verdict: which one, by its Trick, and how many seconds it stays. */
	double LongTrick = -1000;
	float LongStays = 0.f;
	float TrickStays() const { return LongTrick == Trick ? LongStays : 1.6f; }
	bool IsLongTrickOn(double Now) const { return LongTrick == Trick && Now - Trick < LongStays; }
	/** When a weapon last got its mini evolution, and which one. */
	double Evolved = -100;
	FName EvolvedWhat;
	FVector TankHitFrom = FVector::ZeroVector;
	/** Enemy responsible for the last health jolt. No pointer survives a crowd update. */
	FName CarHitBy;
	int32 TowerHitIndex = INDEX_NONE;
	float CarDamage = 0, TowerDamage = 0, ItemDamage = 0, TankLost = 0, CarLost = 0;
	/** Who did it, by kind of enemy. Ramming someone counts extra, as "Surfer rammed". */
	TMap<FString, float> TankBy, CarBy;
	/** Damage to surfers by weapon or kind of tower. */
	TMap<FName, float> DoneBy;
	/** What each kind of tower did. */
	TMap<FString, float> TowerBy;
	/** Damage dealt by each individual standing tower index (for determinism proof tests). */
	TMap<int32, float> DamageByTowerIndex;
	/** How often something thrown from the car hit somebody. */
	int32 ItemHits = 0;
	int32 Repairs = 0, Paid = 0, Free = 0, KnockedOut = 0, Peak = 0;
	// For the drivers' challenges, see Challenges.h
	int32 DropsTaken = 0, KnightsBeaten = 0, Landings = 0;
	TSet<int32> VisitedChestSites; // Lucky Lou counts distinct sites over the whole defense, including Continue.
	/** Surfers the car beat by driving into them. */
	int32 Rammed = 0;
	float LastAir = 0;
	bool bOnBoss = false;
	/** Sir Floats took a hit without noticing. */
	double Shielded = -100;
};

/** In two lines: what got through, and what helped. For one wave, or for the whole round. */
struct FWaveStory
{
	int32 Wave = 0;
	/** The enemy that hurt the tank most and its share of it. No name when nobody got through. */
	FName Worst;
	float WorstShare = 0, Lost = 0;
	/** The weapon or tower that did the most, and its share of all damage. */
	FName Best;
	float BestShare = 0;
	bool bTower = false;
};

/** One round on a map: waves, XP, the tank, the car's health, and the towers. Weapons are in Arsenal, chests in LootField. */
UCLASS()
class ARoundGame : public AActor
{
	GENERATED_BODY()

public:
	ARoundGame();
	virtual ~ARoundGame() override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	// ---- what a player can do
	void Restart(bool bKeepSeed = false);
	/** Counts from the next Restart() on. */
	void UseSetup(const FRoundSetup& S) { Setup = S; bSetup = bNewSetup = true; Difficulty = S.Difficulty; }
	bool HasSetup() const { return bSetup; }
	const FRoundSetup& GetSetup() const { return Setup; }
	/** A defense opened from a report can use its own XP and loot, but cannot change the player's collection. */
	bool FromMoment() const { return Setup.bFromMoment; }
	/** The tower defense mode borrows a round's crowd, towers, tank and effects to show its own game. Set before it begins to play: then nothing here starts, counts or ticks by itself, and ATideCrew says who stands where. */
	bool bStage = false;
	/** Goes up with every new round. */
	int32 Serial = 0;
	FName MapName() const;
	FName DriverName() const { return bSetup ? Setup.Driver : FName("NanaNitro"); }
	/** Whose bonus counts. The same, except for Kevin, who tries somebody else's every round. */
	FName ActingDriver() const { return Acting; }
	/** Whose bonus counts: the driver's own, or for Kevin anybody's. */
	static FName WhoActs(FName Driver, FRandomStream* Stream = nullptr);
	/** For the F1 menu: somebody else takes the wheel, right now. */
	void SwapDriver(FName Name);
	static inline bool bDriverBonus = true;
	/** From the F1 menu: how many surfers come, and how much more they take. 1 is what the data says. */
	static inline float MoreSurfers = 1.f, TougherSurfers = 1.f, TougherBosses = 1.f, TowerPower = 1.f;
	/** From the F1 menu: so many times the plain surfers, but as strong as before all together. Each of them has that much less health, hits that much softer and is worth that much less.
	    The special ones and bosses stay as they are. For a computer that has too many surfers to draw, or can take more. */
	static inline float CrowdSize = 1.f;
	/** How many of this group come, on this difficulty and with what the F1 menu says. */
	int32 HowMany(const FWaveGroup& G, int32 OfWave) const;
	/** Send scheduled groups after hunter swaps and diversions. Return extra rider capacity separately. */
	int32 PreviewArrivals(const FWaveInfo& W, TFunctionRef<void(FName, int32, int32)> Send) const;
	/** The flood: so many times the plain surfers in that wave, as strong as before all together. CrowdTimes in rules.csv, growing in from CrowdTimesFrom to CrowdTimesFull, times F1's crowd size. */
	static float CrowdTimes(int32 OfWave);
	static float FloodShare(int32 OfWave);
	/** From 0 in the waves where the flood is at its biggest to 1 at the end of the round, when the waves have thousands of their own. */
	static float FloodFalls(int32 OfWave);
	/** Health of one of the flood next to an even share: more than that while the flood is at its biggest, so the car doesn't clear them faster than they come. */
	static float FloodTough(int32 OfWave);
	/** F1: how much of the usual time the plain ones take to land once the flood is all there, and how hard a boss hits the tank in the last wave. Below 0 it's rules.csv. */
	static inline float ArrivalTry = -1.f, LastBossTry = -1.f;
	/** What one of them counts for next to the usual one, in health, hits and XP. It changes with a new wave, together with the number. */
	float OneOf(const FEnemyInfo& Who) const { return Who.bCrowd ? 1.f / FMath::Max(CrowdNow, .1f) : 1.f; }
	float CrowdNow = 1.f;
	/** F1: a harder end to try, in place of the difficulty's own numbers. 0: the difficulty's own. */
	static inline float LateHealthTry = 0.f; static inline int32 LateFromTry = 0;
	/** So many waves lead up to it, each by the same share, or surfers would take four times as much from one wave to the next. 1 is all at once. */
	static inline int32 LateOver = 4;
	/** F1: an early rise to try, in place of the difficulty's own numbers. 0: the difficulty's own. */
	static inline float GrowHealthTry = 0.f, GrowDamageTry = 0.f; static inline int32 GrowFromTry = 0, GrowFullTry = 0;
	/** Who gets to a later map has a better car and more towers by then, so everybody there has this much more health, bosses too, and hits harder by its square root.
	    It is Tougher in maps.csv, 1 on the first map, and it goes into every wave's numbers. F1 can try another one. 0: the map's own. */
	float MapTougher() const;
	static inline float MapTougherTry = 0.f;
	/** What the map adds, and the difficulty's two rises, put into a list of waves. They multiply.
	    The early one: health times GrowHealth and damage times GrowDamage from wave GrowFullWave on, growing in by equal steps from wave GrowFromWave.
	    The harder end: health times LateHealth from wave LateFromWave on, and a growing part of it in the waves right before.
	    Bosses take the wave's health number, so they get both, and endless waves start from the last wave's numbers, so they carry both along. */
	void HarderEnd(TArray<FWaveInfo>& List) const;
	/** However many surfers stand at the tank, a full one lasts at least this many seconds, so there's time to come and help. Bosses aren't held back. Below 0 it's TankLastsAtLeast in rules.csv, and 0 is no limit. */
	static inline float TankLastsFor = -1.f;
	static float TankLasts();
	/** F1: how long a full car lasts at least in a crowd. Below 0 it is the difficulty's own, 0 is no limit. */
	/** F1: what a star is worth. Below 0 the difficulty says it. */
	static inline float StarXpFor = -1.f;
	float StarXp() const { return StarXpFor >= 0.f ? StarXpFor : DifficultyInfo().StarXp; }
	static inline float CarLastsFor = -1.f;
	virtual float CarLasts() const { return CarLastsFor >= 0.f ? CarLastsFor : DifficultyInfo().CarLasts; }
	/** How many may stand in 10 metres of a road before the next group goes somewhere else or waits on the ship. 0 is no limit. */
	static inline float LandingTry = -1.f, LandNearTry = -1.f, RideInTry = -1.f, RideEarlyTry = -1.f, RideOffTry = -1.f, TankHitsTry = -1.f, ToughTry = -1.f;
	static float Try(float F1, FName Name) { return F1 >= 0.f ? F1 : FGameData::Get().Rule(Name); }
	/** 0 in a round, 1 paused, 2 in a menu that covers everything. For the music. */
	uint8 Mood = 0;
	/** The loading screen is still in front of the first pictures: the round's clock and the car wait. See FSettle. */
	bool bSettling = false;
	FName DifficultyName() const { return Difficulty; }
	const TArray<FWaveInfo>& AllWaves() const { return Waves; }
	void CheckEnd();
	bool CanStartWave() const { return Phase == ERoundPhase::Ready && !bBuilding && WaveNow < Waves.Num(); }
	void StartWave();
	/** Later waves have one road where most of them come, so there's always a big crowd somewhere. It's another one every wave. INDEX_NONE while there is none. */
	int32 MainRoad(int32 OfWave) const;
	/** The one of the wave that's on, or of the next one while nobody is there. */
	int32 MainRoad() const { return MainRoad(Phase == ERoundPhase::Ready ? WaveNow + 1 : WaveNow); }
	static float MainRoadShare() { return OnMainRoad >= 0.f ? OnMainRoad : FGameData::Get().Rule("MainRoadShare"); }
	/** Where the car has been lately, as the middle of about the last half minute, in cm. */
	FVector2f CarHaunt() const { return Haunt; }
	/** From the F1 menu. Below 0 it's the number from rules.csv. */
	static inline float OnMainRoad = -1.f;
	/** Counts down to the next wave when they start by themselves. */
	FNonstop Nonstop;
	/** When surfers and towers think, and how they glide in between. */
	FFightBeat Beat;
	/** The main roads that are decided, by wave. A wave's road is fixed when somebody first asks for it while it's the next one or the one that's on. */
	mutable TMap<int32, int32> MainRoads;
	FVector2f Haunt = FVector2f::ZeroVector;
	bool bHaunted = false;
	void SetBuilding(bool bOn);
	/** The pause menu. */
	void SetPaused(bool bOn);
	bool IsPaused() const { return bMenu; }
	/** After a pause in the middle of a fight the world waits a moment: what is left of 3, 2, 1. Zero when it runs. */
	float CountDown() const { return Waiting; }
	/** Something of its own that stood over the world has closed: it goes on, in a fight after 3, 2, 1. */
	void GoOn() { Hold(true); }
	/** From the F1 menu. */
	static inline bool bCountDown = true;
	static inline bool bWaveBreakGC = true;
	/** But not after every wave: the picture it happens in takes tens of milliseconds, and only little piles up in a wave. In seconds. */
	static inline float WaveBreakGCEvery = 120.f;
	static inline float WaveSizeShown = 0.75f;
	bool CanBuild(int32 Site, FName Type) const;
	/** Is the ground right for this kind of tower? */
	bool Fits(int32 Site, FName Type) const;
	/** Where on its place it will stand, and which way it looks. */
	FTransform Stand(int32 Site, FName Type) const;
	/** A tower built away from the squares stands so close to this one that this kind doesn't fit. Without a kind: that no other fits. Leaving is a tower that is about to move there. */
	bool IsCrowded(int32 Site, FName Type = NAME_None, const ATowerActor* Leaving = nullptr) const;
	ATowerActor* Build(int32 Site, FName Type);
	/** Away from the squares. Checks the rules once more, pays and builds. */
	/** A place in the map's list for a tower that stands there next. */
	int32 FreePlace(const FBuildSpot& Spot);
	ATowerActor* BuildAt(const FBuildSpot& Spot, FName Type);
	/** The tower's savings pay first, the player pays the rest. By itself: the tower buys it for its goal. */
	bool PayUpgrade(ATowerActor& T, int32 Path, bool bByItself = false);
	/** This upgrade becomes what the tower works towards. The same one again: no goal any more. No when it can't get there. */
	bool ToggleGoal(ATowerActor& T, int32 Path, int32 Tier);
	/** For the F1 menu: may goals spend the player's XP, and how much do they always leave? */
	static inline bool bGoalsTakeXp = false;
	static inline float GoalsLeave = 0.f;
	bool FreeUpgrade(ATowerActor& T, int32 Path);
	bool PayRepair(ATowerActor& T);
	int32 RepairPrice(const ATowerActor& T) const;
	void SetDifficulty(FName Name) { Difficulty = Name; }
	// ---- for the F1 menu and tests
	/** The numbers in data have changed under a running round. Whoever is on the island keeps their health, and waves, towers and weapons go on with the new numbers. */
	void NumbersChanged();
	/** Clears the island and gets this wave ready. */
	void SkipTo(int32 WaveNumber);
	/** Puts a crowd on the closest road, just ahead of the car. */
	const FCarInfo& CarStats() const { return CarInfo; }
	/** Health and ramming follow when the car is switched in the middle of a round. */
	void TakeCar();
	void Splash(const FVector& At, float Size);
	/** XP that came in from so many stars. Less than a whole XP waits in the bank. */
	void TakeStars(float Worth, int32 Count);
	/** A star has reached the car. */
	/** A mode can make a weapon hit somebody harder, and answer to every hit. An ordinary round does neither. */
	/** So many cm around the car the effects of weapons stay calm. 0: they look the same everywhere. */
	virtual float CalmAround() const { return 0.f; }
	virtual float CalmLeast() const { return 1.f; }
	/** Road Trip: how much of the picture one thing of the player's may fill. 0: no limit. */
	virtual float MostOfView() const { return 0.f; }
	/** Road Trip: the boss gets this share of the shots that could go at anybody, when he's in reach. */
	virtual float BossFirst() const { return 0.f; }
	/** Road Trip: how far a weapon that picks its target sees, in cm. Farther when a boss is in front of the car. */
	virtual float ReachOf(FName Pattern, float Reach) const { return Reach; }
	virtual float WeaponMore(const FSurfer& S, FName Weapon) const { return 1.f; }
	virtual void WeaponHit(FSurfer& S, FName Weapon, float Damage) {}
	virtual void WentDown(const FSurfer& S, const FDamageFrom& From) {}
	virtual void HearStar() { Noise2D("XpPickup"); }
	void DropXp(const FVector& At, float Worth) { Drops.Add({ At, Worth, 0.f, -1.f, At }); }
	/** This many surfers land at one of the open places, like in a wave. */
	void LandSurfers(int32 Count);
	/** Somebody else picks it up: everything within Reach cm, until they have at least Room. Returns how much XP that was. */
	float TakeXp(const FVector& At, float Reach, float Room);
	void DropSurfers(int32 Count, FName Enemy = "Surfer", bool bChest = false);
	/** Sends nobody else this wave, so it ends with whoever is here. */
	void SkipQueue() { Queue.Reset(); }
	/** Level of the weapon the car came with. */
	void SetWeaponLevel(int32 Level);
	/** A tower with these tiers on the closest square, whatever stood there before. */
	ATowerActor* FreeTower(FName Type, int32 TierA, int32 TierB);
	inline static bool bEndlessHealth = false;
	/** F1: the last wave is won when the final boss falls, on maps with EndBossEndsRound. Off, everybody has to be gone. */
	inline static bool bBossEndsRound = true;
	/** A round without a pick from the menu, like a test or a robot's, gets the first so many kinds. How many a player may pick is UProfile::TowerSpots. */
	inline static int32 KindsInPlay = 4;
	/** Which list of waves the next round uses: Playtest is the short one with 5, Normal the real one with 15. */
	static inline FName Mode = "Normal";
	/** The list of waves for a map: the short test everywhere, or the map's own list. */
	static FName WaveList(FName Map);
	/** The same for any list, whatever the switch says. */
	static FName WaveList(FName Map, FName Of);
	/** The list this round was started with: Normal, Playtest, or First for the tutorial. */
	FName PlayedList() const { return PlayedMode; }
	void NextDifficulty() { Difficulty = Difficulty == "Easy" ? "Medium" : Difficulty == "Medium" ? "Hard" : "Easy"; }

	// ---- called by surfers and towers
	void SurferHurt(FSurfer& S, float Real, const FDamageFrom& From);
	void SurferBeaten(FSurfer& S, const FDamageFrom& From);
	/** The splash and the sound of it. */
	void ShowBeaten(FSurfer& S, int32 Boxes);
	/** bCrowd is for the surfers who stand at the tank and hit it: together they take no more in a second than TankLasts allows. */
	void HurtTank(float Damage, const FVector& From, const FString& By = TEXT("Other"), bool bCrowd = false);
	void HurtTower(int32 Index, float Damage);
	/** One hit from an enemy. However hard it is, it never takes more than TowerHitMost of the tower's full health, so there's time to come and help. */
	void SwingAtTower(int32 Index, float Damage);
	void SwingAtCar(FSurfer& S);
	/** Where somebody flies who was rammed and is still standing. V is the car's speed, Out points from the car to him. */
	virtual FVector RamThrow(const FVector2f& V, const FVector2f& Out) const { return FVector(V.X * 0.75f + Out.X * 260.f, V.Y * 0.75f + Out.Y * 260.f, 380.f); }
	/** Who is only for those who hit the car themselves, so the cactus hug can prick them. */
	virtual void HurtCar(float Damage, const FString& By = TEXT("Other"), const FSurfer* Who = nullptr);
	void Roll(const FRollingWave& W) { Waters.Add(W); }
	void Jet(const FVector& From, const FVector& To, bool bHot);
	void IceBurst(const FVector& At, float RadiusMetres);
	void IceAge(const FVector& From);
	/** The whole map can only freeze again a while after the last time, whichever freezer does it. */
	bool IceAgeCanCome() const;
	float IceAgeRest() const;
	/** Whoever one freezer's snowmen or Ice Age held is safe from those of the other freezers for this many seconds. 0 is no rest. */
	float IceHoldRest() const;
	double LastIceAge = -1000.;
	/** From the F1 menu, in seconds. Below 0 it's the number from rules.csv. */
	static inline float IceAgeApart = -1.f, IceHoldTry = -1.f;
	/** From the F1 menu, for every freezer that can do it: how long an Ice Age lasts, and how many surfers snowmen stop. Below 0 it's the number from tower_stats.csv. */
	static inline float IceAgeLastsTry = -1.f, SnowmenHoldTry = -1.f;
	void BossSmashed(const FVector& At);
	void PlaceSnowmen(int32 Road, float Along, float Seconds);
	void FoamPuff(const FVector& At, float Power);
	void TowerReady(ATowerActor& T);
	/** Towers with a goal buy their next step as soon as their savings and the player's XP are enough for it. One at a time, the one that needs the least XP first. */
	void TowersBuy(float Dt);
	float NextBuy = 0.f;
	void TowerOut(ATowerActor& T);
	FVector2f SourceOf(const FDamageFrom& From) const;
	void Noise(FName Sound, const FVector& At, float Volume = 1.f, float Pitch = 1.f);
	/** Nearby effects share a pause across the wave. A false result lets a borrowed sound take over on older installs. */
	bool Detail(FName Family, const FVector& At, float Gap, bool bVoice = false, float Pitch = 1.f);
	bool Detail2D(FName Family, float Gap);
	void Noise2D(FName Sound, float Volume = 1.f);
	class USoundBoard* GetSounds() const;

	// ---- for weapons and loot
	/** The car's trick button. */
	FCarTrick Trick;
	void ResetTrick();
	AArsenal* Arms() const { return Weapons; }
	/** What the car throws. */
	AItemThrower* Items() const { return Thrower; }
	ALootField* Loot() const { return Chests; }
	/** The world stands still while the player picks 1 of 3. */
	void Freeze(bool bOn);
	bool IsPicking() const { return bLooting; }
	void HealCar(float By) { if (!IsOver() && By > 0.f) Health = FMath::Min(Health + By, MaxHealth); }
	/** The Fire brigade's buckets. Nothing else ever puts water back into the tank. */
	void FillTank(float By);
	/** From the towers: how much faster the weapons fire now, and how much harder they hit while the car flies. */
	float CarCharge() const;
	float FlyBonus() const;
	void DrawLoot(FPropArt& Art, float Dt);

	// ---- what everyone may look at
	float Rule(FName Name) const { return FGameData::Get().Rule(Name); }
	ABuggyPawn* Car() const { return Buggy; }
	ACrowd* Crowd() const { return Surfers; }
	AFxField* Fx() const { return Effects; }
	ATankActor* Tank() const { return WaterTank; }
	const FRoadMap& Map() const { return Roads; }
	ATowerActor* Tower(int32 Index) const { return Towers.IsValidIndex(Index) ? Towers[Index].Get() : nullptr; }
	const TArray<TObjectPtr<ATowerActor>>& AllTowers() const { return Towers; }
	FTowerArt& TowerVisuals();
	FTowerArt* TowerVisualsOrNull() const { return TowerArt.Get(); }
	const FTowerView& LastTowerView() const { return CachedTowerView; }
	/** Freezes simulation and visual animation time while AProofTest captures identical ON/OFF screenshot pairs. */
	static inline bool bFreezeVisuals = false;
	ATowerActor* TowerAt(int32 Site) const;
	int32 TowerBeside(int32 Road, float Along) const;
	int32 Seed() const { return RoundSeed; }
	const FRandomStream& Luck() const { return Dice; }
	ERoundPhase GetPhase() const { return Phase; }
	bool IsBuilding() const { return bBuilding; }
	/** Whose music and background play, for a mode without a map of its own. None is this map's. */
	virtual FName SoundPlace() const { return NAME_None; }
	/** A piece of FModeMusic or FMapMusic that plays instead of the map's. */
	virtual int32 Song() const { return INDEX_NONE; }
	/** What plays when nobody fights. */
	virtual FName CalmTune() const { return "music_build"; }
	/** Which of that place's two songs: even numbers get the second one. */
	virtual int32 SongTurn() const { return WaveNow; }
	bool IsOver() const { return Phase == ERoundPhase::Won || Phase == ERoundPhase::Lost; }
	int32 Wave() const { return WaveNow; }
	int32 WaveCount() const { return UsualWaves; }
	/** After a win the player can stay. The win is safe, whatever happens. */
	void KeepGoing();
	bool IsEndless() const { return bEndless; }
	/** Extra waves that are done. */
	int32 ExtraCleared() const { return bEndless ? FMath::Max((Phase == ERoundPhase::Ready ? WaveNow : WaveNow - 1) - UsualWaves, 0) : 0; }
	/** The wave that is running, or the next one between waves. */
	const FWaveInfo* WaveInfo() const;
	/** What a surfer of the wave that is on is worth, compared with the numbers in enemies.csv. */
	float XpShare(const FSurfer& Who) const;
	int32 RoadsOpen() const;
	/** The HUD can include spare places on incoming boards. Combat counts only definite arrivals. */
	int32 SurfersLeft(int32* Possible = nullptr) const;
	int32 SurfersInWave() const { return WaveSize; }
	float TankShare() const { return TankHealth / FMath::Max(TankMax, 1.f); }
	float TankNow() const { return TankHealth; }
	int32 TankLook() const;
	float CarHealth() const { return Health; }
	float CarMax() const { return MaxHealth; }
	float RepairWait() const;
	float RepairProgress() const { return RepairTime / FMath::Max(RepairSeconds(), 0.1f); }
	float RepairSeconds() const { return Rule("RepairSeconds") * CarInfo.RepairTime; }
	int32 WeaponLevel() const;
	/** 0 new, 1 today's, 2 fully upgraded. Counts from the next restart on. */
	int32 Stage() const { return CarStage; }
	void SetStage(int32 To) { CarStage = (To + 3) % 3; }
	/** From somebody's feet to the nearest edge of the car, in cm. Height doesn't count. */
	float GapToCar(const FVector& From) const;
	bool LostByCar() const { return bWrecked; }
	bool HasAffordable() const;
	const FDifficultyInfo& DifficultyInfo() const;
	/** A super weapon or a merged tower. The first of each kind pays garage points, once for all rounds. */
	void GiveSticker(FName What, const FString& Called);
	/** The wave that ended last. */
	const FWaveStory& LastWave() const { return Story; }
	FWaveStory WholeRound() const { return Tell({}, {}); }
	FString NameOf(const FWaveStory& S) const;
	const TArray<FXpDrop>& Stars() const { return Drops; }
	/** Every star within so many cm sets off to the car. Returns what they are worth. */
	float PullStars(const FVector& At, float Reach, int32& Count);

	int32 QueueLeft() const { return Queue.Num(); }
	/** The tower kinds of this round, in the order of their numbers. */
	const TArray<FName>& TowerKinds() const { return Kinds; }
	/** Towers help each other: longer reach and faster fire. Call after any change. */
	void LinkTowers();
	/** After splitting or selling, the tower that follows moves into the gap. */
	void RemoveTower(ATowerActor& T);
	TArray<FTornado> Tornadoes;
	int32 Xp = 0;
	/** Clamantha was sold while Xp was below zero, so the debt that stays isn't a bug. */
	bool bUsedCredit = false;
	FRoundNews News;
	/** -Round plays by itself; the screens read this to stay out of the way. */
	bool bQuiet = false;

private:
	friend class ARoadTrip;
	friend struct FTripFoes;
	friend struct FTripFolk;
	friend struct FTripSecondHalf;
	friend struct FTripMeta;
	friend struct FTripJourney;
	friend struct FTripJobs;
	friend struct FTripStunts;
	friend struct FTripSets;
	friend struct FTripSpecial;
	friend struct FTripMoney;
	friend struct FTripSave;
	friend struct FTripPages;
	friend struct FTripLadders;
	friend struct FTripDriverRanks;
	friend struct FTripDares;
	friend struct FTripHabits;
	friend struct FTripDaily;
	friend struct FTripDetours;
	friend struct FTripLaps;
	friend struct FTripSecrets;
	friend struct FTripDeals;
	friend struct FTripCurios;
	friend struct FTripCurios2;
	friend struct FBuildUndo;
	friend class AEndless; // sells and moves towers
	friend class ATideCrew; // the stage of the tower defense mode
	friend class FRoundSave;
	friend class FDustin; // sucks in all stars at once
	/** The list of waves this round uses, however the switch in F1 stands now. */
	FName PlayedMode = Mode;
	struct FGroup { double At; FName Enemy; int32 Count; int32 Road; float EscortDelay = 0.f; int32 TurnedFrom = INDEX_NONE; bool bChest = false, bRidesIn = false, bLooked = false; };
	/** Finds a landing with room for this group, and says no when there is none right now. */
	bool LandingFor(FGroup& G, const TArray<int32>& Full, float Room);
	void Fight(float Dt, float RealDt = 0.f);
	void ReleaseEscort();
	void DriveIntoSurfers(float Dt);
	void MoveWaters(float Dt);
	void MoveDrops(float Dt);
	void Garage(float Dt);
	void ParkAtTowers(float Dt);
	void TowersHelpCar(float Dt);
	void MoveTornadoes(float Dt);
	TArray<FName> Kinds;
	bool bFanGrounded = false;
	double ChargedUntil = 0, FlyUntil = 0, FlyReady = 0;
	float ChargeRate = 0, FlyDamage = 1;
	int32 LaunchedBy = INDEX_NONE;
	/** The car from the garage, with the driver's bonus and whatever the F1 menu changed. */
	/** Puts the driver in the seat and adds their bonus to the weapons. */
	void SeatDriver();
	FName Acting = "NanaNitro";
	bool bShield = false;
	FRoundSetup Setup;
	/** New from the menu, so its car counts. Starting over keeps the car you are in, also one from the F1 menu. */
	bool bSetup = false, bNewSetup = false;
	int32 SeenTuning = -1;
	bool bEndless = false;
	/** The final boss of the last wave has fallen, on a map where that wins the round. */
	bool bCrowned = false;
	int32 UsualWaves = 0;
	void AddExtraWave();
	void Lose(bool bCar);
	FWaveStory Story;
	TMap<FString, float> TankWas;
	TMap<FName, float> DoneWas;
	FWaveStory Tell(const TMap<FString, float>& Tank, const TMap<FName, float>& Done) const;
	/** Whatever held, carried or lifted the car ends here: at both ends of a round and before the next one. */
	void FreeCar();
	void DrawWater();
	void CarLanded(const struct FBuggyLanding& L, float Earned);

	UPROPERTY() TObjectPtr<ABuggyPawn> Buggy;
	TWeakObjectPtr<ABuggyPawn> TickPrereqBuggy;
	UPROPERTY() TObjectPtr<ACrowd> Surfers;
	UPROPERTY() TObjectPtr<AFxField> Effects;
	UPROPERTY() TObjectPtr<ATankActor> WaterTank;
	UPROPERTY() TArray<TObjectPtr<ATowerActor>> Towers;
	TSharedPtr<FTowerArt> TowerArt;
	FTowerView CachedTowerView;
	double TowerClock = 0.0;
	int64 LastTowerMidTick = -1, LastTowerFarTick = -1;
	TArray<TWeakObjectPtr<ABirds>> CachedBirds;
	TArray<TWeakObjectPtr<AWildlife>> CachedWildlife;
	bool bAmbientCached = false;
	UPROPERTY() TObjectPtr<USoundBoard> Sounds;
	UPROPERTY() TObjectPtr<AArsenal> Weapons;
	UPROPERTY() TObjectPtr<AItemThrower> Thrower;
	UPROPERTY() TObjectPtr<ALootField> Chests;

	FRoadMap Roads;
	TArray<FWaveInfo> Waves;
	FCarInfo CarInfo;
	FName Difficulty = "Medium";
	ERoundPhase Phase = ERoundPhase::Ready;
	bool bBuilding = false, bWrecked = false, bMenu = false, bLooting = false;
	bool bSurprisesPrepared = false;
	uint32 BuildVisit = 0;
	int32 PausedDrawFrames = 0, LastPausedSerial = -1;
	bool bLastPausedBuilding = false;
	float Waiting = 0;
	void Hold(bool bWas);
	int32 WaveNow = 0, WaveSize = 0, RoundSeed = 1, CarStage = 1;
	TArray<FGroup> Queue;
	double WaveClock = 0, RushAt = 0;

	float RiderCredit = 0.f;
	float TankHealth = 1000, TankMax = 1000, Health = 100, MaxHealth = 100, XpBank = 0;
	/** What the crowd may still take from the tank right now, and when that was counted last. */
	float TankSpare = 0.f;
	double TankSpareAt = 0.;
	/** The same for the car. */
	float CarSpare = 0.f;
	double CarSpareAt = 0.;
	double RepairReady = 0;
	float RepairTime = 0;
	bool bInGarage = false;
	TArray<FRollingWave> Waters;
	TArray<FXpDrop> Drops;
	double PickupHeard = -1.;
	struct FJet { FVector From, To; float Time; bool bHot; };
	TArray<FJet> Jets;
	struct FSnowRow { FVector At, Side; float Time, Seconds; float Yaw; };
	TArray<FSnowRow> Snow;
	TArray<struct FSurfer*> DriveScratch;
	FRandomStream Dice;
};
