#pragma once

#include "CoreMinimal.h"
#include "SafeFile.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Profile.generated.h"

class ARoundGame;
struct FDataRow;

/** What a player brings to a round. Remembered, so the next one starts with a few presses of Enter. */
struct FMenuPick
{
	/** Medium until somebody picks another one, then whatever they played last. The tutorial is on Easy and leaves this alone, see FTutorial::Pick. */
	FName Map = "Coast", Difficulty = "Medium", Driver = "NanaNitro", Car = "Buggy";
	TArray<FName> Towers;
};

/** How a round ended, in the words of data/garage_points.csv. */
struct FRoundResult
{
	FName Map = "Coast", Difficulty = "Medium";
	/** Waves cleared, and how many the round has. More than that is endless. */
	int32 Cleared = 0, Waves = 0;
	bool bWon = false, bMidBoss = false, bEndBoss = false;
	/** The tutorial. It's no win on the map: no star, no record and no race. */
	bool bShort = false;
	int32 Kills = 0, Flips = 0;
	float Seconds = 0;
	/** The car had several weapons and none near its last level, see FLoadout::IsSpreadThin. */
	bool bSpreadThin = false;
};

struct FPay
{
	int32 Points = 0, Before = 0;
	bool bFirstWin = false, bBestWave = false, bBestTime = false;
	/** Stars on this map before and after, bit by bit: easy, medium, hard, endless. */
	int32 StarsBefore = 0, Stars = 0;
	/** What the new stars opened, by its name in data/unlocks.csv. */
	TArray<FName> Opened;
};

/** The next level of a part in the garage. */
struct FGarageOffer
{
	FName Part;
	/** The level it would become, 0 when it's finished. */
	int32 Level = 0, Cost = 0;
	FString What;
};

/** Everything the player keeps between rounds. Saved the moment it changes, see SafeFile.h. */
UCLASS()
class UProfile : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	static UProfile* Get(const UObject* Anything);
	static const TArray<FName>& Parts();
	static constexpr int32 MostLevels = 10;

	// ---- points and the garage
	int32 Points() const { return Bank; }
	int32 Level(FName Car, FName Part) const;
	/** All parts of a car, the way FGameData::Car wants them. */
	TMap<FName, int32> Levels(FName Car) const;
	FGarageOffer Offer(FName Car, FName Part) const;
	/** The cheapest thing to buy next, whether you have the points or not. */
	FGarageOffer Cheapest(FName Car) const;
	int32 CanAfford(FName Car) const;
	bool Buy(FName Car, FName Part);
	/** What a car costs, from data/cars.csv. */
	static int32 PriceOf(FName Car);
	/** A car from data/secret_cars.csv that this player hasn't found yet. The menus don't mention it. */
	bool IsSecret(FName Car) const;

	/** False when it's too expensive, already yours, or not in the game yet. */
	bool BuyCar(FName Car);

	// ---- what is open. "In the game" means it can really be used, whatever the player owns
	bool Owns(FName Kind, FName Name) const;
	static bool InGame(FName Kind, FName Name);
	/** Cars that count as finished, for tests of the shop. */
	static inline TSet<FName> Pretend;
	bool CanUse(FName Kind, FName Name) const { return InGame(Kind, Name) && Owns(Kind, Name); }
	void Unlock(FName Kind, FName Name);
	/** The same for what was earned in another mode. Nobody paid for it, so it must never count as points that were spent. */
	void UnlockFree(FName Kind, FName Name);
	/** How far a driver's challenge is: a total, or the best round so far. Keep() writes it down. */
	float Challenge(FName Driver) const { return Challenges.FindRef(Driver); }
	void SetChallenge(FName Driver, float To) { Challenges.Add(Driver, To); }
	void Keep() { Save(); }
	/** The same in the middle of a round, where nobody waits for the disk: the files are written beside the game, see SaveWriter.h. */
	void KeepBeside() { Save(true); }
	/** The driver is yours, and gets an entrance as soon as the round is over. */
	void WelcomeDriver(FName Driver);
	const TArray<FName>& NewDrivers() const { return Welcome; }
	void Met(FName Driver);
	bool HasWon(FName Map, FName Difficulty = NAME_None) const;
	/** Four stars for each map: easy, medium, hard, and five waves of endless. A harder win counts for the easier ones too. Bit by bit. */
	int32 StarsOn(FName Map) const;
	int32 Stars() const;
	/** All the stars there are, on every map together. */
	static int32 MostStars();
	static constexpr int32 EndlessForStar = 5;
	/** The next milestone in this run, in extra waves. Zero once it has been reached. */
	static int32 EndlessGoal(int32 Best, int32 Cleared)
	{
		const int32 Goal = Best < EndlessForStar ? EndlessForStar : Best + 1;
		return Cleared < Goal ? Goal : 0;
	}
	int32 BestExtra(FName Map) const { return Extras.FindRef(Map); }
	/** A map opens with enough stars on the one before it. One rule for all of them, from data/rules.csv or the F1 menu. */
	static int32 StarsForMap();
	static inline int32 MapStars = 0;
	bool HasWonRace(FName Race) const { return RacesWon.Contains(Race); }
	/** How many are still missing. */
	int32 StarsToOpen(FName Map) const;
	/** The map that has to be won for this one, nothing for the first. */
	static FName MapBefore(FName Map);
	/** How many stars a tower takes, 0 when it's there from the start. */
	static int32 StarsForTower(FName Tower);
	/**
	 * How many kinds of towers fit into a round right now. The first ones are there from the start, the others open with stars: the TowerSpot rows of data/unlocks.csv.
	 * A player may bring fewer, but at least one.
	 */
	int32 TowerSpots() const;
	/** The most there can ever be: TowerKinds in data/rules.csv, or the F1 menu. Every screen lays itself out for this number, so it's the one place to change it. */
	static int32 MostTowerSpots();
	/** The stars the spot with this number takes, counted from 1. 0 when it's open from the start. */
	static int32 StarsForSpot(int32 Spot);
	/** From the F1 menu: another number than the table's, and every spot open without stars. */
	static inline int32 SpotsAsked = 0;
	static inline bool bAllSpots = false;
	/** The next thing stars will open, or nothing. */
	const FDataRow* NextForStars() const;
	/** Best wave and fastest win, 0 when there is none. */
	int32 BestWave(FName Map, FName Difficulty) const;
	float BestSeconds(FName Map, FName Difficulty) const;
	/** Rounds started from the menu. 0 means the player is new. */
	int32 Rounds() const { return Played; }
	int32 AllKills() const { return Kills; }
	int32 AllFlips() const { return Flips; }
	/** Goes up with every end of a round that pays, endless ones too. A saved round knows it, so one that was paid already never counts as waiting. Nobody sees it: Rounds() is what was played. */
	int32 Payouts() const { return Played + EndlessPaid - PlayedElsewhere; }
	/** Until the payout reaches disk, the last checkpoint is still the player's way back. */
	bool PayoutPending() const { return Payouts() != SavedPayouts; }

	// ---- the gentler first hour, see FirstHour.h. Only for a save that was empty while its switch was on
	/** This save started that way. It still plays as always while the switch is off. */
	bool IsNewStart() const;
	/** Started that way, and the switch is on. */
	bool IsGentle() const;
	/** The tutorial and the first map only. Even a loss puts that map in Records. */
	bool BeforeFirstMapResult() const { return IsGentle() && !Records.Num(); }
	/**
	 * The first garage points and the first new tower are still to come. They come once, all of them, with whatever happens first:
	 * the tutorial ends, won or not, it's skipped, or a whole round ends. So nobody has to play it for them, and nobody gets them twice.
	 */
	bool OwesStart() const { return !bShortDone && (bGentle || IsFresh()); }
	/** Those points. 0 once they came. */
	int32 StartPoints() const;
	/** What a round that ends like this pays right now, apart from a win. */
	int32 WouldPay(const FRoundResult& R) const { return R.bShort ? StartPoints() : PointsFor(R, false) + (IsGentle() ? StartPoints() : 0); }
	/** Play on the title asks once whether to play the tutorial first. */
	bool OffersTutorial() const;
	/** The question was answered, or the tutorial was started without it. It never comes again. */
	void AnswerOffer();
	/** Answers the question, and hands over what the tutorial would have brought. */
	FPay SkipTutorial();
	/** First guaranteed unlock if the current defense ends without a win, or the tutorial is skipped. */
	FName EarlyGift() const;
	/** After the round that just ended, the results offer the same map on Easy. Only a new start that keeps losing on Medium or Hard and has never won gets it, and only a few times. */
	bool OffersEasy() const { return bTipNow; }
	/** The results page has shown it. Only then it counts as one of the few, so a round that was left never uses one up. */
	void SawEasyTip();
	int32 EasyTipsSeen() const { return TipsSeen; }
	/** After the round that just ended, the results say to finish one weapon first. Once in a save that has never won, after a loss where that was the trouble. */
	bool OffersFinishTip() const { return bFinishNow; }
	/** The results page has shown it. Only then it's used up. */
	void SawFinishTip();
	bool HasSeenFinishTip() const { return bFinishSeen; }

	enum class EBuildLesson : uint8 { Place = 1, Select = 2, Idle = 4 };
	bool KnowsBuild(EBuildLesson Lesson) const { return (BuildLessons & static_cast<int32>(Lesson)) != 0; }
	void LearnedBuild(EBuildLesson Lesson);

	// ---- earning
	FPay FinishRound(const FRoundResult& R, const ARoundGame* Source = nullptr);
	/** The extra waves after a win. The win itself was paid already. */
	/** Garage points from chests, paid while the round goes on. Total is what this round has had so far, so going on from an older save never pays the same ones twice. Returns what came in. */
	int32 PayChests(int32 Seed, int32 Total);
	FPay FinishEndless(FName Map, FName Difficulty, int32 Extra);
	static int32 PointsForExtra(int32 Extra, FName Difficulty);
	/** For the race: pays. bPlain is for a race with the usual rules and seven rivals, which also counts as a win here. */
	FPay FinishRace(FName Race, bool bWon, int32 StyleHits, FName Record = NAME_None, float SecondsTaken = 0.f, bool bPlain = true);
	/** What the race club keeps in this file, see RaceClub.h. Whoever changes it calls Keep(), or leaves that to the next payment. */
	TSharedPtr<FJsonObject> Club() const;
	void Earn(int32 More) { Bank += More; Earned += More; }
	static int32 PointsFor(const FRoundResult& R, bool bFirstWin);
	/** The first time with this super weapon or merged tower. Pays at once and says how much, or 0 when it isn't the first time. */
	int32 GiveSticker(FName What);
	int32 Stickers() const { return Album.Num(); }
	bool HasSticker(FName What) const { return Album.Contains(What); }
	/** Reads a round that is over, or that the player leaves. */
	static FRoundResult Read(const ARoundGame& Round, FName Map);

	const FMenuPick& Loadout() const { return Choice; }
	/** The number keys for this map, falling back to the last choice anywhere. */
	TArray<FName> TowersFor(FName Map) const;
	/** Browsing, the garage and F1 also remember choices, but don't assign a team to a map. */
	void Choose(const FMenuPick& L, bool bRememberTowers = false);
	static inline bool bMapTowers = true;

	/** Other computers have left something new in the cloud. Only without a round running. True when something came in. */
	bool TakeInCloud();
	/** What the garage and the cars of this save have cost, for the cloud: points that were spent are still points that were earned. */
	static double CostOf(const FJsonObject& Root);

	// ---- for the F1 menu
	/** Before the F1 menu changes anything here: puts a copy of the real save aside, once each time the game runs. */
	void KeepCopy();
	/** How many entries the saved file has under this name. For tests. */
	int32 InFile(const TCHAR* Field) const;
	void SetPoints(int32 To);
	void ForgetStickers();
	void UnlockEverything();
	void WinMap(FName Map, FName Difficulty);
	void SetStars(int32 Many);
	/** Everybody but Nana has to be earned again. */
	void LockDrivers();
	/** Back to the buggy alone. The upgrades stay, in case a car comes back. */
	void ReturnCars();
	/** Starts from nothing. The old file stays in the folder under another name. */
	void StartFresh();

	/** The last try to write the file failed. It's tried again every few seconds, and the menus say so until it works. */
	bool bUnsaved = false;
	bool HasUnwrittenProgress() const;
	/** Keep failed records with the player across restarts and level changes. */
	void RememberTime(FName Track, float SecondsTaken);
	float RaceTime(FName Track) const;
	void TryAgain(float RealDt);
	/** Something the player should know about the file, shown once on the title. */
	FString Notice;
	/** Goes up with every change, so screens can react. */
	int32 Changes = 0;

private:
	/** With bWritesBeside it comes back before the files are written. Everywhere else the game waits: in the garage, at the end of a round and when leaving. */
	void Save(bool bWritesBeside = false);
	/** What the writer has to say, once it's done. */
	void Hear();
	void ReadAll();
	void Fix();
	void FilterTowers(TArray<FName>& Towers) const;
	/** Nothing was ever played, earned, bought or opened. */
	bool IsFresh() const;
	/** An empty save becomes a new start while the switch is on. Nothing else ever does. */
	void Adopt();
	/** A new start that goes on playing with the switch off is a save like any other from then on. It keeps everything it has. */
	void Settle();
	friend class FRoundSave; // The endless checkpoint carries the unlock count from the win.
	FPay FinishShort(const FRoundResult& R, bool bOwed);
	/** Rounds that count for the guaranteed unlocks. Skipping the tutorial counts like playing it. */
	int32 GiftsUsed() const { return Played + (bSkipped ? 1 : 0); }
	/** For a new start, in place of Compare: what this round brings, a few things at a time. Most below zero hands over everything the stars have earned. */
	void HandOut(FPay& Pay, FName Map, int32 Most);
	/** After a lost whole round: counts it, and decides whether the tip about Easy comes now. */
	void WeighTip(const FRoundResult& R);
	bool bGentle = false, bShortDone = false, bOffered = false, bSkipped = false, bTipNow = false, bTipOwed = false, bFinishNow = false, bFinishOwed = false, bFinishSeen = false;
	int32 BuildLessons = 0;
	int32 ShortPlayed = 0, GivenNow = 0, LostInRow = 0, TipsSeen = 0;

	TUniquePtr<FSafeFile> File;
	/** The file as it was read. Things this version doesn't know stay in it. */
	TSharedPtr<FJsonObject> Raw;
	bool bCopied = false;

	int32 SavedPayouts = 0;
	/** Rounds that other computers have played and the cloud brought here. A round that waits on this one doesn't know about them. */
	int32 PlayedElsewhere = 0;
	int32 Bank = 0, Played = 0, Wins = 0, Kills = 0, Flips = 0, Earned = 0, EndlessPaid = 0;
	/** The last round that paid garage points from chests, by its seed, and how many. */
	int32 ChestRound = 0, ChestPaid = 0;
	float Seconds = 0, SinceTry = 0, TextMs = 0;
	bool bWroteBeside = false;
	TMap<FName, TMap<FName, int32>> Garage;
	/** By kind: Car, Driver, Tower, Map. */
	TMap<FName, TSet<FName>> Open;
	/** Of is how many waves that round had: five short waves aren't a record for fifteen. */
	struct FRecord { bool bWon = false; int32 Wave = 0; float Seconds = 0; int32 Of = 0; };
	/** By map and difficulty. */
	TMap<FName, TMap<FName, FRecord>> Records;
	TSet<FName> RacesWon;
	TMap<FName, float> PendingTimes;
	void RetryTimes();
	/** Super weapons and merged towers the player has had. */
	TSet<FName> Album;
	/** Most extra waves by map. */
	TMap<FName, int32> Extras;
	/** Notes in Pay what the difference in stars opened. */
	void Compare(FPay& Pay, FName Map, int32 Before) const;
	void AddMaps(FPay& Pay, FName Map) const;
	TMap<FName, float> Challenges;
	/** Unlocked, but not introduced yet. */
	TArray<FName> Welcome;
	FMenuPick Choice;
};
