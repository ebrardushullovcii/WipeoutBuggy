#pragma once

#include "CoreMinimal.h"
#include "SafeFile.h"

class ARaceDirector;
class ARoundGame;
class FJsonObject;
class UProfile;

/** One line of data/trophies.csv. In the code an achievement is a trophy, because that's shorter. */
struct FTrophy
{
	FName Name, Mode, Group;
	/** What it counts, and how many. */
	FName Stat;
	double Amount = 1.;
	/** All there are, however many that is in this version of the game. */
	bool bAll = false;
	bool bHidden = false;
	/** For Game Center, which wants points. Nobody sees them in the game. */
	int32 Points = 0;
	FString Title, What, Icon;
};

/** One line of data/boards.csv. */
struct FBoard
{
	FName Name, Kind, Of;
	FString Title;
	/** A race: milliseconds, and less is better. Endless: waves, and more is. */
	bool bTime = false;
	bool IsBetter(int32 A, int32 B) const { return bTime ? A < B : A > B; }
	FString Say(int32 Score) const;
};

/** Numbers by name. Totals say how many there are for the achievements that want them all. */
struct FTrophyNumbers
{
	TMap<FName, double> Has, Totals;
	void Put(FName Stat, double Value, double OutOf = 0.) { Has.Add(Stat, Value); if (OutOf > 0.) Totals.Add(Stat, OutOf); }
};

/**
 * All achievements: what there is, how far each one is, and which are earned. In Trophies.json beside the profile.
 * It knows nothing about Steam or the App Store. FTrophyDesk shows the signs and hands everything over to whoever is there.
 *
 * A number comes from one of two places:
 * - Provide(): a part of the game says what it has counted anyway, such as the profile's wins. What somebody did before there were achievements counts right away.
 * - Add() and Best(): what nobody counted before is counted here, per computer, so the cloud can add two of them up.
 * To add an achievement, add a line to data/trophies.csv. To count something new, call Add or Best where it happens.
 */
class FTrophies
{
public:
	static FTrophies& Get();

	// ---- the lists
	static const TArray<FTrophy>& All();
	static const FTrophy* Find(FName Name);
	static const TArray<FBoard>& Boards();
	static const FBoard* Board(FName Name);

	// ---- counting
	/** Another part of the game that has numbers. Main is the profile. They are asked whenever something may have changed. */
	static void Provide(FName Mode, TFunction<void(FTrophyNumbers&)> Ask);
	void Add(FName Stat, double More);
	void Best(FName Stat, double Value);
	/** What Add and Best have so far, on all computers together. */
	double Counted(FName Stat) const;
	double BestOf(FName Stat) const { return Bests.FindRef(Stat); }
	/** How many of Best's numbers begin like this, such as all footprints. F1 can forget them again. */
	int32 BestsLike(const FString& Begin) const;
	void ForgetBests(const FString& Begin);
	/** What the parts of the game said about this the last time they were asked. */
	double Number(FName Stat) const { return Numbers.Has.FindRef(Stat); }
	/** Looks at all numbers again, and gives what is reached. */
	void Look();
	/** From the profile, every time it's saved. */
	void ProfileSaved(const UProfile& Me);
	/** The next change of the profile comes from the F1 menu. It doesn't count as earned. */
	void NextIsF1() { bNextIsF1 = true; }
	/** While this is on, nothing counts: F1 has changed the rules of this round or race. */
	void Spoil(bool bOn) { bSpoiled = bOn && !bF1Counts; }
	bool IsSpoiled() const { return bSpoiled; }

	// ---- what there is to show
	bool Has(FName Name) const { return Earned.Contains(Name); }
	/** When, in seconds since 1970. 0 for never. */
	int64 When(FName Name) const { return Earned.FindRef(Name); }
	int32 HowMany() const;
	double Need(const FTrophy& T) const;
	/** Never more than it needs. */
	double Now(const FTrophy& T) const;
	/** "40 of 100", or nothing when it either happens or doesn't. */
	FString Progress(const FTrophy& T) const;
	/** Just earned, for the sign. Whoever shows them empties the list. */
	TArray<FName> News;
	/** So many were earned before there were achievements. One sign says so. */
	int32 Found = 0;
	/** Goes up when anything changes. */
	int32 Changes = 0;

	// ---- leaderboards: the best scores that count, and what the store has of them
	void Score(FName Board, int32 Value);
	int32 BestScore(FName Board) const { return Scores.FindRef(Board); }
	/** The next one the store doesn't have yet. */
	const FBoard* ToSend() const;
	void WasSent(FName Board, int32 Value);

	// ---- the store and the cloud
	/** The store says it's earned. */
	void Take(FName Name);
	/** Whose achievements these are, as the store calls them. False when somebody else is signed in now: then nothing is handed over. */
	bool BelongsTo(const FString& Player);
	TSharedRef<FJsonObject> ToJson() const;
	/** From another computer. Only ever adds. */
	void TakeIn(const FJsonObject& Theirs);
	/** Which computer this is. Every one counts for itself. */
	void CallMe(const FString& Device);

	// ---- the file
	/** Writes it if anything changed. Beside the game: nobody waits. */
	void Keep(bool bBeside = true);
	void Hear();
	bool IsUnsaved() const { return bDirty; }
	/** For F1: all of them are gone, on every computer. */
	void ForgetAll();
	/** For F1 and tests: gives one, whatever it takes. */
	void Give(FName Name);
	void TakeBack(FName Name);

	/** F1: rounds and changes from the F1 menu count too. */
	static inline bool bF1Counts = false;

private:
	FTrophies();
	void Read(const FJsonObject& O);
	void Earn(const FTrophy& T, bool bSay);
	void Ask();

	FSafeFile File{ TEXT("Trophies"), FSafeFile::IsTest() };
	FString Me = TEXT("here"), Owner;
	TMap<FName, int64> Earned;
	/** By computer and stat. */
	TMap<FString, TMap<FName, double>> Counts;
	TMap<FName, double> Bests;
	/** What F1 has added to the profile's numbers. */
	TMap<FName, double> Given;
	bool bGiveAll = false;
	TMap<FName, int32> Scores, Sent;
	FTrophyNumbers Numbers;
	/** Goes up with ForgetAll. A file from before that has nothing to say any more. */
	int32 Era = 0;
	bool bNextIsF1 = false, bSpoiled = false, bFirst = false, bDirty = false, bAsked = false;
};

/** Watches a round and a race for what nobody else counts. */
class FTrophyWatch
{
public:
	/** Every frame, after the challenges. Dt is game time, 0 while the world stands still. bCovered: a menu with a full picture is open, so the round is none of its business. */
	void Watch(ARoundGame& Round, float Dt, bool bCovered);
	/** Right before the race pays, and right after. */
	static void RaceEnds(const ARaceDirector& Race, bool bOtherNumbers);
	static void RaceEnded(FName Track, FName Car, bool bWon, bool bLast, int32 StyleHits, float Seconds, bool bNewBest);

private:
	int32 Serial = -1, Touched = 0, Built = 0, Up = 0, Wave = 0, IdleUp = 0, IdlePaid = 0, IdleFree = 0, Hits = 0, Dips = 0, Extra = 0;
	bool bCheated = false, bFighting = false, bIdle = false, bOver = false, bWet = false, bBoss = false;
	float Dry = 0.f, Unsaved = 0.f, Slow = 0.f;
	double Drift = 0., Metres = 0.;
};
