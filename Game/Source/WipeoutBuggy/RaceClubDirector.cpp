// What the race club's races do differently: other rules, and another end. The rest of the race is in RaceDirector.cpp.
#include "BuggyPawn.h"
#include "GameData.h"
#include "Profile.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceNet.h"
#include "RaceRival.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "SignKit.h"
#include "Trophies.h"

void ARaceDirector::Give(const FRaceSetup& To)
{
	Setup = To;
	bSetup = true;
	if (Setup.Seed > 0) Seed = Setup.Seed;
}

/** Called at every start, after everybody is back on the grid. */
void ARaceDirector::BeginRules()
{
	const FRaceRuleRow& Rules = Setup.Rules();
	if (const UProfile* Mine = UProfile::Get(this); Mine && FRaceClub::Now.For == ERaceFor::Trial) BestTime = FRaceClub::Number(*Mine, TEXT("trials"), FRaceFeel::RecordNow(Track->TrackName).ToString());
	bSettled = false;
	NextOut = Rules.OutSeconds > 0.f ? Rules.OutFirst : -1.f;
	if (Rules.Name != "Classic") { Call = Rules.Title.ToUpper() + TEXT("!"); CallSub = Rules.Line; CallAge = 0.f; LongCall = Call; }
}

void ARaceDirector::StepRules(float Step)
{
	const FRaceRuleRow& Rules = Setup.Rules();
	Hunt.Mood = Rules.Fight; Hunt.Faster = Rules.Pace * Setup.Speed().Pace * FRaceClub::ClassPace;
	if (Rules.Tank > 0.f) for (FRacer& X : Racers) if (!X.bFinished && X.Down <= 0.f) X.AddBoost(Rules.Tank * Step);
	if (NextOut < 0.f || Clock < NextOut) return;
	NextOut += Rules.OutSeconds;
	// Online the host says who was last, so that it's the same one for everybody.
	FRacer* Last = nullptr;
	int32 Left = 0;
	for (FRacer& X : Racers) if (!X.bFinished && !X.bGone) { ++Left; if (!Last || X.Place > Last->Place) Last = &X; }
	// Once somebody is home, the others may finish in peace.
	if (!Last || Left < 2 || FirstFinish >= 0.f) return;
	if (Net && !Net->IsHost()) return;
	if (Net) Net->TellSwim(*Last);
	TakeOut(*Last);
	LastOneHome();
}

/** Nobody else left on the road: that's a win, wherever the finish is. */
void ARaceDirector::LastOneHome()
{
	FRacer* One = nullptr;
	for (FRacer& X : Racers) if (!X.bFinished && !X.bGone) { if (One) return; One = &X; }
	if (One && !One->bAway && FirstFinish < 0.f && Live()) Finish(*One);
}

void ARaceDirector::TakeOut(FRacer& X)
{
	X.bGone = true;
	X.Time = Clock;
	Splash(X.Pos, 1.6f, Sign::Water, 40);
	Noise("race_wave_hit", X.Pos);
	if (X.bPlayer)
	{
		Call = TEXT("SPLASH!"); CallSub = TEXT("You were last"); CallAge = 0.f;
		EndRace();
		if (Net) X.bFinished = true; // after the pay, so it isn't one. From here on nothing happens to this car
		return;
	}
	// Like somebody who is home already: nobody meets them, hunts for them or waits for them.
	X.bFinished = true;
	X.Rival->SetGhost(true);
	X.Rival->bHold = true;
	X.Rival->SetActorHiddenInGame(true);
	Call = X.Row.Title.ToUpper() + TEXT(" IS OUT!"); CallSub = TEXT("Don't be next"); CallAge = 0.f;
}

float ARaceDirector::GetNextOut() const { return bSetup && NextOut >= 0.f && Phase == ERacePhase::Race && FirstFinish < 0.f ? FMath::Max(NextOut - Clock, 0.f) : -1.f; }

void ARaceDirector::EndSetup()
{
	const FRacer& Me = Racers[PlayerId];
	const int32 Place = Me.Place;
	const bool bHome = Me.bFinished, bWon = Place == 1 && bHome;
	int32 Total = 0;
	const auto Line = [&](const FString& Text, int32 Points) { ResultLines.Add({ Text, Points }); Total += Points; };
	if (bFoundCart) ResultLines.Add({ TEXT("Shopping cart, beside your buggy"), 0, TEXT("Unlocked!") });
	if (bTried) { ResultLines.Add({ TEXT("Started midway, so it doesn't count"), 0, TEXT("-") }); return; }
	UProfile* Mine = IsTest() ? nullptr : UProfile::Get(this);
	const FName Course2 = Track->TrackName, Record = FRaceFeel::RecordNow(Course2);
	const bool bTrial = FRaceClub::Now.For == ERaceFor::Trial, bClean = !bOtherNumbers && FRaceFeel::Counts();
	bCounted = bClean;
	if (bHome && (bTrial || Setup.IsPlain()))
	{
		const float Best = bTrial && Mine ? FRaceClub::Number(*Mine, TEXT("trials"), Record.ToString()) : bTrial ? 0.f : BestTime;
		bNewBest = bClean && (Best <= 0.f || Me.Time < Best);
		ResultLines.Add({ bNewBest && Best > 0.f ? TEXT("Your time, a new record!") : Best > 0.f && !bNewBest ? FString::Printf(TEXT("Your time. Best: %s"), *FRaceClub::ClockText(Best)) : FString(TEXT("Your time")), 0, FRaceClub::ClockText(Me.Time) });
		if (bNewBest) BestTime = Me.Time;
	}
	else if (bHome) ResultLines.Add({ TEXT("Your time"), 0, FRaceClub::ClockText(Me.Time) });
	if (!Mine) return;

	// First what the race was for, without saving. The usual pay then saves both at once, so nobody ever has one without the other.
	TArray<FName> Names;
	for (const int32 Id : Final) Names.Add(Racers[Id].bPlayer ? FName("You") : Racers[Id].Row.Name);
	const bool bCounts = !bTrial || bClean;
	bSettled = bCounts;
	FTrophyWatch::RaceEnds(*this, bOtherNumbers); // before anything is counted
	const FRaceClubPay Club = bCounts ? FRaceClub::Settle(*Mine, FRaceClub::Now, Names, bHome, Me.Time, Record) : FRaceClubPay();
	for (const FRaceClubPay::FLine& L : Club.Lines) ResultLines.Add({ L.Text, L.Points, L.Plain });
	Total += Club.Points;
	if (!bHome && !Me.bGone) { Mine->Keep(); FTrophies::Get().Look(); FTrophies::Get().Keep(); FTrophies::Get().Spoil(false); GaragePoints = Total; return; }

	const bool bBeat = bWon && Setup.Rivals > 0;
	const FPay Paid = Mine->FinishRace(Course2, bBeat, StyleHits, bNewBest && !bTrial ? Record : NAME_None, BestTime, Setup.IsPlain());
	if (bHome) FTrophyWatch::RaceEnded(Course2, Me.Car ? Me.Car->Model().Name : NAME_None, bBeat, Setup.Rivals > 1 && Place == Racers.Num(), StyleHits, Me.Time, bNewBest && !bTrial);
	else { FTrophies::Get().Look(); FTrophies::Get().Keep(); FTrophies::Get().Spoil(false); }
	const auto Pay = [](const TCHAR* Name) { return FMath::RoundToInt(FGameData::Get().Table("garage_points").Get(Name).Num("Points")); };
	if (Paid.bFirstWin) Line(TEXT("First win here"), Pay(TEXT("RaceFirstWin")));
	if (bBeat) Line(TEXT("Winning and finishing"), Pay(TEXT("RaceWin")) + Pay(TEXT("RaceFinish"))); else Line(Me.bGone ? TEXT("Getting wet") : TEXT("Finishing at all"), Pay(TEXT("RaceFinish")));
	if (Setup.Rivals > 0) Line(FString::Printf(TEXT("Style hits: %d of %d"), FMath::Min(StyleHits, Pay(TEXT("RaceMostStyleHits"))), Pay(TEXT("RaceMostStyleHits"))), Score);
	GaragePoints = Total;
}
