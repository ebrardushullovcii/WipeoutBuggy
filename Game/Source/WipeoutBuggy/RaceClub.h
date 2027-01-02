#pragma once

#include "CoreMinimal.h"
#include "RaceSetup.h"

class FJsonObject;
class UProfile;

/** What a race is driven for. Nothing is a race that the club knows nothing about: a test's or a report's. */
enum class ERaceFor : uint8 { Nothing, Cup, Trial, Duel, Daily, Free };

/** A cup: a few races in a row with points for every place. A row of data/race_cups.csv. */
struct FRaceCupRow
{
	struct FLeg { FName Course, Rule = "Classic"; };
	FName Name, Needs;
	FString Title, Line;
	TArray<FLeg> Legs;
	/** Garage points for first, second and third, and what the first place still brings every other time. */
	int32 Prize[4] = {}, Again = 0;
	static const TArray<FRaceCupRow>& All();
	static const FRaceCupRow* Of(FName Name);
};

/** One of the Tank Chasers, alone. A row of data/race_duels.csv, from the easiest to the hardest. */
struct FRaceDuelRow
{
	FName Rival, Course, Class;
	int32 Stake = 0;
	FString Dare, Won;
	static const TArray<FRaceDuelRow>& All();
	static const FRaceDuelRow* Of(FName Rival);
};

/** What somebody is called at the club, by how many stamps are on their card. data/race_ranks.csv. */
struct FRaceRankRow
{
	FString Title, Line;
	int32 Stamps = 0, Prize = 0;
	static const TArray<FRaceRankRow>& All();
};

/** A cup that somebody is in the middle of. It waits in the save until its last race is driven and its prize is taken. */
struct FRaceCupRun
{
	FName Cup, Class = "Salty";
	/** How many of its races are done, and how many of them may still be driven again. */
	int32 Done = 0, Again = 0;
	/** The places of everybody in every race so far. The player is "You". */
	TMap<FName, TArray<int32>> Places;
	bool IsOn() const { return !Cup.IsNone(); }
	bool IsOver() const;
};
struct FRaceStanding { FName Who; int32 Points = 0, Last = 0; };

/** What a race brought on top of its usual pay, as lines for the sign at the end. */
struct FRaceClubPay
{
	struct FLine { FString Text; int32 Points = 0; FString Plain; };
	TArray<FLine> Lines;
	int32 Points = 0;
};

/** A race and what it is driven for. Name is the cup, the duel's rival or the course. */
struct FRaceStart { ERaceFor For = ERaceFor::Nothing; FName Name; FRaceSetup Setup; };

/**
 * The race club: races as a game of their own, next to defending the tank. Cups, time trials, duels with the seven Tank Chasers, a race for every day, and any race you like.
 * What somebody has done there stands in the player's save under "raceClub". Maps open without any race.
 * docs/race-club.md has the whole of it.
 */
struct FRaceClub
{
	using FStart = FRaceStart;
	/** From the menus to the race's level. The level takes it when it opens. */
	static inline TOptional<FStart> Next;
	/** -RaceClub=Trial:SaltRush, -RaceClub=Duel:Lime or -RaceClub=<a race in one line>, for a race test without the menus. Nothing without it. */
	static FStart Asked();
	/** The race that is loaded. Nothing for a test's own race or one from a report. */
	static inline FStart Now;
	static bool IsOn() { return Now.For != ERaceFor::Nothing; }

	// ---- F1, page "Race club"
	static inline bool bAllOpen = false, bGhost = true;
	static inline float ClassPace = 1.f, MedalTime = 1.f;
	/** Days from today, to look at other races of the day. */
	static inline int32 DayOff = 0;
	/** How many second tries a new cup has. */
	static inline int32 MostAgain = 2;
	/** The car of this race has something from the garage on it. A cup without any of that leaves a footprint. */
	static inline bool bShoes = false;

	// ---- what is on the card
	static int32 Mark(const UProfile& P, const FString& Key);
	static void SetMark(UProfile& P, const FString& Key, int32 To);
	static float Number(const UProfile& P, const TCHAR* Part, const FString& Key);
	static void SetNumber(UProfile& P, const TCHAR* Part, const FString& Key, double To);
	/** The best place in a cup: 3 for gold, 2, 1, or 0. With no class the best of all of them. */
	static int32 Trophy(const UProfile& P, FName Cup, FName Class = NAME_None);
	static int32 Medal(const UProfile& P, FName Course);
	static bool HasBeaten(const UProfile& P, FName Rival) { return Mark(P, TEXT("duel.") + Rival.ToString()) > 0; }
	static int32 Stamps(const UProfile& P);
	static int32 MostStamps();
	/** Which rank these stamps make, as a row of data/race_ranks.csv. */
	static int32 RankOf(int32 Stamps);

	// ---- what is open
	static bool IsCupOpen(const UProfile& P, const FRaceCupRow& Cup);
	static bool IsDuelOpen(const UProfile& P, int32 Row);
	/** Time trials and free races are open where somebody has raced before, and on the road to every map they have. */
	static bool IsCourseOpen(const UProfile& P, FName Course);

	// ---- cups
	static FRaceCupRun Run(const UProfile& P);
	static void KeepRun(UProfile& P, const FRaceCupRun& Run);
	static void BeginCup(UProfile& P, FName Cup, FName Class);
	static void DropCup(UProfile& P);
	static int32 PointsFor(int32 Place);
	/** Everybody with their points, best first. Races is how many of them count, all of them by default. */
	static TArray<FRaceStanding> Standings(const FRaceCupRun& Run, int32 Races = -1);
	static int32 PlaceIn(const FRaceCupRun& Run);
	static FStart CupRace(const FRaceCupRun& Run);
	/** The last race of the cup or the one that's on is driven once more, if there is one left to spare. */
	static bool DriveAgain(UProfile& P, bool bFinished);
	/** Leaving a race of the cup through the menu costs a second try, or it would be one for free. With none left the race counts, with the player in last place. Order is who is where right now. Saves. */
	static void LeaveRace(UProfile& P, const TArray<FName>& Order);
	/** After the last race: the trophy and its points, once. Empty when there is nothing to take. Saves. */
	struct FPrize { FName Cup, Class; int32 Place = 0, Points = 0, Trophy = 0; bool bBetter = false; TArray<FRaceStanding> Table; };
	static TOptional<FPrize> TakePrize(UProfile& P);

	// ---- the others
	static FStart TrialRace(FName Course);
	/** The time for gold, silver and bronze (3, 2, 1) on this course as it is driven now, in seconds. 0 where none was measured. */
	static float MedalSeconds(FName Course, int32 Medal);
	static FName TrialRecord(FName Course);
	static float TrialBest(const UProfile& P, FName Course) { return Number(P, TEXT("trials"), TrialRecord(Course).ToString()); }
	static FStart DuelRace(const FRaceDuelRow& Duel);
	/** Days since 1970, in the world's own time, so that everybody has the same race. */
	static int32 Today();
	static FStart DailyRace(int32 Day);
	static bool DroveToday(const UProfile& P) { return Mark(P, TEXT("daily.day")) == Today(); }

	/** After a race, before it's paid and saved: writes down what it was for. Order is everybody's name from first to last, the player is "You". */
	static FRaceClubPay Settle(UProfile& P, const FStart& Of, const TArray<FName>& Order, bool bFinished, float Seconds, FName Record);
	/** What a rank that was just reached pays, and its line. */
	static void PayRank(UProfile& P, FRaceClubPay& Pay);

	static FString TitleOf(const FStart& S);
	static FString ClockText(float Seconds);
	static const TCHAR* MedalWord(int32 Medal);
};
