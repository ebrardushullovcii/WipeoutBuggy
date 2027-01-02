// Tests and before/after measurements for Road Trip bosses' second halves.
//   play tripmore <repo> secondhalf          runs all functional, escape-room, damage-cap and TripSave tests
//   play tripmore <repo> secondhalf_measure  measures length, hits and dodgeable share per boss and level before vs after
#include "TripMore.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "LootField.h"
#include "SafeFile.h"
#include "TripBot.h"
#include "TripFoes.h"
#include "TripSave.h"
#include "TripSecondHalf.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace
{
	/** Conservative max escape distance (in metres) from inside a danger to its nearest safe edge. */
	float MaxEscapeMetres(const FTripDanger& D)
	{
		if (D.Kind == FTripDanger::EKind::Circle) return D.Radius * .01f;
		if (D.Kind == FTripDanger::EKind::Lane) return D.Radius * .01f;
		if (D.Kind == FTripDanger::EKind::Donut) return FMath::Max(0.f, D.Radius - D.Length) * .005f;
		if (D.Kind == FTripDanger::EKind::Cone) return FMath::Min(D.Radius * .01f, D.Radius * .01f * FMath::Sin(FMath::Min(D.Length, UE_PI * .5f)));
		// Front is cleared by boost or jump, or moving radially out.
		return 4.f;
	}

	/** Slowest car in data/cars.csv is Lawnmower (11.0 m/s top speed). Require escape speed <= 7.0 m/s for generous room. */
	bool EscapableBySlowestCar(const FTripDanger& D)
	{
		if (D.bToy) return true;
		const float Warn = float(D.Lands - D.Born);
		if (Warn < .55f) return false;
		return MaxEscapeMetres(D) / Warn <= 7.0f;
	}

	FTripBoss* FindBoss(ARoadTrip& T, int32 Id)
	{
		for (FTripBoss& B : T.Enemies().Alive) if (B.Id == Id) return &B;
		return nullptr;
	}
}

static FTripMore SecondHalfSuite("secondhalf", [](FTripCheck& Say)
{
	FTripBook::Get().Forget();
	FTripSave::Forget();
	TripSettings::bBossSecondHalf = true;
	TripSettings::SecondHalfWarn = 1.f;
	TripSettings::SecondHalfPower = 1.f;

	// 1. Every boss in trip_bosses.csv has a valid row in trip_second_half.csv.
	ARoadTrip* Base = Say.Open(41);
	if (!Base) { Say(false, "trip opens"); return; }
	Say.Drive(Base, .2f);
	const TArray<FTripBossInfo>& AllBosses = Base->Enemies().Bosses;
	int32 RowsFound = 0;
	for (const FTripBossInfo& Info : AllBosses)
	{
		const FTripSecondHalfInfo* Row = FTripSecondHalf::Info(Info.Name);
		if (Row && FMath::IsNearlyEqual(Row->Trigger, .5f, .01f) && !Row->Title.IsEmpty() && !Row->Hint.IsEmpty() && !Row->Sound.IsNone() && Row->Warn >= 1.2f)
			++RowsFound;
	}
	Say(AllBosses.Num() == 10 && RowsFound == 10, "all 10 bosses have complete rows in data/trip_second_half.csv");

	// 2. Every boss triggers second half once at <= 50% HP, places escapable ground warnings, and responds to driving.
	int32 Triggered = 0, EscapableAll = 0, AnsweredAll = 0;
	for (int32 Bi = 0; Bi < AllBosses.Num(); ++Bi)
	{
		const FName BossName = AllBosses[Bi].Name;
		ARoadTrip* T = Say.Open(50 + Bi);
		if (!T) { Say(false, "trip opens for boss"); return; }
		Say.Drive(T, .5f);
		TripSettings::BossPeriod = 1e9f;
		T->CallBoss(BossName);
		const int32 Id = T->BossId;
		FSurfer* S = T->Crowd()->Find(Id);
		FTripBoss* B = FindBoss(*T, Id);
		if (!S || !B) { Say(false, "boss spawned"); continue; }

		// Above 50%: second half must not trigger.
		S->Health = S->MaxHealth * .65f; B->Health = S->Health;
		Say.Drive(T, .3f);
		S = T->Crowd()->Find(Id); B = FindBoss(*T, Id);
		const bool bNotEarly = S && B && !B->SecondHalf.bActive;

		// Drop to 48%: second half triggers once.
		const int32 DangersBefore = T->Enemies().Dangers.Num();
		S->Health = S->MaxHealth * .48f; B->Health = S->Health;
		Say.Drive(T, .25f);
		S = T->Crowd()->Find(Id); B = FindBoss(*T, Id);
		const bool bDidTrigger = S && B && B->SecondHalf.bActive;
		if (bNotEarly && bDidTrigger) ++Triggered;

		// Check all dangers placed by this boss are escapable by Lawnmower (slowest car).
		bool bRoomOk = true;
		int32 NewDangers = 0;
		for (int32 i = DangersBefore; i < T->Enemies().Dangers.Num(); ++i)
		{
			const FTripDanger& D = T->Enemies().Dangers[i];
			if (D.Owner != Id) continue;
			++NewDangers;
			if (!EscapableBySlowestCar(D)) bRoomOk = false;
		}
		if (bRoomOk && NewDangers > 0) ++EscapableAll;

		// Drive into the boss's interactive second-half answer and verify it responds.
		bool bAns = false;
		if (S && B)
		{
			const auto PlaceDrive = [&](const FVector2f& Target, const FVector2f& Dir)
			{
				const FVector2f From = Target - Dir * 450.f;
				T->Car()->PlaceAt(FVector(From.X, From.Y, T->FloorAt(From) + 80.f), FVector(Dir.X, Dir.Y, 0.f));
				for (int32 k = 0; k < 60; ++k)
				{
					T->Car()->AutoInput = FBuggyInput(); T->Car()->AutoInput.Throttle = 1.f; T->Car()->AutoInput.bBoost = true;
					T->Car()->bAutoDrive = true;
					T->HealCar(T->CarMax());
					if (T->IsPicking()) T->Choose(0);
					Say.World->Step(1.f / 60.f);
				}
			};
			if (BossName == "SurfVan")
			{
				const FVector2f Fwd = B->SecondHalf.Dir[0].GetSafeNormal();
				const FVector2f Ramp = B->SecondHalf.Spot[0];
				double PeakZ = 0.;
				const FVector2f From = Ramp - Fwd * 550.f;
				T->Car()->PlaceAt(FVector(From.X, From.Y, T->FloorAt(From) + 80.f), FVector(Fwd.X, Fwd.Y, 0.f));
				for (int32 k = 0; k < 75; ++k)
				{
					T->Car()->AutoInput = FBuggyInput(); T->Car()->AutoInput.Throttle = 1.f; T->Car()->AutoInput.bBoost = true;
					T->Car()->bAutoDrive = true;
					T->HealCar(T->CarMax());
					if (T->IsPicking()) T->Choose(0);
					Say.World->Step(1.f / 60.f);
					const FVector P = T->Car()->GetActorLocation();
					PeakZ = FMath::Max(PeakZ, P.Z - T->FloorAt(FVector2f(float(P.X), float(P.Y))));
				}
				B = FindBoss(*T, Id);
				bAns = B && B->SecondHalf.Answered > 0 && PeakZ > 350.;
			}
			else if (BossName == "BigBrenda")
			{
				for (int32 e = 0; e < 3; ++e)
				{
					B = FindBoss(*T, Id);
					if (B && B->SecondHalf.bAlive[e]) PlaceDrive(B->SecondHalf.Spot[e], FVector2f(1.f, 0.f));
				}
				B = FindBoss(*T, Id);
				bAns = B && B->SecondHalf.Answered > 0 && !B->SecondHalf.bAlive[0] && !B->SecondHalf.bAlive[1] && !B->SecondHalf.bAlive[2];
			}
			else
			{
				const FVector2f Spot = B->SecondHalf.Spot[0];
				const FVector2f Dir = (Spot - FVector2f(float(T->Car()->GetActorLocation().X), float(T->Car()->GetActorLocation().Y))).GetSafeNormal();
				PlaceDrive(Spot, Dir.IsNearlyZero() ? FVector2f(1.f, 0.f) : Dir);
				B = FindBoss(*T, Id);
				bAns = B && B->SecondHalf.Answered > 0;
			}
		}
		if (bAns) ++AnsweredAll;
		else std::printf("      boss %s did not register driving answer\n", ToUtf8(*BossName.ToString()).c_str());
	}
	Say(Triggered == 10, std::to_string(Triggered) + " of 10 bosses trigger second half at <= 50% HP and not above");
	Say(EscapableAll == 10, std::to_string(EscapableAll) + " of 10 bosses place ground warnings escapable by Lawnmower (11 m/s)");
	Say(AnsweredAll == 10, std::to_string(AnsweredAll) + " of 10 bosses respond to their driving answer");

	// 3. CuckooKlaus turns time back ONCE and never twice, and survives TripSave leave-and-continue without rewinding again.
	{
		FTripSave::Forget();
		ARoadTrip* T = Say.Open(91);
		Say.Drive(T, 22.f); // past the 20s minimum for FTripSave::Keep
		TripSettings::BossPeriod = 1e9f;
		T->CallBoss("CuckooKlaus");
		const int32 Id = T->BossId;
		FSurfer* S = T->Crowd()->Find(Id);
		FTripBoss* B = FindBoss(*T, Id);
		const float Half = S->MaxHealth * .48f;
		S->Health = Half; B->Health = Half;
		Say.Drive(T, .2f);
		S = T->Crowd()->Find(Id); B = FindBoss(*T, Id);
		const bool bRewoundOnce = S && B && B->SecondHalf.bActive && B->SecondHalf.bRewound && S->Health > Half + S->MaxHealth * .05f && S->Health <= S->MaxHealth * .63f;
		Say(bRewoundOnce, "CuckooKlaus rewinds health once at half health (bounded <= 62%)");

		// Drop below 50% again: must NOT rewind a second time.
		const float Low = S->MaxHealth * .42f;
		S->Health = Low; B->Health = Low;
		Say.Drive(T, .3f);
		S = T->Crowd()->Find(Id);
		Say(S && S->Health <= Low + 1.f, "CuckooKlaus does not rewind a second time");

		// Save and reload mid-second-half.
		const bool bKept = FTripSave::Keep(*T) && FTripSave::Has();
		Say(bKept, "trip saved mid-second-half");
		FTripSave::GoOnNext();
		ARoadTrip* R = Say.Open(92);
		Say.Drive(R, .3f);
		const FTripBoss* Resumed = R->BossId ? FindBoss(*R, R->BossId) : nullptr;
		const FSurfer* ResumedS = R->BossId ? R->Crowd()->Find(R->BossId) : nullptr;
		const bool bRestored = Resumed && ResumedS && ResumedS->Info->Name == "CuckooKlaus" && Resumed->SecondHalf.bActive && Resumed->SecondHalf.bRewound && ResumedS->Health <= ResumedS->MaxHealth * .45f;
		Say(bRestored, "resumed trip restores CuckooKlaus already in his second half without rewinding again");
		FTripSave::Forget();
	}

	// 4. 14-second damage cap: sitting in boss second-half hazards respects Spare (<= ~1/3 car health in 14s).
	{
		ARoadTrip* T = Say.Open(95);
		Say.Drive(T, 1.f);
		TripSettings::BossPeriod = 1e9f;
		T->CallBoss("LordThermidor");
		const int32 Id = T->BossId;
		FSurfer* S = T->Crowd()->Find(Id);
		FTripBoss* B = FindBoss(*T, Id);
		S->Health = S->MaxHealth * .48f; B->Health = S->Health;
		const float StartHp = T->CarMax();
		T->Health = StartHp;
		float TotalFromBoss = 0.f;
		const float OldBy = T->News.CarBy.FindRef(TEXT("Trip LordThermidor"));
		for (int32 i = 0; i < 14 * 60; ++i)
		{
			T->Car()->AutoInput = FBuggyInput(); T->Car()->bAutoDrive = true;
			if (T->IsPicking()) T->Choose(0);
			Say.World->Step(1.f / 60.f);
			if (T->Health < StartHp * .2f) T->Health = StartHp * .2f; // keep alive without hiding CarBy
		}
		TotalFromBoss = T->News.CarBy.FindRef(TEXT("Trip LordThermidor")) - OldBy;
		// Leeway starts at 0.35 and refills 0.30 over 14s (max ~0.65 over 14s if starting full, <= 0.35 per steady-state 14s window).
		Say(TotalFromBoss <= StartHp * .68f, "14s standing in LordThermidor second-half hazards capped by Spare (" + std::to_string(int(100.f * TotalFromBoss / StartHp)) + "% of car)");
	}

	// 5. F1 toggle off disables second half; TriggerNow triggers live when on.
	{
		TripSettings::bBossSecondHalf = false;
		ARoadTrip* T = Say.Open(98);
		Say.Drive(T, .5f);
		T->CallBoss("SurfVan");
		const int32 Id = T->BossId;
		FSurfer* S = T->Crowd()->Find(Id);
		FTripBoss* B = FindBoss(*T, Id);
		S->Health = S->MaxHealth * .40f; B->Health = S->Health;
		Say.Drive(T, .5f);
		B = FindBoss(*T, Id);
		Say(B && !B->SecondHalf.bActive, "F1 switch off keeps second half inactive");
		TripSettings::bBossSecondHalf = true;
		const bool bNow = FTripSecondHalf::TriggerNow(*T);
		B = FindBoss(*T, Id);
		Say(bNow && B && B->SecondHalf.bActive && B->SecondHalf.bRampOpen, "F1 TriggerNow activates SurfVan ramp immediately");
	}
});

// Before/after measurement per boss and per level:
//   play tripmore <repo> secondhalf_measure
//   TRIP_MEASURE_LEVEL=Medium play tripmore <repo> secondhalf_measure
static FTripMore SecondHalfMeasure("secondhalf_measure", [](FTripCheck& Say)
{
	const char* Levels[] = { "Easy", "Medium", "Hard", "Wipeout" };
	const char* BossNames[] = { "SurfVan", "SharkRider", "BoardGiant", "KiteCaptain", "LordThermidor", "BigBrenda", "ExcessBaggage", "CuckooKlaus", "PlanetGouda", "SurferKing" };
	const int32 Ranks[] = { 13, 22, 28, 32, 36, 40 };
	const char* OnlyLvl = std::getenv("TRIP_MEASURE_LEVEL");
	std::printf("LEVEL,BOSS,MODE,SECONDS,HITS,COST_PCT,MOVES,DODGED_PCT,ESCAPABLE_PCT,ANSWERED\n");
	std::fflush(stdout);
	const int32 AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4);
	int32 Live = 0, Launched = 0, Bad = 0;
	for (const char* Lvl : Levels)
	{
		if (OnlyLvl && *OnlyLvl && std::string(OnlyLvl) != Lvl) continue;
		for (int32 Bi = 0; Bi < 10; ++Bi)
		{
			for (const bool bAfter : { false, true })
			{
				if (Live >= AtOnce) { int St = 0; wait(&St); Bad += St != 0; --Live; }
				std::fflush(stdout);
				const pid_t P = fork();
				if (P == 0)
				{
					FHarnessFiles::Saved = "/tmp/sh_measure/" + std::to_string(getpid()) + "/";
					TripSettings::bBossSecondHalf = bAfter;
					TripSettings::SecondHalfWarn = 1.f;
					TripSettings::SecondHalfPower = 1.f;
					FTripBook::Get().Forget();
					FTripBook::Get().Pick("Level", FName(Lvl));
					FTripBook::Get().Pick("Route", "CoastRoad");
					if (std::string(Lvl) == "Wipeout") FTripBook::Get().BuyAll();
					const int32 Seed = 100 + Bi;
					ARoadTrip* T = Say.Open(Seed);
					if (!T) _exit(1);
					FTripBot Bot; Bot.Who = "good"; Bot.Dice.Initialize(Seed);
					const FTripBossInfo Info = T->Enemies().Bosses[Bi];
					const bool bKing = Info.Land == "Last";
					const int32 Turn = bKing ? 5 : FMath::Clamp((Bi + 1) % 5, Info.From, 4);
					const float Period = TripSettings::BossPeriod; TripSettings::BossPeriod = 1e9f;
					const auto Step = [&](float Dt) { Bot.Drive(*T, Dt); Say.World->Step(Dt); T->HealCar(T->MaxHealth); };
					for (int32 i = 0; i < 60; ++i) Step(1.f / 60.f);
					for (int32 i = 0; i < 40 * 60 * 6 && T->Rank < Ranks[Turn]; ++i) { if (!T->Loot()->IsPicking()) T->GiveLevel(); Step(1.f / 60.f); }
					TripSettings::BossPeriod = Period; const float Begin = T->BossTime(Turn); TripSettings::BossPeriod = 1e9f;
					T->News.RoundSeconds = float(T->News.ExactSeconds = Begin); T->BossCount = Turn; T->NextRow = T->NextPrize = Begin + 5.f;
					for (int32 i = 0; i < 8 * 60; ++i) Step(1.f / 60.f);
					T->CallBoss(FName(BossNames[Bi]));
					const int32 Id = T->BossId;
					const float From = T->News.RoundSeconds;
					const FString BossKey = TEXT("Trip ") + FString(BossNames[Bi]);
					const float OldBy = T->News.CarBy.FindRef(BossKey);
					int32 Hits = 0, Moves = 0, Escapable = 0, Answered = 0;
					double LastBornSeen = -1.;
					float PrevBy = OldBy;
					while (T->News.RoundSeconds - From < 200.f && !T->IsOver())
					{
						const FSurfer* S = T->Crowd()->Find(Id);
						if (!S) break;
						for (const FTripBoss& B : T->Enemies().BossesHere()) if (B.Id == Id) Answered = B.SecondHalf.Answered;
						for (const FTripDanger& D : T->Enemies().Dangers)
						{
							if (D.Owner == Id && !D.bToy && D.Born > LastBornSeen + 1e-4)
							{
								LastBornSeen = D.Born;
								++Moves;
								if (EscapableBySlowestCar(D)) ++Escapable;
							}
						}
						Step(1.f / 60.f);
						const float NowBy = T->News.CarBy.FindRef(BossKey);
						if (NowBy > PrevBy + .5f) { ++Hits; PrevBy = NowBy; }
					}
					const float Seconds = T->News.RoundSeconds - From;
					const float CostPct = 100.f * (T->News.CarBy.FindRef(BossKey) - OldBy) / FMath::Max(T->MaxHealth, 1.f);
					const float DodgedPct = Moves > 0 ? 100.f * FMath::Max(Moves - Hits, 0) / float(Moves) : 100.f;
					const float EscPct = Moves > 0 ? 100.f * Escapable / float(Moves) : 100.f;
					std::printf("%s,%s,%s,%.1f,%d,%.1f,%d,%.1f,%.1f,%d\n",
						Lvl, BossNames[Bi], bAfter ? "after" : "before", Seconds, Hits, CostPct, Moves, DodgedPct, EscPct, Answered);
					std::fflush(stdout);
					_exit(0);
				}
				if (P > 0) { ++Live; ++Launched; }
			}
		}
	}
	int St = 0; while (wait(&St) > 0) Bad += St != 0;
	TripSettings::bBossSecondHalf = true;
	FTripBook::Get().Forget();
	Say(Launched > 0 && Bad == 0, "measured " + std::to_string(Launched) + " boss fights before and after");
});
